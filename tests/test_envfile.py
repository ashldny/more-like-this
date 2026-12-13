"""Reading secrets from a .env file."""

from more_like_this import envfile


def test_env_file_sets_missing_settings_only(tmp_path, monkeypatch):
    path = tmp_path / ".env"
    path.write_text('# a comment\n\nMLT_A=one\nMLT_B = "two"\nMLT_C=three\nnot a setting\n', encoding="utf-8")
    monkeypatch.delenv("MLT_A", raising=False)
    monkeypatch.delenv("MLT_B", raising=False)
    monkeypatch.setenv("MLT_C", "already set")
    assert envfile.load(path) == ["MLT_A", "MLT_B"]
    import os
    assert os.environ["MLT_A"] == "one" and os.environ["MLT_B"] == "two"
    assert os.environ["MLT_C"] == "already set"  # the environment wins
    monkeypatch.delenv("MLT_A")
    monkeypatch.delenv("MLT_B")


def test_no_env_file_is_fine(tmp_path):
    assert envfile.load(tmp_path / "missing.env") == []
