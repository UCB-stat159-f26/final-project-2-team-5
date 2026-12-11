import pandas as pd
from pathlib import Path

from astral import LocationInfo
from astral.sun import sun
from zoneinfo import ZoneInfo

def load_clean(dataset):
    """Load a cleaned dataset and parse its timestamps."""
    data_dir = Path(__file__).resolve().parent.parent / "data" / "processed"
    return pd.read_csv(data_dir / f"{dataset}_clean.csv",parse_dates=["timestamp"])


def assign_time_block(ts):
    """Assign a Pacific-time timestamp to one of four time blocks."""
    day = ts.day_of_week
    hour = ts.hour
    if (day in [4, 5] and hour >= 22) or (
        day in [5, 6] and hour < 3
    ):
        return "Weekend nighttime"
        
    if 6 <= hour < 22:
        if day < 5:
            return "Weekday daytime"
        else:
            return "Weekend daytime"

    return "Weekday nighttime"


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CALENDAR_CSV = DATA_DIR / "uc_berkeley_academic_calendar_daily.csv"
GAMES_CSV = DATA_DIR / "cal_football_home_games.csv"


def _to_local_dates(dates):
    """Convert dates or timestamps to timezone-naive Pacific calendar dates."""
    ts = pd.to_datetime(pd.Series(dates))
    if ts.dt.tz is not None:
        ts = ts.dt.tz_convert("America/Los_Angeles").dt.tz_localize(None)
    return ts.dt.normalize()


def label_academic_period(dates):
    """Label each date with its UC Berkeley academic period.

    Parameters
    ----------
    dates : date-like, list, or pandas Series
        Dates or timestamps between 2020-08-01 and 2027-01-18.

    Returns
    -------
    str or pandas Series
        One of: instruction, thanksgiving_break, rrr_week, finals,
        winter_break, spring_break, summer. Dates outside the calendar
        get NaN. A single date returns a single string.
    """
    calendar = pd.read_csv(CALENDAR_CSV, parse_dates=["date"]).set_index("date")["period"]
    scalar = pd.api.types.is_scalar(dates)
    labels = _to_local_dates([dates] if scalar else dates).map(calendar)
    if isinstance(dates, pd.Series):
        labels.index = dates.index
    return labels.iloc[0] if scalar else labels


def is_game_day(dates):
    """Return True for dates when Cal football played at Memorial Stadium.

    Parameters
    ----------
    dates : date-like, list, or pandas Series

    Returns
    -------
    bool or pandas Series of bool
    """
    games = set(pd.to_datetime(pd.read_csv(GAMES_CSV)["game_date"]))
    scalar = pd.api.types.is_scalar(dates)
    flags = _to_local_dates([dates] if scalar else dates).isin(games)
    if isinstance(dates, pd.Series):
        flags.index = dates.index
    return bool(flags.iloc[0]) if scalar else flags

def is_dark(ts):
    """Determine whether a timestamp occurs after dark in Berkeley.
    Args:
        ts (str or pd.Timestamp): Time to check. Naive times are treated
            as Berkeley local time.

    Returns:
        bool: True before sunrise or after sunset; otherwise False.
    """
    timestamp = pd.Timestamp(ts)
    timezone = ZoneInfo("America/Los_Angeles")

    if timestamp.tzinfo is None:
        timestamp = timestamp.tz_localize(timezone,ambiguous=False,nonexistent="shift_forward")
    else:
        timestamp = timestamp.tz_convert(timezone)

    berkeley = LocationInfo("Berkeley", "California", "America/Los_Angeles",
        37.8715,
        -122.2730)

    sun_times = sun(berkeley.observer, date=timestamp.date(),tzinfo=timezone)

    sunrise = pd.Timestamp(sun_times["sunrise"])
    sunset = pd.Timestamp(sun_times["sunset"])

    return bool(timestamp < sunrise or timestamp >= sunset)


def rate_by_group(df, outcome, group):
    """Calculate the rate of a binary outcome within each group.
    Args:
        df (pd.DataFrame): Data containing the requested columns.
        outcome (str): Name of the Boolean or 0/1 outcome column.
        group (str): Name of the grouping column.

    Returns:
        pd.DataFrame: Each group and its outcome rate.
    """
    rates = df.groupby(group)[outcome].mean()
    return rates.reset_index(name="rate")
