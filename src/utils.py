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
        timestamp = timestamp.tz_localize(timezone)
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