import numpy as np
import pytest

from more_like_this.degrade import (CONDITIONS, EXCERPT_SECONDS, add_noise, excerpt, level, pink_noise,
                                    room_echo, room_impulse_response, simulate, small_speaker)

SR = 16000


def sine(freq, seconds=2.0):
    t = np.arange(int(seconds * SR)) / SR
    return (0.5 * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def rms(x):
    return np.sqrt(np.mean(x**2))


def test_excerpt_has_the_right_length_and_comes_from_the_song():
    wav = np.arange(30 * SR, dtype=np.float32)
    piece = excerpt(wav, SR, 15, np.random.default_rng(0))
    assert len(piece) == 15 * SR
    assert (np.diff(piece) == 1).all()  # one continuous stretch of the original
    short = wav[: 5 * SR]
    assert excerpt(short, SR, 15, np.random.default_rng(0)) is short


@pytest.mark.parametrize("freq, passes", [(50, False), (1000, True), (7900, False)])
def test_small_speaker_cuts_deep_bass_and_high_treble(freq, passes):
    out = small_speaker(sine(freq), SR)[SR // 2 : -SR // 2]  # ignore the filter's start-up
    ratio = rms(out) / rms(sine(freq)[SR // 2 : -SR // 2])
    assert (ratio > 0.9) if passes else (ratio < 0.2)


def test_noise_is_added_at_the_requested_snr():
    wav = sine(440, seconds=10)
    for snr in (0, 10, 20):
        noise = add_noise(wav, snr, np.random.default_rng(1)) - wav
        assert 10 * np.log10(np.mean(wav**2) / np.mean(noise**2)) == pytest.approx(snr, abs=0.01)


def test_pink_noise_has_more_bass_than_treble():
    spectrum = np.abs(np.fft.rfft(pink_noise(SR * 4, np.random.default_rng(2)))) ** 2
    freqs = np.fft.rfftfreq(SR * 4, 1 / SR)
    assert spectrum[(freqs > 50) & (freqs < 200)].mean() > 10 * spectrum[(freqs > 2000) & (freqs < 8000)].mean()


def test_room_impulse_response_fades_by_60_db():
    ir = room_impulse_response(SR, rt60=0.5, rng=np.random.default_rng(3))
    assert ir[0] == 1.0
    early = rms(ir[1 : SR // 20])  # first 50 ms of echoes
    late = rms(ir[int(0.5 * SR) - SR // 20 : int(0.5 * SR)])  # around 0.5 s
    assert 20 * np.log10(early / late) == pytest.approx(60 - 6, abs=6)  # faded ~54 dB between the two windows


def test_room_echo_keeps_the_length_and_smears_a_click():
    click = np.zeros(SR, dtype=np.float32)
    click[100] = 1
    out = room_echo(click, SR, np.random.default_rng(4))
    assert len(out) == SR and out[100] == pytest.approx(1)
    assert np.abs(out[200:]).max() > 0  # the click now rings on


def test_level_sets_the_peak_and_leaves_silence_alone():
    assert np.abs(level(sine(440) * 0.01)).max() == pytest.approx(0.9)
    assert (level(np.zeros(10)) == 0).all()


def test_simulate_gives_every_condition_and_is_repeatable():
    wav = np.random.default_rng(5).normal(size=30 * SR).astype(np.float32) * 0.1
    a, b = simulate(wav, SR, track_id=7), simulate(wav, SR, track_id=7)
    assert list(a) == list(CONDITIONS)
    for name in CONDITIONS:
        assert len(a[name]) == EXCERPT_SECONDS * SR and a[name].dtype == np.float32
        assert np.array_equal(a[name], b[name])
    assert not np.array_equal(a["phone, loud bar (0 dB)"], simulate(wav, SR, track_id=8)["phone, loud bar (0 dB)"])
