"""
Step 1: Clean and validate BC Chronic Disease Registry (BCCDC) diabetes prevalence data.

Reads `data/bc_diabetes_prevalence.csv` (comma-formatted counts/populations across
10 fiscal years and 16 BC HSDAs + Provincial 'All BC' benchmark), standardizes
column names, validates schema and row completeness (170 rows), and exports
`data/tableau_ready_data.csv`.

Usage:
    python python/01_clean_surveillance_data.py
"""

from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd

REQUIRED_SOURCE_COLUMNS = [
    "Health Authority",
    "Region Description / HSDA",
    "Fiscal Year",
    "Count",
    "Population",
    "Rate",
]


def clean_surveillance_data(input_path: Path, output_path: Path) -> pd.DataFrame:
    """Clean raw BCCDC CSV extract and validate longitudinal completeness."""
    if not input_path.exists():
        raise FileNotFoundError(f"Raw BCCDC CSV not found: {input_path}")

    df = pd.read_csv(input_path, thousands=",")
    missing_cols = [c for c in REQUIRED_SOURCE_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected source columns: {missing_cols}")

    df_final = (
        df[REQUIRED_SOURCE_COLUMNS]
        .rename(
            columns={
                "Health Authority": "Health_Authority",
                "Region Description / HSDA": "Region",
                "Fiscal Year": "Fiscal_Year",
            }
        )
        .copy()
    )

    # Provincial aggregate rows leave HSDA description blank; label explicitly as 'All'
    df_final["Region"] = df_final["Region"].fillna("All").astype(str).str.strip()
    df_final["Health_Authority"] = df_final["Health_Authority"].astype(str).str.strip()
    df_final["Fiscal_Year"] = df_final["Fiscal_Year"].astype(str).str.strip()

    # Enforce numeric types and sanity bounds
    for col in ("Count", "Population", "Rate"):
        df_final[col] = pd.to_numeric(df_final[col], errors="raise")

    assert (df_final["Count"] > 0).all(), "Detected non-positive diabetes case count."
    assert (df_final["Population"] >= df_final["Count"]).all(), "Population cannot be less than Count."
    assert df_final["Rate"].between(0, 100).all(), "Prevalence rate outside 0-100% bounds."

    n_hsda = df_final.loc[df_final["Region"] != "All", "Region"].nunique()
    n_years = df_final["Fiscal_Year"].nunique()
    expected_rows = (n_hsda + 1) * n_years
    assert len(df_final) == expected_rows, (
        f"Expected {expected_rows} rows ({n_hsda} HSDAs + All x {n_years} FYs), found {len(df_final)}."
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_final.to_csv(output_path, index=False)

    print("=== Step 1: BCCDC Surveillance Cleaning Summary ===")
    print(f"  Total validated rows: {len(df_final):,} ({n_hsda} HSDAs + All BC x {n_years} fiscal years)")
    print(f"  Fiscal years:         {df_final['Fiscal_Year'].min()} to {df_final['Fiscal_Year'].max()}")
    print(f"  Null count:           {int(df_final.isna().sum().sum())}")
    print(f"[OK] Saved cleansed dataset to: {output_path}")
    return df_final


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Clean BCCDC diabetes prevalence CSV extract.")
    parser.add_argument("--input", type=Path, default=Path("data/bc_diabetes_prevalence.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/tableau_ready_data.csv"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    clean_surveillance_data(args.input, args.output)
