"""Automated tests for the Bike Sharing ETL pipeline."""
import pandas as pd
import pytest

from src.pipeline import REQUIRED_COLS, extract, load, main, transform

SAMPLE = "data/day_sample.csv"
EXPECTED = "expected/monthly_rentals.csv"


def make_df(rows):
    """Build a minimal raw DataFrame from (instant, dteday, cnt) tuples."""
    return pd.DataFrame(rows, columns=["instant", "dteday", "cnt"])


def test_extract_returns_15_rows_with_required_columns():
    """Sample file has 15 data rows and all required columns."""
    df = extract(SAMPLE)
    assert len(df) == 15
    for col in REQUIRED_COLS:
        assert col in df.columns


def test_extract_raises_on_missing_column(tmp_path):
    """A file without the cnt column produces a clear ValueError."""
    bad = tmp_path / "bad.csv"
    bad.write_text("instant,dteday\n1,2011-01-01\n")
    with pytest.raises(ValueError, match="cnt"):
        extract(bad)


def test_transform_sums_by_month_and_drops_duplicate():
    """Duplicate instant 1 is counted once: Jan = 100 + 50, Feb = 70."""
    df = make_df([
        (1, "2011-01-01", 100),
        (1, "2011-01-01", 100),   # duplicate
        (2, "2011-01-02", 50),
        (3, "2011-02-01", 70),
    ])
    summary, rejected = transform(df)
    assert summary.to_dict("records") == [
        {"year_month": "2011-01", "total_rentals": 150},
        {"year_month": "2011-02", "total_rentals": 70},
    ]
    assert rejected == 0


def test_missing_and_negative_counts_are_rejected():
    """Blank cnt and cnt = -5 are rejected; only the valid 100 is kept."""
    df = make_df([
        (1, "2011-01-01", 100),
        (2, "2011-01-02", None),  # missing
        (3, "2011-01-03", -5),    # invalid
    ])
    summary, rejected = transform(df)
    assert rejected == 2
    assert summary["total_rentals"].tolist() == [100]


def test_load_writes_expected_columns_and_values(tmp_path):
    """Saved CSV has year_month and total_rentals with the given values."""
    df = pd.DataFrame({"year_month": ["2011-01"], "total_rentals": [150]})
    out = load(df, tmp_path / "out.csv")
    saved = pd.read_csv(out)
    assert list(saved.columns) == ["year_month", "total_rentals"]
    assert saved.loc[0, "year_month"] == "2011-01"
    assert saved.loc[0, "total_rentals"] == 150


def test_full_pipeline_matches_expected_output(tmp_path):
    """Sample run produces exactly expected/monthly_rentals.csv."""
    out = tmp_path / "monthly.csv"
    main(SAMPLE, out)
    actual = pd.read_csv(out)
    expected = pd.read_csv(EXPECTED)
    pd.testing.assert_frame_equal(actual, expected)
