"""Turn audio (and text) into CLAP embeddings.

An embedding is a list of numbers (here 512) that summarizes how a song sounds.
Songs that sound alike get embeddings that point in similar directions, so
"find similar songs" becomes "find the closest embeddings".

CLAP was trained on audio paired with text descriptions, so it can also embed a
text query like "sad acoustic guitar" into the same space as the songs.
"""

import numpy as np
import torch
import torch.nn.functional as F
from transformers import ClapModel, ClapProcessor

# Chosen by measurement, not reputation: on 400 FMA clips, this checkpoint's
# nearest neighbours shared the query's genre 52.5% of the time, versus 22.6%
# for "laion/larger_clap_music" (chance is 12.5%). See notebooks/01.
DEFAULT_MODEL = "laion/clap-htsat-unfused"


class ClapEmbedder:
    def __init__(self, model_name: str = DEFAULT_MODEL, device: str | None = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model_name = model_name
        self.model = ClapModel.from_pretrained(model_name).to(self.device).eval()
        processor = ClapProcessor.from_pretrained(model_name)
        self.feature_extractor = processor.feature_extractor
        self.tokenizer = processor.tokenizer
        self.sample_rate: int = self.feature_extractor.sampling_rate  # 48 kHz
        self.window_seconds: int = self.feature_extractor.max_length_s  # 10 s

    def windows(self, waveform: np.ndarray) -> list[np.ndarray]:
        """Cut a waveform into back-to-back windows of `window_seconds`.

        CLAP only listens to 10 seconds at a time, so a 30 s clip becomes 3
        windows. A leftover tail shorter than 1 s is dropped.
        """
        size = self.sample_rate * self.window_seconds
        chunks = [waveform[i : i + size] for i in range(0, len(waveform), size)]
        chunks = [c for c in chunks if len(c) >= self.sample_rate]
        return chunks or [waveform]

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
        window_embs = F.normalize(self.model.get_audio_features(**inputs).pooler_output, dim=-1)

        owner_t = torch.tensor(owner, device=self.device)
        song_embs = torch.stack([window_embs[owner_t == i].mean(0) for i in range(len(waveforms))])
        return F.normalize(song_embs, dim=-1).cpu().numpy()

    @torch.no_grad()
    def embed_text(self, texts: list[str]) -> np.ndarray:
        """Embed text descriptions into the same space as the songs."""
        inputs = self.tokenizer(texts, padding=True, return_tensors="pt").to(self.device)
        return F.normalize(self.model.get_text_features(**inputs).pooler_output, dim=-1).cpu().numpy()
