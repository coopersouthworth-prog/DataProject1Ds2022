import sys
import time
from pathlib import Path

import pandas as pd

REQUIRED_COLS = ["instant", "dteday", "cnt"]
DEFAULT_INPUT = "data/day_sample.csv"
DEFAULT_OUTPUT = "output/monthly_rentals.csv"


def extract(path):
    """Read the raw daily CSV and confirm the required columns exist.

    Args:
        path: Path to a CSV in the UCI Bike Sharing day.csv format.

    Returns:
        A DataFrame with one row per line of the file.

    Raises:
        ValueError: If any column in REQUIRED_COLS is missing.
    """
    df = pd.read_csv(path)
    missing = set(REQUIRED_COLS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    return df


def transform(df):
    """Clean daily records and aggregate them into monthly totals.

    Steps:
        1. Drop duplicate records (same `instant` ID), keeping the first.
        2. Convert `dteday` to datetime and `cnt` to numeric; bad values -> NaN.
        3. Reject rows with a missing/invalid date or a missing/negative count.
        4. Derive `year_month` (YYYY-MM) from the date.
        5. Sum `cnt` by month into `total_rentals`.

    Args:
        df: Raw DataFrame from extract().

    Returns:
        A tuple (summary, rejected_count) where summary has columns
        `year_month` and `total_rentals`, sorted by month.
    """
    clean = df.drop_duplicates(subset="instant", keep="first").copy()
    clean["dteday"] = pd.to_datetime(clean["dteday"], errors="coerce")
    clean["cnt"] = pd.to_numeric(clean["cnt"], errors="coerce")

    valid = clean["dteday"].notna() & clean["cnt"].notna() & (clean["cnt"] >= 0)
    rejected_count = int((~valid).sum())
    clean = clean[valid].copy()

    clean["year_month"] = clean["dteday"].dt.strftime("%Y-%m")
    summary = (
        clean.groupby("year_month", as_index=False)["cnt"]
        .sum()
        .rename(columns={"cnt": "total_rentals"})
        .sort_values("year_month")
        .reset_index(drop=True)
    )
    summary["total_rentals"] = summary["total_rentals"].astype(int)
    return summary, rejected_count


def load(df, path):
    """Write the summary DataFrame to CSV, creating parent folders if needed.

    Args:
        df: DataFrame to save.
        path: Destination CSV path.

    Returns:
        The Path that was written.
    """
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    return out_path


def main(in_path=DEFAULT_INPUT, out_path=DEFAULT_OUTPUT):
    """Run extract -> transform -> load and print run metrics."""
    start = time.perf_counter()
    raw = extract(in_path)
    summary, rejected = transform(raw)
    saved = load(summary, out_path)
    elapsed = time.perf_counter() - start

    print(f"Records read:       {len(raw)}")
    print(f"Duplicates dropped: {len(raw) - raw['instant'].nunique()}")
    print(f"Records rejected:   {rejected}")
    print(f"Rows written:       {len(summary)}")
    print(f"Output:             {saved}")
    print(f"Elapsed:            {elapsed:.3f}s")
    return summary


if __name__ == "__main__":
    main(*sys.argv[1:])
