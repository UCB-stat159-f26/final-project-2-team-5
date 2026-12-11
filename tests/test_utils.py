import pandas as pd
from src.utils import (load_clean, assign_time_block, is_dark, rate_by_group)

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

def test_is_dark():
    daylight = pd.Timestamp("2024-06-21 12:00")
    nighttime = pd.Timestamp("2024-06-21 23:00")

    assert is_dark(daylight) is False
    assert is_dark(nighttime) is True


def test_rate_by_group():
    sample = pd.DataFrame({"light_condition": ["Daylight", "Daylight", "Dark", "Dark"],
        "searched": [1, 0, 1, 1]})

    rates = rate_by_group(sample, outcome="searched", group="light_condition")

    daylight_rate = rates.loc[rates["light_condition"] == "Daylight", "rate"].iloc[0]

    dark_rate = rates.loc[rates["light_condition"] == "Dark", "rate"].iloc[0]

    assert daylight_rate == 0.5
    assert dark_rate == 1.0

def test_is_dark_dst_changes():
    fall_back = pd.Timestamp("2021-11-07 01:35")
    spring_forward = pd.Timestamp("2021-03-14 02:30")

    assert is_dark(fall_back) is True
    assert is_dark(spring_forward) is True