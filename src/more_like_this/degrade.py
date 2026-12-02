"""Simulate recording a song through a microphone.

In the app, people will often hold their laptop or phone near a speaker that
is playing the song. The recording then differs from the clean file in ways
we can imitate:

- excerpt:   only ~15 seconds, starting anywhere in the song
- speaker:   small speakers and microphones lose the deep bass and the highest
             treble (a band-pass filter, roughly 200 Hz to 7 kHz)
- echo:      the sound bounces around the room before reaching the microphone
             (convolution with a "room impulse response")
- noise:     talking, traffic, fans... measured as a signal-to-noise ratio (SNR)
             in decibels: 20 dB is a quiet room, 10 dB noisy, 0 dB as loud as the music

Changing training or test data on purpose like this is called *data augmentation*.
"""

import numpy as np
from scipy.signal import butter, fftconvolve, sosfiltfilt


def excerpt(wav: np.ndarray, sr: int, seconds: float, rng: np.random.Generator) -> np.ndarray:
    """A random `seconds`-long piece (the whole waveform if it's shorter)."""
    size = int(seconds * sr)
    if len(wav) <= size:
        return wav
    # Chosen in seconds, not samples, so models with different sample rates hear the same excerpt.
    start = int(rng.uniform(0, (len(wav) - size) / sr) * sr)
    return wav[start : start + size]


def small_speaker(wav: np.ndarray, sr: int, low: float = 200, high: float = 7000) -> np.ndarray:
    """Keep only frequencies between `low` and `high` Hz, like a laptop speaker and microphone."""
    high = min(high, 0.45 * sr)
    sos = butter(4, [low, high], btype="bandpass", fs=sr, output="sos")
    return sosfiltfilt(sos, wav).astype(np.float32)


def room_impulse_response(sr: int, rt60: float, rng: np.random.Generator) -> np.ndarray:
    """A made-up room: a direct "click" followed by an exponentially fading tail of echoes.

    rt60 is the time (seconds) it takes the echoes to fade by 60 dB: ~0.3 s in a living
    room with sofas and curtains, over 1 s in a bare hall.
    """
    t = np.arange(int(rt60 * sr * 1.2)) / sr
    tail = rng.normal(size=len(t)) * np.exp(-6.91 * t / rt60)  # -60 dB = factor 1000 = e^-6.91
    tail *= 1 / np.sqrt(np.sum(tail**2))  # echoes as loud, in total, as the direct sound
    ir = tail
    ir[0] = 1.0
    return ir.astype(np.float32)


def room_echo(wav: np.ndarray, sr: int, rng: np.random.Generator, rt60: float = 0.5) -> np.ndarray:
    wet = fftconvolve(wav, room_impulse_response(sr, rt60, rng))[: len(wav)]
    return wet.astype(np.float32)


def pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Noise with more energy in low frequencies (1/f), closer to real background noise than white noise."""
    spectrum = np.fft.rfft(rng.normal(size=n))
    f = np.arange(len(spectrum))
    spectrum[1:] /= np.sqrt(f[1:])
    spectrum[0] = 0
    noise = np.fft.irfft(spectrum, n)
    return (noise / noise.std()).astype(np.float32)


def add_noise(wav: np.ndarray, snr_db: float, rng: np.random.Generator) -> np.ndarray:
    """Add pink noise so that signal power / noise power = snr_db decibels."""
    signal_power = np.mean(wav**2)
    noise_power = signal_power / 10 ** (snr_db / 10)
    return (wav + pink_noise(len(wav), rng) * np.sqrt(noise_power)).astype(np.float32)


def level(wav: np.ndarray, peak: float = 0.9) -> np.ndarray:
    """Scale to a fixed peak, like a recorder's automatic gain."""
    top = np.abs(wav).max()
    return wav * (peak / top) if top > 0 else wav


def phone_recording(wav: np.ndarray, sr: int, rng: np.random.Generator, snr_db: float | None = 20,
                    rt60: float = 0.4) -> np.ndarray:
    """Small speaker, then room echo, then background noise (applied to an excerpt)."""
    wav = room_echo(small_speaker(wav, sr), sr, rng, rt60)
    if snr_db is not None:
        wav = add_noise(wav, snr_db, rng)
    return level(wav)


EXCERPT_SECONDS = 15

# Name -> function(excerpt, sample_rate, rng). Every condition starts from the same 15 s excerpt.
CONDITIONS = {
    "15 s excerpt": lambda w, sr, rng: w,
    "small speaker": lambda w, sr, rng: level(small_speaker(w, sr)),
    "room echo": lambda w, sr, rng: level(room_echo(w, sr, rng)),
    "noise 10 dB": lambda w, sr, rng: level(add_noise(w, 10, rng)),
    "phone, quiet room (20 dB)": lambda w, sr, rng: phone_recording(w, sr, rng, snr_db=20),
    "phone, noisy room (10 dB)": lambda w, sr, rng: phone_recording(w, sr, rng, snr_db=10),
    "phone, loud bar (0 dB)": lambda w, sr, rng: phone_recording(w, sr, rng, snr_db=0),
}


def simulate(wav: np.ndarray, sr: int, track_id: int) -> dict[str, np.ndarray]:
    """Every condition for one song. Repeatable: the same song always gets the same excerpt and noise."""
    clip = excerpt(wav, sr, EXCERPT_SECONDS, np.random.default_rng([track_id]))
    return {name: fn(clip, sr, np.random.default_rng([track_id, i]))
            for i, (name, fn) in enumerate(CONDITIONS.items())}
