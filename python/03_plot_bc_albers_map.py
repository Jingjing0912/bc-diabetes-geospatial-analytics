"""
Step 3: Render a side-by-side BC Albers (EPSG:3005) choropleth comparison map
contrasting Age-Standardized Diabetes Prevalence across all 16 BC HSDAs between
FY 2015/16 and FY 2024/25 on a shared color scale.

Usage:
    python python/03_plot_bc_albers_map.py
"""

from __future__ import annotations

import argparse
from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt


def plot_bc_diabetes_comparison(
    spatial_path: Path,
    output_image_path: Path,
    start_fy: str = "2015/16",
    end_fy: str = "2024/25",
) -> None:
    """Reproject spatial panel to BC Albers (EPSG:3005) and save 300-DPI side-by-side figure."""
    if not spatial_path.exists():
        raise FileNotFoundError(
            f"Merged spatial GeoJSON not found: {spatial_path}. "
            "Run python/02_build_hsda_spatial_join.py first."
        )

    gdf = gpd.read_file(spatial_path)

    # Reproject from WGS84 (EPSG:4326) to NAD83 / BC Albers (EPSG:3005) equal-area projection
    gdf_bc = gdf.to_crs(epsg=3005)

    gdf_start = gdf_bc[gdf_bc["Fiscal_Year"] == start_fy].copy()
    gdf_end = gdf_bc[gdf_bc["Fiscal_Year"] == end_fy].copy()
    assert len(gdf_start) == 16 and len(gdf_end) == 16, "Expected 16 HSDAs in both comparison years."

    # Lock shared min/max color scale across both fiscal years for unbiased comparison
    vmin = min(gdf_start["Rate"].min(), gdf_end["Rate"].min())
    vmax = max(gdf_start["Rate"].max(), gdf_end["Rate"].max())

    fig, axes = plt.subplots(1, 2, figsize=(16, 8.5), dpi=300)
    fig.subplots_adjust(bottom=0.22, top=0.88, wspace=0.05)
    cmap = "YlOrRd"

    for ax, frame, fy_label in (
        (axes[0], gdf_start, f"Fiscal Year {start_fy}"),
        (axes[1], gdf_end, f"Fiscal Year {end_fy}"),
    ):
        frame.plot(
            column="Rate",
            ax=ax,
            cmap=cmap,
            vmin=vmin,
            vmax=vmax,
            edgecolor="#555555",
            linewidth=0.6,
        )
        ax.set_title(fy_label, fontsize=14, fontweight="bold", pad=12)
        ax.axis("off")

    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=vmin, vmax=vmax))
    sm._A = []
    cbar_ax = fig.add_axes([0.25, 0.13, 0.5, 0.025])
    cbar = fig.colorbar(sm, cax=cbar_ax, orientation="horizontal")
    cbar.set_label(
        "Age-Standardized Diabetes Prevalence Rate (%, per 100 population)",
        fontsize=11,
        labelpad=6,
    )

    fig.suptitle(
        "Geographic Shift in Diabetes Prevalence Across BC Health Service Delivery Areas (HSDAs)",
        fontsize=16,
        fontweight="bold",
        y=0.95,
    )
    fig.text(
        0.5,
        0.02,
        "Source: BCCDC Chronic Disease Dashboard (BC Chronic Disease Registry) | Projection: NAD83 / BC Albers (EPSG:3005)",
        ha="center",
        va="bottom",
        fontsize=9,
        color="#666666",
    )

    output_image_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_image_path, dpi=300, bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)
    print(f"[OK] Saved 300-DPI BC Albers comparison map to: {output_image_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Plot 2015/16 vs 2024/25 BC HSDA diabetes choropleth map.")
    parser.add_argument("--spatial", type=Path, default=Path("data/bc_diabetes_hsda_spatial.geojson"))
    parser.add_argument("--output", type=Path, default=Path("outputs/bc_diabetes_prevalence_2015_vs_2024.png"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    plot_bc_diabetes_comparison(args.spatial, args.output)
