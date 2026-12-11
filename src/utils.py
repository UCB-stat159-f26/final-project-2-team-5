import pandas as pd
from pathlib import Path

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