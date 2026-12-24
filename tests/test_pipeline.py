"""Snapshot write + change-detection tests."""

import json
from pathlib import Path

import pytest

from mmi_watch.models import MmiReading
from mmi_watch.pipeline import write_snapshot, load_previous, _change_key


def _reading(value=73.1):
    return MmiReading(value=value, zone="Extreme Greed", ts="2026-08-05T04:33:00+00:00")


def test_write_snapshot_creates_latest_and_history(tmp_path: Path):
    write_snapshot(_reading(), "tickertape", tmp_path)
    latest = json.loads((tmp_path / "latest.json").read_text(encoding="utf-8"))
    assert latest["value"] == 73.1
    assert latest["zone"] == "Extreme Greed"
    assert latest["source"] == "tickertape"
    hist = json.loads((tmp_path / "history" / "2026-08-05.json").read_text(encoding="utf-8"))
    assert len(hist) == 1
    assert hist[0]["value"] == 73.1


def test_history_appends_intraday(tmp_path: Path):
    write_snapshot(_reading(73.1), "tickertape", tmp_path)
    write_snapshot(_reading(74.5), "tickertape", tmp_path)
    hist = json.loads((tmp_path / "history" / "2026-08-05.json").read_text(encoding="utf-8"))
    assert len(hist) == 2
    assert [p["value"] for p in hist] == [73.1, 74.5]


@pytest.mark.parametrize("broken", ['{', '{}'])
def test_invalid_history_does_not_erase_previous_snapshot(tmp_path: Path, broken):
    write_snapshot(_reading(73.1), "tickertape", tmp_path)
    latest = tmp_path / "latest.json"
    history = tmp_path / "history" / "2026-08-05.json"
    before = latest.read_bytes()
    history.write_text(broken, encoding="utf-8")
    with pytest.raises(ValueError):
        write_snapshot(_reading(74.5), "tickertape", tmp_path)
    assert latest.read_bytes() == before
    assert history.read_text(encoding="utf-8") == broken


def test_partial_write_failure_preserves_snapshots(tmp_path: Path, monkeypatch):
    write_snapshot(_reading(73.1), "tickertape", tmp_path)
    latest = tmp_path / "latest.json"
    history = tmp_path / "history" / "2026-08-05.json"
    before = (latest.read_bytes(), history.read_bytes())
    original = Path.write_text

    def fail_write(path, text, *args, **kwargs):
        original(path, text[:5], *args, **kwargs)
        raise OSError("synthetic interrupted write")

    monkeypatch.setattr(Path, "write_text", fail_write)
    with pytest.raises(OSError, match="synthetic"):
        write_snapshot(_reading(74.5), "tickertape", tmp_path)
    assert (latest.read_bytes(), history.read_bytes()) == before
    assert list(tmp_path.rglob("*.tmp")) == []


def test_nonfinite_snapshot_does_not_replace_existing_files(tmp_path: Path):
    write_snapshot(_reading(73.1), "tickertape", tmp_path)
    latest = tmp_path / "latest.json"
    history = tmp_path / "history" / "2026-08-05.json"
    before = (latest.read_bytes(), history.read_bytes())
    with pytest.raises(ValueError):
        write_snapshot(_reading(float("nan")), "tickertape", tmp_path)
    assert (latest.read_bytes(), history.read_bytes()) == before


def test_load_previous(tmp_path: Path):
    assert load_previous(tmp_path) is None
    write_snapshot(_reading(73.1), "tickertape", tmp_path)
    prev = load_previous(tmp_path)
    assert prev is not None and prev.value == 73.1


def test_change_key():
    assert _change_key(None) is None
    assert _change_key(_reading(73.14)) == _change_key(_reading(73.11))  # both round to 73.1
    assert _change_key(_reading(73.1)) != _change_key(_reading(74.2))
