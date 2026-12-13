import numpy as np

from more_like_this.listens import (
    OTHER,
    PlayedTogether,
    add_up,
    clean,
    key_hash,
    pair_users,
    song_key,
    song_users,
)


def plays(*listens):
    user, time, song = (np.array(x) for x in zip(*listens))
    return clean(user.astype(np.int32), time.astype(np.int64), song.astype(np.int32))


def pairs(p, n_songs=10, **kw):
    found = list(pair_users(p, n_songs, **kw))
    codes, counts = add_up([c for c, _ in found], [n for _, n in found])
    return {(int(c) // n_songs, int(c) % n_songs): int(n) for c, n in zip(codes, counts)}


def test_every_version_of_a_song_has_one_key():
    key = song_key("Daft Punk", "Get Lucky")
    assert key == "daft punk|get lucky"
    for artist, title in [("Daft Punk feat. Pharrell Williams & Nile Rodgers", "Get Lucky"),
                          ("Daft Punk", "Get Lucky (Radio Edit) [feat. Pharrell Williams]"),
                          ("Daft Punk", "Get Lucky feat. Pharrell Williams"),
                          ("DAFT PUNK", "Get Lucky - Radio Edit")]:
        assert song_key(artist, title) == key
    assert song_key("The Beatles", "Let It Be - Remastered 2009") == song_key("Beatles", "Let It Be")


def test_odd_names_still_get_a_key():
    assert song_key("Radiohead", "(Nice Dream)") == "radiohead|nice dream"
    assert song_key("X", "Los Angeles") == "x|los angeles"
    assert song_key("宇多田ヒカル", "First Love") == "宇多田ヒカル|first love"
    assert song_key("", "Untitled") == "" and song_key("Someone", "") == ""


def test_hash_is_the_same_on_every_run():
    assert key_hash("daft punk|get lucky") == key_hash("daft punk|get lucky") != key_hash("daft punk|one more time")


def test_songs_in_one_session_are_played_together():
    p = plays((1, 0, 3), (1, 200, 4), (1, 400, 5))
    assert pairs(p) == {(3, 4): 1, (4, 5): 1, (3, 5): 1}


def test_a_long_break_ends_the_session():
    assert pairs(plays((1, 0, 3), (1, 5000, 4))) == {}


def test_people_are_kept_apart():
    assert pairs(plays((1, 0, 3), (2, 100, 4))) == {}


def test_a_skipped_song_does_not_count():
    assert pairs(plays((1, 0, 3), (1, 200, 4), (1, 210, 5))) == {(3, 5): 1}


def test_a_person_counts_once_per_pair():
    again = [(1, 200 * i, 3 + i % 2) for i in range(8)]
    assert pairs(plays(*again)) == {(3, 4): 1}
    assert pairs(plays(*again, (2, 0, 4), (2, 200, 3))) == {(3, 4): 2}


def test_only_nearby_songs_count_and_unknown_ones_take_a_place():
    p = plays((1, 0, 1), (1, 200, OTHER), (1, 400, 2), (1, 600, 3))
    assert pairs(p, window=1) == {(2, 3): 1}
    assert pairs(p, window=2) == {(2, 3): 1, (1, 2): 1}


def test_chunks_give_the_same_counts():
    rng = np.random.default_rng(0)
    p = clean(rng.integers(0, 20, 2000).astype(np.int32), rng.integers(0, 10**6, 2000), rng.integers(-1, 10, 2000).astype(np.int32))
    assert pairs(p, chunk=50) == pairs(p) != {}


def test_order_of_the_file_does_not_matter():
    listens = [(1, 0, 3), (2, 0, 4), (1, 200, 4), (2, 200, 5)]
    assert pairs(plays(*listens)) == pairs(plays(*reversed(listens)))


def test_song_users_counts_people_not_plays():
    p = plays((1, 0, 3), (1, 200, 3), (2, 0, 3), (2, 200, 4), (2, 400, OTHER))
    assert song_users(p, 5).tolist() == [0, 0, 0, 2, 1]


def test_nothing_played():
    empty = clean(np.zeros(0, np.int32), np.zeros(0, np.int64), np.zeros(0, np.int32))
    assert pairs(empty) == {} and song_users(empty, 3).tolist() == [0, 0, 0]


def played_together():
    names = np.array(["Nirvana\tLithium", "Queen\tBohemian Rhapsody", "Hole\tViolet", "Mudhoney\tTouch Me I'm Sick"])
    pairs = {(0, 1): 40, (0, 2): 20, (0, 3): 2, (1, 2): 5}
    codes = np.array(sorted(a * 4 + b for a, b in pairs))
    return PlayedTogether(names, np.array([100, 1000, 50, 4]), codes, np.array([pairs[int(c) // 4, int(c) % 4] for c in codes]))


def test_partners_are_found_on_both_sides():
    p = played_together()
    assert dict(zip(*(x.tolist() for x in p.partners(2)))) == {0: 20, 1: 5}


def test_popularity_correction_and_minimum():
    p = played_together()
    lithium = p.find("Nirvana", "Lithium (Remastered)")
    assert [s for s, _ in p.similar(lithium, power=0, min_together=3)] == [1, 2]  # raw counts: the hit first
    assert [s for s, _ in p.similar(lithium, power=1, min_together=3)] == [2, 1]
    assert [s for s, _ in p.similar(lithium, power=1, min_together=2)][0] == 3  # two people are easily a fluke
    assert p.find("Nobody", "Nothing") is None


def test_an_album_played_through_does_not_fill_the_list():
    names = np.array([f"Daft Punk\tTrack {i}" for i in range(5)] + [f"Chic\tSong {i}" for i in range(3)] + ["ABBA\tVoulez-Vous"])
    together = [90, 80, 70, 60, 9, 8, 7, 5]  # with song 0
    p = PlayedTogether(names, np.full(9, 100), np.arange(1, 9), np.array(together))
    assert [s for s, _ in p.similar(0, power=0, min_together=3, k=4)] == [1, 5, 6, 8]
