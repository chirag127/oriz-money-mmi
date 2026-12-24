"""Parser tests against the real Tickertape API fixture."""

import json
from pathlib import Path

import pytest

from mmi_watch.sources.tickertape import parse_reading

FIXTURE = Path(__file__).parent / "fixtures" / "mmi_now.json"


def _data():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))["data"]


def test_parse_reading_value_and_zone():
    r = parse_reading(_data())
    assert 0 <= r.value <= 100
    assert r.zone in {"Extreme Fear", "Fear", "Greed", "Extreme Greed"}
    assert r.source_date  # source timestamp captured


def test_parse_reading_comparisons():
    r = parse_reading(_data())
    labels = {c.label for c in r.comparisons}
    # fixture has all four horizons
    assert {"Yesterday", "Last week", "Last month", "Last year"} <= labels
    for c in r.comparisons:
        assert c.value is not None
        assert c.zone


def test_parse_reading_factors():
    r = parse_reading(_data())
    assert r.nifty is not None
    assert r.raw is not None


@pytest.mark.parametrize("indicator", ["NaN", "Infinity", "-Infinity", -1, 101, -0.001, 100.001, True])
def test_invalid_current_indicator_is_rejected(indicator):
    with pytest.raises(ValueError):
        parse_reading({"indicator": indicator})


@pytest.mark.parametrize("horizon", ["lastDay", "lastWeek", "lastMonth", "lastYear"])
@pytest.mark.parametrize("indicator", ["NaN", "Infinity", "-Infinity", -1, 101, True, "bad", None])
def test_invalid_comparison_preserves_current_as_unavailable(horizon, indicator):
    reading = parse_reading({"indicator": 42, horizon: {"indicator": indicator}})
    assert reading.value == 42
    assert len(reading.comparisons) == 1
    assert reading.comparisons[0].value is None
    assert reading.comparisons[0].zone == ""
    json.dumps(reading.to_dict(), allow_nan=False)


@pytest.mark.parametrize("indicator", [0, 100, "0", "100"])
def test_valid_indicator_boundaries_are_strict_json(indicator):
    reading = parse_reading({"indicator": indicator})
    encoded = json.dumps(reading.to_dict(), allow_nan=False)
    assert json.loads(encoded)["value"] == float(indicator)


def test_parse_reading_missing_indicator():
    import pytest

    with pytest.raises(ValueError):
        parse_reading({"date": "x"})
