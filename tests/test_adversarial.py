import math
import pandas as pd
from tools.anomaly import detect_anomalies


def _make_df(costs: list[float], service: str = "EC2") -> pd.DataFrame:
    dates = pd.date_range("2026-01-01", periods=len(costs), freq="D")
    return pd.DataFrame({
        "date": dates.strftime("%Y-%m-%d"),
        "service": [service] * len(costs),
        "daily_cost_usd": costs,
    })


def test_flat_zero_variance_returns_empty():
    df = _make_df([100.0] * 15)
    assert detect_anomalies(df) == []


def test_shorter_than_window_returns_empty():
    df = _make_df([10.0, 12.0, 11.0, 10.0, 11.0, 500.0])  # 6 rows < 7
    assert detect_anomalies(df) == []


def test_exactly_window_rows_returns_empty():
    # Needs 7 PRIOR observations before evaluating row 8
    df = _make_df([10.0, 12.0, 11.0, 10.0, 11.0, 12.0, 500.0])
    assert detect_anomalies(df) == []


def test_negative_drop_is_not_flagged():
    # Only positive z-scores >= threshold should be flagged
    df = _make_df([100.0, 102.0, 98.0, 101.0, 99.0, 100.0, 101.0, 1.0])
    assert detect_anomalies(df) == []


def test_empty_dataframe_returns_empty():
    df = pd.DataFrame(columns=["date", "service", "daily_cost_usd"])
    assert detect_anomalies(df) == []


def test_unsorted_input_still_detects_correctly():
    df = _make_df([10.0, 11.0, 9.0, 10.0, 11.0, 9.0, 10.0, 200.0])
    shuffled = df.sample(frac=1.0, random_state=42).reset_index(drop=True)
    results = detect_anomalies(shuffled)
    assert len(results) == 1
    assert str(results[0]["date"])[:10] == "2026-01-08"
    for v in results[0].values():
        if isinstance(v, float):
            assert math.isfinite(v)


def test_current_row_excluded_from_baseline():
    df = _make_df([10.0, 11.0, 9.0, 10.0, 11.0, 9.0, 10.0, 10000.0])
    results = detect_anomalies(df)
    assert len(results) == 1
