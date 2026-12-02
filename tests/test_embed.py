import numpy as np
import torch

from more_like_this.embed import average_windows, split_windows

SR = 100  # a tiny sample rate keeps the test arrays small


def test_30_seconds_makes_three_10_second_windows():
    windows = split_windows(np.zeros(30 * SR), SR, 10)
    assert [len(w) for w in windows] == [10 * SR] * 3


def test_short_tail_is_dropped_but_long_tail_kept():
    assert len(split_windows(np.zeros(20 * SR + SR // 2), SR, 10)) == 2  # 0.5 s tail dropped
    assert len(split_windows(np.zeros(25 * SR), SR, 10)) == 3  # 5 s tail kept


def test_clip_shorter_than_one_second_still_gives_one_window():
    windows = split_windows(np.zeros(SR // 2), SR, 10)
    assert len(windows) == 1 and len(windows[0]) == SR // 2


def test_average_windows_groups_by_song_and_normalizes():
    window_embs = torch.tensor([[3.0, 0], [0, 5.0], [0, 2.0]])
    songs = average_windows(window_embs, owner=[0, 0, 1], n_songs=2)
    assert np.allclose(np.linalg.norm(songs, axis=1), 1)
    assert np.allclose(songs[0], [2**-0.5, 2**-0.5])  # windows are normalized before averaging
    assert np.allclose(songs[1], [0, 1])
