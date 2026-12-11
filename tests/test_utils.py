import pandas as pd
from src.utils import load_clean, assign_time_block

def test_load_clean():
    for dataset in ["stops", "calls", "collisions"]:
        df = load_clean(dataset)
        assert isinstance(df, pd.DataFrame)
        assert not df.empty
        assert "timestamp" in df.columns
        assert pd.api.types.is_datetime64_any_dtype(df["timestamp"])

def test_weekday_daytime():
    ts = pd.Timestamp("2024-01-08 12:00")
    assert assign_time_block(ts) == "Weekday daytime"

def test_weekday_nighttime():
    ts = pd.Timestamp("2024-01-08 23:00")
    assert assign_time_block(ts) == "Weekday nighttime"

def test_weekend_daytime():
    ts = pd.Timestamp("2024-01-06 12:00")
    assert assign_time_block(ts) == "Weekend daytime"

def test_weekend_nighttime():
    ts = pd.Timestamp("2024-01-05 23:00")
    assert assign_time_block(ts) == "Weekend nighttime"

def test_time_boundaries():
    assert assign_time_block(
        pd.Timestamp("2024-01-05 21:59")
    ) == "Weekday daytime"

    assert assign_time_block(
        pd.Timestamp("2024-01-05 22:00")
    ) == "Weekend nighttime"

    assert assign_time_block(
        pd.Timestamp("2024-01-06 02:59")
    ) == "Weekend nighttime"

    assert assign_time_block(
        pd.Timestamp("2024-01-06 03:00")
    ) == "Weekday nighttime"

    assert assign_time_block(
        pd.Timestamp("2024-01-06 06:00")
    ) == "Weekend daytime"

    assert assign_time_block(
        pd.Timestamp("2024-01-07 01:00")
    ) == "Weekend nighttime"