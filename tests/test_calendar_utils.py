import pandas as pd

from src.utils import is_game_day, label_academic_period


def test_label_single_dates():
    assert label_academic_period("2023-12-12") == "finals"
    assert label_academic_period("2025-03-25") == "spring_break"
    assert label_academic_period("2024-07-04") == "summer"
    assert label_academic_period("2022-10-05") == "instruction"


def test_label_series_keeps_index_and_handles_timestamps():
    s = pd.Series(pd.to_datetime(["2024-12-07 23:30", "2025-01-02 08:00"]), index=[10, 11])
    out = label_academic_period(s)
    assert list(out) == ["rrr_week", "winter_break"]
    assert list(out.index) == [10, 11]


def test_label_timezone_aware_uses_pacific_date():
    # 2023-12-16 03:00 UTC is still Dec 15 (finals) in Berkeley
    ts = pd.Series(pd.to_datetime(["2023-12-16 03:00"]).tz_localize("UTC"))
    assert label_academic_period(ts).iloc[0] == "finals"


def test_is_game_day():
    assert is_game_day("2025-10-17")          # Friday home game vs North Carolina
    assert not is_game_day("2025-10-18")
    out = is_game_day(pd.Series(["2023-09-09", "2023-09-10"]))
    assert list(out) == [True, False]
