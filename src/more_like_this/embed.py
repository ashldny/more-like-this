"""Turn audio (and text) into embeddings.

An embedding is a list of numbers that summarizes how a song sounds. Songs that
sound alike get embeddings that point in similar directions, so "find similar
songs" becomes "find the closest embeddings".

Three embedders, from simplest to most learned (compared in notebooks/02):
- MfccEmbedder: classic hand-designed audio features, no neural network.
- AstEmbedder:  a transformer trained to recognise 527 kinds of sound (AudioSet).
- ClapEmbedder: a transformer trained on audio paired with text descriptions,
                so it can also embed a text query like "sad acoustic guitar".

They share one interface: `sample_rate`, `model_name` and
`embed_audio(waveforms) -> array of shape (n_songs, dim)`.
"""

import librosa
import numpy as np
import torch
import torch.nn.functional as F
from transformers import ASTFeatureExtractor, ASTForAudioClassification, ClapModel, ClapProcessor

# Chosen by measurement, not reputation: on 400 FMA clips, this checkpoint's
# nearest neighbours shared the query's genre 52.5% of the time, versus 22.6%
# for "laion/larger_clap_music" (chance is 12.5%). See notebooks/01.
DEFAULT_MODEL = "laion/clap-htsat-unfused"
AST_MODEL = "MIT/ast-finetuned-audioset-10-10-0.4593"


def default_device() -> str:
    return "cuda" if torch.cuda.is_available() else "cpu"


def split_windows(waveform: np.ndarray, sample_rate: int, seconds: float) -> list[np.ndarray]:
    """Cut a waveform into back-to-back windows of `seconds`.

    Transformer audio models only listen to ~10 seconds at a time, so a 30 s
    clip becomes 3 windows. A leftover tail shorter than 1 s is dropped.
    """
    size = int(sample_rate * seconds)
    chunks = [waveform[i : i + size] for i in range(0, len(waveform), size)]
    chunks = [c for c in chunks if len(c) >= sample_rate]
    return chunks or [waveform]


def average_windows(window_embs: torch.Tensor, owner: list[int], n_songs: int) -> np.ndarray:
    """Song embedding = normalized mean of its (normalized) window embeddings."""
    window_embs = F.normalize(window_embs.float(), dim=-1)
    owner_t = torch.tensor(owner, device=window_embs.device)
    songs = torch.stack([window_embs[owner_t == i].mean(0) for i in range(n_songs)])
    return F.normalize(songs, dim=-1).cpu().numpy()


