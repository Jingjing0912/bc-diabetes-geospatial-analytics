"""
Step 2: Dissolve BC CHSA 2022 polygons into 16 canonical HSDA boundaries and
execute a validated spatial join with longitudinal diabetes prevalence metrics.

Outputs:
- `data/bc_hsda_boundaries.geojson`: Standalone 16-HSDA boundary file for Tableau relationships.
- `data/bc_diabetes_hsda_spatial.geojson`: 160-row spatial panel (16 HSDAs x 10 fiscal years)
  for Python/GeoPandas mapping (`03_plot_bc_albers_map.py`).

Usage:
    python python/02_build_hsda_spatial_join.py
"""

from __future__ import annotations

import argparse
from pathlib import Path
import geopandas as gpd
import pandas as pd

# Official BC Stats / Ministry of Health 2-digit HSDA code lookup (first 2 digits of CHSA_CD)
HSDA_CODE_MAP: dict[str, str] = {
    "11": "East Kootenay",
    "12": "Kootenay Boundary",
    "13": "Okanagan",
    "14": "Thompson Cariboo Shuswap",
    "21": "Fraser East",
    "22": "Fraser North",
    "23": "Fraser South",
    "31": "Richmond",
    "32": "Vancouver",
    "33": "North Shore/Coast Garibaldi",
    "41": "South Vancouver Island",
    "42": "Central Vancouver Island",
    "43": "North Vancouver Island",
    "51": "Northwest",
    "52": "Northern Interior",
    "53": "Northeast",
}


def build_hsda_spatial_join(
    chsa_path: Path,
    csv_path: Path,
    boundaries_out: Path,
    spatial_panel_out: Path,
) -> gpd.GeoDataFrame:
    """Dissolve CHSA polygons to 16 HSDAs, assert 100% join coverage, and export GeoJSONs."""
    if not chsa_path.exists():
        raise FileNotFoundError(f"CHSA GeoJSON not found: {chsa_path}")
    if not csv_path.exists():
        raise FileNotFoundError(f"Cleansed diabetes CSV not found: {csv_path}")

    gdf_chsa = gpd.read_file(chsa_path)
    df_health = pd.read_csv(csv_path)

    # Extract 2-digit HSDA code from CHSA_CD and map to canonical BC HSDA names
    gdf_chsa["HSDA_CD"] = gdf_chsa["CHSA_CD"].astype(str).str[:2]
    gdf_chsa["HSDA_Name"] = gdf_chsa["HSDA_CD"].map(HSDA_CODE_MAP)

    unmapped_codes = gdf_chsa.loc[gdf_chsa["HSDA_Name"].isna(), "HSDA_CD"].unique().tolist()
    assert not unmapped_codes, f"Found unmapped CHSA prefix codes: {unmapped_codes}"

    # Dissolve CHSA sub-polygons into 16 clean HSDA boundaries
    gdf_hsda = gdf_chsa[["HSDA_CD", "HSDA_Name", "geometry"]].dissolve(
        by=["HSDA_CD", "HSDA_Name"],
        as_index=False,
    )
    assert len(gdf_hsda) == 16, f"Expected 16 dissolved HSDA polygons, got {len(gdf_hsda)}."

    # Active join-coverage validation (100% match across all 16 BC HSDAs)
    df_hsda = df_health[df_health["Region"] != "All"].copy()
    geo_regions = set(gdf_hsda["HSDA_Name"].unique())
    csv_regions = set(df_hsda["Region"].unique())

    missing_from_geo = csv_regions - geo_regions
    missing_from_csv = geo_regions - csv_regions
    assert not missing_from_geo, f"CSV regions missing from GeoJSON: {missing_from_geo}"
    assert not missing_from_csv, f"GeoJSON regions missing from CSV: {missing_from_csv}"

    # Inner join spatial geometries with 10-year longitudinal surveillance data
    merged_gdf = gdf_hsda.merge(
        df_hsda,
        left_on="HSDA_Name",
        right_on="Region",
        how="inner",
    ).drop(columns=["Region"])

    expected_panel_rows = 16 * df_hsda["Fiscal_Year"].nunique()
    assert len(merged_gdf) == expected_panel_rows, (
        f"Expected {expected_panel_rows} spatial panel rows, got {len(merged_gdf)}."
    )
    assert int(merged_gdf.isna().sum().sum()) == 0, "Unexpected null values after spatial join."

    boundaries_out.parent.mkdir(parents=True, exist_ok=True)
    spatial_panel_out.parent.mkdir(parents=True, exist_ok=True)

    gdf_hsda.to_file(boundaries_out, driver="GeoJSON")
    merged_gdf.to_file(spatial_panel_out, driver="GeoJSON")

    print("=== Step 2: CHSA -> HSDA Spatial Join QA Summary ===")
    print(f"  Input CHSA polygons:      {len(gdf_chsa):,}")
    print(f"  Dissolved HSDA polygons:  {len(gdf_hsda)} / 16 (100% join coverage verified)")
    print(f"  Merged spatial panel:     {merged_gdf.shape[0]} rows x {merged_gdf.shape[1]} cols (0 nulls)")
    print(f"[OK] Saved HSDA boundaries to:  {boundaries_out}")
    print(f"[OK] Saved spatial panel to:    {spatial_panel_out}")
    return merged_gdf


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Dissolve BC CHSA polygons to 16 HSDAs and join diabetes data.")
    parser.add_argument("--chsa", type=Path, default=Path("data/chsa_2022_wgs.json"))
    parser.add_argument("--csv", type=Path, default=Path("data/tableau_ready_data.csv"))
    parser.add_argument("--boundaries-out", type=Path, default=Path("data/bc_hsda_boundaries.geojson"))
    parser.add_argument("--spatial-out", type=Path, default=Path("data/bc_diabetes_hsda_spatial.geojson"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    build_hsda_spatial_join(args.chsa, args.csv, args.boundaries_out, args.spatial_out)
