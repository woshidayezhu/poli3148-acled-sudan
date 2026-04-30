"""Basic raw data audit for the ACLED Sudan project.

This script reads the preserved raw ACLED CSV, prints a compact audit to the
console, and writes summary outputs under outputs/tables/. It does not modify
the raw data.
"""

from pathlib import Path
import sys

import pandas as pd


EXPECTED_COLUMNS = [
    "event_id_cnty",
    "event_date",
    "year",
    "disorder_type",
    "event_type",
    "sub_event_type",
    "actor1",
    "assoc_actor_1",
    "inter1",
    "actor2",
    "assoc_actor_2",
    "inter2",
    "interaction",
    "civilian_targeting",
    "iso",
    "region",
    "country",
    "admin1",
    "admin2",
    "admin3",
    "location",
    "latitude",
    "longitude",
    "geo_precision",
    "source",
    "source_scale",
    "notes",
    "fatalities",
    "tags",
    "timestamp",
]


def counts_for_column(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Return a value-count table for a column, including missing values."""
    if column not in df.columns:
        return pd.DataFrame(columns=[column, "count"])

    return (
        df[column]
        .fillna("<missing>")
        .value_counts(dropna=False)
        .rename_axis(column)
        .reset_index(name="count")
    )


def parse_event_dates(series: pd.Series) -> pd.Series:
    """Parse ACLED event_date values while tolerating common export formats."""
    parsed = pd.to_datetime(series, errors="coerce")
    if parsed.notna().sum() == 0:
        parsed = pd.to_datetime(series, errors="coerce", dayfirst=True)
    return parsed


def format_counts(counts: pd.DataFrame) -> str:
    if counts.empty:
        return "(column missing)"
    return counts.to_string(index=False)


def main() -> int:
    project_root = Path(__file__).resolve().parents[1]
    raw_path = project_root / "data" / "raw" / "acled_sudan_2022_2025.csv"
    output_dir = project_root / "outputs" / "tables"

    if not raw_path.exists():
        raise FileNotFoundError(
            f"Raw CSV not found at {raw_path}. Copy the ACLED export into "
            "data/raw/acled_sudan_2022_2025.csv before running this audit."
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_path, low_memory=False)

    missing_expected = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    extra_columns = [col for col in df.columns if col not in EXPECTED_COLUMNS]

    if "event_date" in df.columns:
        event_dates = parse_event_dates(df["event_date"])
        valid_dates = event_dates.dropna()
        if valid_dates.empty:
            date_range_text = "No parseable event_date values found."
        else:
            date_range_text = (
                f"{valid_dates.min().date()} to {valid_dates.max().date()} "
                f"({valid_dates.notna().sum()} parseable values)"
            )
    else:
        date_range_text = "event_date column missing."

    country_counts = counts_for_column(df, "country")
    event_type_counts = counts_for_column(df, "event_type")
    disorder_type_counts = counts_for_column(df, "disorder_type")
    admin1_counts = counts_for_column(df, "admin1")

    missingness = (
        df.isna()
        .sum()
        .rename("missing_count")
        .reset_index()
        .rename(columns={"index": "column"})
    )
    missingness["missing_percent"] = (
        missingness["missing_count"] / len(df) * 100 if len(df) else 0
    )
    missingness["dtype"] = missingness["column"].map(
        lambda col: str(df[col].dtype) if col in df.columns else ""
    )

    if "fatalities" in df.columns:
        fatalities = pd.to_numeric(df["fatalities"], errors="coerce")
        fatalities_summary = fatalities.describe().to_string()
        fatalities_total = fatalities.sum(skipna=True)
        fatalities_text = (
            "Reported fatalities summary:\n"
            f"{fatalities_summary}\n"
            f"Total reported fatalities: {fatalities_total:,.0f}"
        )
    else:
        fatalities_text = "fatalities column missing."

    summary_lines = [
        "Raw ACLED Sudan Data Audit",
        "=" * 27,
        "",
        f"Raw file: {raw_path}",
        f"Shape: {df.shape[0]:,} rows x {df.shape[1]:,} columns",
        "",
        "Columns:",
        "\n".join(f"- {col}" for col in df.columns),
        "",
        "Expected column validation:",
        (
            "All expected columns are present."
            if not missing_expected
            else "Missing expected columns: " + ", ".join(missing_expected)
        ),
        (
            "No extra columns beyond the expected list."
            if not extra_columns
            else "Extra columns in raw export: " + ", ".join(extra_columns)
        ),
        "",
        f"Date range based on event_date: {date_range_text}",
        "",
        "Country values and counts:",
        format_counts(country_counts),
        "",
        "Event type counts:",
        format_counts(event_type_counts),
        "",
        "Disorder type counts:",
        format_counts(disorder_type_counts),
        "",
        "Admin1 counts:",
        format_counts(admin1_counts),
        "",
        fatalities_text,
        "",
        "Missing value counts:",
        missingness[["column", "missing_count", "missing_percent", "dtype"]].to_string(
            index=False
        ),
        "",
    ]
    summary_text = "\n".join(summary_lines)

    print(summary_text)
    print("First 5 rows:")
    print(df.head().to_string(index=False))

    (output_dir / "raw_data_audit_summary.txt").write_text(
        summary_text + "\n\nFirst 5 rows:\n" + df.head().to_string(index=False) + "\n",
        encoding="utf-8",
    )
    missingness.to_csv(output_dir / "raw_missingness.csv", index=False)
    event_type_counts.to_csv(output_dir / "raw_event_type_counts.csv", index=False)
    disorder_type_counts.to_csv(output_dir / "raw_disorder_type_counts.csv", index=False)
    admin1_counts.to_csv(output_dir / "raw_admin1_counts.csv", index=False)

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