class ClapEmbedder:
    on_gpu = True

    def __init__(self, model_name: str = DEFAULT_MODEL, device: str | None = None):
        self.device = device or default_device()
        self.model_name = model_name
        self.model = ClapModel.from_pretrained(model_name).to(self.device).eval()
        processor = ClapProcessor.from_pretrained(model_name)
        self.feature_extractor = processor.feature_extractor
        self.tokenizer = processor.tokenizer
        self.sample_rate: int = self.feature_extractor.sampling_rate  # 48 kHz
        self.window_seconds: int = self.feature_extractor.max_length_s  # 10 s

    def windows(self, waveform: np.ndarray) -> list[np.ndarray]:
        return split_windows(waveform, self.sample_rate, self.window_seconds)

    @torch.no_grad()
    def embed_audio(self, waveforms: list[np.ndarray]) -> np.ndarray:
        """One embedding per waveform: the average of its windows' embeddings.

        Returns an array of shape (len(waveforms), 512), each row length 1.
        """
        all_windows, owner = [], []
        for i, wav in enumerate(waveforms):
            chunks = self.windows(wav)
            all_windows += chunks
            owner += [i] * len(chunks)

        inputs = self.feature_extractor(all_windows, sampling_rate=self.sample_rate, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        window_embs = self.model.get_audio_features(**inputs).pooler_output
        return average_windows(window_embs, owner, len(waveforms))

    @torch.no_grad()
    def embed_text(self, texts: list[str]) -> np.ndarray:
        """Embed text descriptions into the same space as the songs."""
        inputs = self.tokenizer(texts, padding=True, return_tensors="pt").to(self.device)
        return F.normalize(self.model.get_text_features(**inputs).pooler_output, dim=-1).cpu().numpy()


class AstEmbedder:
    """Audio Spectrogram Transformer, fine-tuned to tag AudioSet sound classes.

    Its classes include instruments and music genres, so its internal
    representation (768 numbers, taken just before the classification layer)
    should carry a lot of musical information.

    The classification layer itself is kept too: `tag_probs` turns embeddings
    into probabilities for AudioSet's 527 sound tags ("Acoustic guitar",
    "Rapping", "Sad music"...), which is how the app explains its matches.
    """

    on_gpu = True

    def __init__(self, model_name: str = AST_MODEL, device: str | None = None):
        self.device = device or default_device()
        self.model_name = model_name
        classifier = ASTForAudioClassification.from_pretrained(model_name).to(self.device).eval()
        self.model = classifier.audio_spectrogram_transformer  # the network that makes embeddings
        self.head = classifier.classifier  # layer norm + linear layer: embedding -> 527 tag scores
        self.tag_names: list[str] = [classifier.config.id2label[i] for i in range(classifier.config.num_labels)]
        self.feature_extractor = ASTFeatureExtractor.from_pretrained(model_name)
        self.sample_rate: int = self.feature_extractor.sampling_rate  # 16 kHz
        # 1024 spectrogram frames of 10 ms each: ~10.24 s per window
        self.window_seconds = self.feature_extractor.max_length / 100

    @torch.no_grad()
    def embed_audio(self, waveforms: list[np.ndarray]) -> np.ndarray:
        all_windows, owner = [], []
        for i, wav in enumerate(waveforms):
            chunks = split_windows(wav, self.sample_rate, self.window_seconds)
            all_windows += chunks
            owner += [i] * len(chunks)

        inputs = self.feature_extractor(all_windows, sampling_rate=self.sample_rate, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        with torch.autocast(self.device, dtype=torch.float16, enabled=self.device == "cuda"):
            window_embs = self.model(**inputs).pooler_output
        return average_windows(window_embs, owner, len(waveforms))

    @torch.no_grad()
    def tag_probs(self, embeddings: np.ndarray, batch: int = 4096) -> np.ndarray:
        """Probability of each AudioSet tag, shape (n, 527), for song embeddings made by embed_audio.

        The head starts with a layer norm, which ignores the length of the vector, so our
        length-1 song embeddings work as they are. Tags read from the average of a song's
        windows match tagging each window separately closely (top-5 tags agree ~90%).
        """
        out = []
        for start in range(0, len(embeddings), batch):
            x = torch.from_numpy(np.asarray(embeddings[start : start + batch], dtype=np.float32)).to(self.device)
            out.append(torch.sigmoid(self.head(x)).cpu().numpy())  # sigmoid: each tag is a separate yes/no
        return np.concatenate(out)


class MfccEmbedder:
    """Hand-designed features from classic audio signal processing. No learning.

    - MFCCs (20): the overall shape of the spectrum, i.e. timbre ("what it sounds like")
    - chroma (12): how much of each of the 12 musical notes is present (harmony)
    - spectral contrast (7): peaks vs valleys per frequency band (clean vs noisy)
    - centroid, rolloff, zero-crossing rate: brightness and noisiness
    Each is summarized over time by its mean and standard deviation: 84 numbers.

    The numbers have very different scales, so they must be standardized
    (see more_like_this.evaluate.prepare) before comparing songs.
    """

    on_gpu = False
    model_name = "mfcc"
    sample_rate = 22050

    def embed_one(self, y: np.ndarray) -> np.ndarray:
        sr = self.sample_rate
        S = np.abs(librosa.stft(y))
        frames = [
            librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20),
            librosa.feature.chroma_stft(S=S**2, sr=sr),
            librosa.feature.spectral_contrast(S=S, sr=sr),
            librosa.feature.spectral_centroid(S=S, sr=sr),
            librosa.feature.spectral_rolloff(S=S, sr=sr),
            librosa.feature.zero_crossing_rate(y),
        ]
        stacked = np.concatenate(frames)  # (42 features, n_frames)
        return np.concatenate([stacked.mean(axis=1), stacked.std(axis=1)]).astype(np.float32)

    def embed_audio(self, waveforms: list[np.ndarray]) -> np.ndarray:
        return np.stack([self.embed_one(w) for w in waveforms])


EMBEDDERS = {"mfcc": MfccEmbedder, "ast": AstEmbedder, "clap": ClapEmbedder}


def get_embedder(name: str):
    return EMBEDDERS[name]()
