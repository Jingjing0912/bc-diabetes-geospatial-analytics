# BC Diabetes Prevalence Across 16 HSDAs — Geospatial ETL & Longitudinal Analytics (2015/16–2024/25)

[![Tableau Public Dashboard](https://img.shields.io/badge/Tableau%20Public-Live%20Interactive%20Dashboard-E97627?logo=tableau&logoColor=white)](https://public.tableau.com/app/profile/jingjing.zhang6933/viz/BCDiabetesPrevalenceAcrossHealthServiceDeliveryAreas201516202425/BCDiabetesPrevalence)
[![Python GeoPandas](https://img.shields.io/badge/Python-GeoPandas%20%7C%20Matplotlib-3776AB?logo=python&logoColor=white)](#repository-structure)
[![Projection](https://img.shields.io/badge/Projection-BC%20Albers%20EPSG%3A3005-2E8B57)](#geospatial-methodology)

Reproducible **Python (`pandas`, `geopandas`, `matplotlib`) + Tableau** geospatial analytics pipeline dissolving British Columbia Community Health Service Area (CHSA 2022) polygons into all **16 official Health Service Delivery Areas (HSDAs)**, validating **100% 16-region spatial join coverage** across **10 fiscal years (`2015/16–2024/25`, 160 HSDA-year records + 10 provincial totals)** of BC Centre for Disease Control (BCCDC) Chronic Disease Registry surveillance data, and visualizing longitudinal disparities in **NAD83 / BC Albers (`EPSG:3005`)** and Tableau Public.

> **Live Interactive Dashboard:** [BC Diabetes Prevalence Dashboard, 16 HSDAs, 2015/16–2024/25 (Tableau Public)](https://public.tableau.com/app/profile/jingjing.zhang6933/viz/BCDiabetesPrevalenceAcrossHealthServiceDeliveryAreas201516202425/BCDiabetesPrevalence)

![Geographic Shift in Diabetes Prevalence Across BC HSDAs (2015/16 vs 2024/25)](outputs/bc_diabetes_prevalence_2015_vs_2024.png)

---

## Architecture & Pipeline

```mermaid
flowchart LR
    A["BCCDC Surveillance CSV<br/>data/bc_diabetes_prevalence.csv<br/>(170 rows, 2015/16–2024/25)"] --> B["python/01_clean_surveillance_data.py<br/>Strip comma thousands, schema validation,<br/>export data/tableau_ready_data.csv"]
    C["BC CHSA 2022 Boundaries<br/>data/chsa_2022_wgs.json<br/>(WGS84 EPSG:4326)"] --> D["python/02_build_hsda_spatial_join.py<br/>2-digit CHSA_CD -> 16 HSDA dissolve,<br/>assert 100% 16-region join (160 rows, 0 nulls)"]
    B --> D
    D --> E["python/03_plot_bc_albers_map.py<br/>Reproject to BC Albers (EPSG:3005),<br/>shared-scale 300-DPI comparison map"]
    D --> F["Tableau Public Dashboard<br/>Choropleth map, 16-region ranking,<br/>10-year trend & KPI cards"]
```

---

## Verified Analytical Findings (BC Chronic Disease Registry, 2015/16–2024/25)

**Indicator:** *Age-Standardized Prevalence of Diabetes (1+), All Ages, Both Sexes, Urban/Rural Combined (per 100 population; standardized to Statistics Canada 2021 postcensal estimates)*

* **Provincial Trend (All BC):** Age-standardized prevalence climbed from **9.10%** (`426,363` cases / `4,651,465` population) in `2015/16` to **9.90%** (`594,231` cases / `5,743,557` population) in `2024/25`, with an average **+0.61 percentage-point** 10-year increase across BC's 16 HSDAs.
* **More Than 2× Geographic Disparity (2024/25):** Prevalence in **Fraser South (13.20%)** is more than double **Kootenay Boundary (6.50%)**, with **Fraser East (12.20%)** and **Richmond (11.50%)** also substantially above the provincial average.
* **Fastest 10-Year Increases (`2015/16` → `2024/25`):** **Fraser South (+1.70 pp)**, **Richmond (+1.30 pp)**, **Northeast (+1.20 pp)**, **Fraser East (+1.00 pp)**, and **Northern Interior (+1.00 pp)** — while only **East Kootenay (-0.40 pp)** and **Kootenay Boundary (-0.20 pp)** declined slightly.

### Top & Bottom BC HSDAs (FY 2024/25)

| Rank | HSDA Region | Health Authority | 2015/16 Rate | 2024/25 Rate | 10-Year Change | 2024/25 Cases |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **1** | **Fraser South** | Fraser Health | 11.50% | **13.20%** | +1.70 pp | 122,108 |
| **2** | **Fraser East** | Fraser Health | 11.20% | **12.20%** | +1.00 pp | 44,943 |
| **3** | **Richmond** | Vancouver Coastal Health | 10.20% | **11.50%** | +1.30 pp | 30,974 |
| **4** | **Fraser North** | Fraser Health | 10.20% | **10.90%** | +0.70 pp | 82,544 |
| **5** | **Northern Interior** | Northern Health | 9.60% | **10.60%** | +1.00 pp | 16,745 |
| ... | *Provincial Benchmark (All BC)* | *All BC* | *9.10%* | ***9.90%*** | *+0.80 pp* | *594,231* |
| **15** | **East Kootenay** | Interior Health | 7.70% | **7.30%** | -0.40 pp | 8,114 |
| **16** | **Kootenay Boundary** | Interior Health | 6.70% | **6.50%** | -0.20 pp | 7,454 |

---

## Geospatial Methodology & Quality Controls

1. **Hierarchical Boundary Dissolve (CHSA → HSDA):** Rather than relying on mismatched external shapefiles, `python/02_build_hsda_spatial_join.py` parses the official 2-digit HSDA prefix from BC's 2022 Community Health Service Area (`CHSA_CD`, 231 polygons in TopoJSON) and geometrically dissolves sub-regions into all **16 canonical BC HSDA polygons**.
2. **Automated 100% Join Coverage Assertions:** Before writing spatial outputs, the script asserts exact set equality between GeoJSON HSDA names and BCCDC CSV regions (`csv_regions == geo_regions`), exact Cartesian row count (`16 regions × 10 fiscal years = 160 rows`), and `0` null values across all columns.
3. **Cartographically Accurate BC Projection (`EPSG:3005`):** Reprojects geometries from geographic `WGS84 (EPSG:4326)` to **NAD83 / BC Albers (`EPSG:3005`)**—the Government of British Columbia standard equal-area projection—so northern HSDAs are not distorted relative to the Lower Mainland and Vancouver Island, using a locked shared color scale (`vmin`–`vmax`) for valid decade-over-decade visual comparison.

---

## Repository Structure

```text
bc-diabetes-geospatial-analytics/
├── README.md                                        # Visual summary, findings, GIS methodology & setup
├── requirements.txt                                 # Python dependencies (pandas, geopandas, matplotlib, etc.)
├── .gitignore                                       # Excludes .venv/ and large regenerated GeoJSON files (29 MB+)
├── data/
│   ├── bc_diabetes_prevalence.csv                   # Raw BCCDC Chronic Disease Dashboard extract (170 rows)
│   ├── tableau_ready_data.csv                       # Cleansed longitudinal CSV feeding Tableau & spatial join
│   └── chsa_2022_wgs.json                           # Public BC CHSA 2022 TopoJSON (231 polygons, WGS84)
├── docs/
│   └── DATA_DICTIONARY.md                           # BCCDC BCCDR source notes, 16-HSDA lookup & GIS schema
├── outputs/
│   └── bc_diabetes_prevalence_2015_vs_2024.png      # 300-DPI BC Albers side-by-side choropleth comparison
└── python/
    ├── 01_clean_surveillance_data.py                # Cleans comma-formatted counts & validates 170-row extract
    ├── 02_build_hsda_spatial_join.py                # Dissolves CHSA -> 16 HSDAs & asserts 100% 160-row join
    └── 03_plot_bc_albers_map.py                     # Reprojects to EPSG:3005 & renders shared-scale comparison map
```

---

## How to Reproduce Locally

```bash
pip install -r requirements.txt

# Step 1: Clean BCCDC surveillance CSV -> data/tableau_ready_data.csv
python python/01_clean_surveillance_data.py

# Step 2: Dissolve CHSA -> 16 HSDAs, verify 100% join coverage & export GeoJSONs
python python/02_build_hsda_spatial_join.py

# Step 3: Reproject to BC Albers (EPSG:3005) & render 300-DPI comparison map
python python/03_plot_bc_albers_map.py
```

---

## Author

**Jingjing Zhang** — Data & Business Intelligence Analyst (Burnaby, BC)  
[GitHub](https://github.com/Jingjing0912) · [LinkedIn](https://www.linkedin.com/in/jingjing-zhang-data) · [Tableau Public](https://public.tableau.com/app/profile/jingjing.zhang6933)
