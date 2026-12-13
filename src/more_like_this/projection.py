"""A learned projection that makes search by sound find songs in the same style more often.

The AST model was trained to name sounds (guitar, drums, singing...), not to judge musical
style, so two songs can sound alike to it for reasons a listener wouldn't care about. A
projection is one matrix W: every (prepared) embedding x becomes W x, scaled to length 1.
It's trained with a contrastive loss on the catalog's genre labels:

  - Songs that share a specific genre (Shoegaze, Krautrock...) are pulled together.
  - All other songs in the batch are pushed apart.
  - Pairs by the same artist are left out entirely. Otherwise the cheapest way to win is
    to recognise artists, which doesn't help with a new song.

W starts as the identity (no change), and a penalty on how far it moves keeps it close, so
the projection adjusts AST's space rather than replacing it. scripts/train_projection.py
trains it and measures it on artists it never saw.

The loss is "supervised contrastive" (Khosla et al., 2020): for each song, a softmax over
its similarity to every other song in the batch, rewarded for the share that goes to songs
it should be close to. `temperature` sets how sharp the softmax is: low values focus on the
nearest few songs, high values look at the whole batch.
"""

from dataclasses import dataclass

import numpy as np


@dataclass
class Settings:
    temperature: float = 0.3
    stay_close: float = 1e-3  # penalty on (W - identity)^2: higher keeps W nearer to "no change"
    steps: int = 1500
    batch: int = 1024
    learning_rate: float = 1e-3
    seed: int = 0


def project(Z: np.ndarray, W: np.ndarray) -> np.ndarray:
    """Prepared embeddings (rows of length 1) through the projection, scaled back to length 1."""
    out = Z @ W.T
    return (out / np.linalg.norm(out, axis=1, keepdims=True)).astype(np.float32)


def train(Z: np.ndarray, genres: list[set], artists, settings: Settings | None = None,
          log=None) -> np.ndarray:
    """Learn W (dims x dims) from prepared embeddings Z, each song's specific genres and its artist.

    log: called as log(step, loss) every 250 steps, to watch it train.
    """
    import torch  # only needed for training: the app just multiplies by the saved matrix

    settings = settings or Settings()
    rng = np.random.default_rng(settings.seed)
    torch.manual_seed(settings.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    labels = sorted(set().union(*genres))
    column = {g: i for i, g in enumerate(labels)}
    G = np.zeros((len(Z), len(labels)), np.float32)  # one row per song: which genres it has
    for row, gs in enumerate(genres):
        G[row, [column[g] for g in gs]] = 1
    codes = np.unique(np.asarray(artists), return_inverse=True)[1]

    X = torch.from_numpy(np.ascontiguousarray(Z, dtype=np.float32)).to(device)
    G = torch.from_numpy(G).to(device)
    artist = torch.from_numpy(codes).to(device)
    dims = Z.shape[1]
    start = torch.eye(dims, device=device)
    W = torch.nn.Parameter(start.clone())
    optimizer = torch.optim.Adam([W], lr=settings.learning_rate)

    for step in range(1, settings.steps + 1):
        rows = torch.from_numpy(rng.choice(len(Z), min(settings.batch, len(Z)), replace=False)).to(device)
        out = torch.nn.functional.normalize(X[rows] @ W.T, dim=1)
        sim = out @ out.T / settings.temperature
        same_artist = artist[rows][:, None] == artist[rows][None, :]  # includes each song with itself
        sim = sim.masked_fill(same_artist, -1e9)
        g = G[rows]
        close = ((g @ g.T) > 0) & ~same_artist  # shares a genre, by another artist
        log_p = sim - torch.logsumexp(sim, dim=1, keepdim=True)
        has = close.any(dim=1)  # songs with no partner in this batch can't be scored
        pulled = (log_p * close).sum(dim=1)[has] / close.sum(dim=1)[has]
        loss = -pulled.mean() + settings.stay_close * (W - start).pow(2).sum()
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if log and step % 250 == 0:
            log(step, loss.item())
    return W.detach().cpu().numpy().astype(np.float32)
