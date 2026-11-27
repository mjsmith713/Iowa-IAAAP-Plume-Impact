# Multi-State Atmospheric Plume Modeling, Five-Domain Environmental Exposure & 10-Year Health Risk Trajectory (2026–2036): IAAAP Lead Azide Detonation, Middletown, Iowa

**Author:** Micah Smith | **Coordinate Reference System:** `NAD83 / UTM Zone 15N (EPSG:26915)`

## Executive Summary
Following the controlled detonation of ~9,700 lbs (68 drums) of degraded lead azide at the **Iowa Army Ammunition Plant (IAAAP)** in Middletown, Iowa (`November 25, 2026`), particulate lead dispersion and persistent topsoil deposition pose multi-jurisdictional environmental and public health questions across the Midwest. This spatial engineering study evaluates **five interconnected environmental and human domains**—**Atmosphere**, **Topsoil & Cropland**, **Forest & Riparian Vegetation**, **Surface Waterbodies**, and **Downwind Citizens & Pediatric Cohorts**—across **Iowa and all six neighboring states (`IA, IL, MO, WI, MN, NE, KS`)**, contrasting an **isotropic `100-mile` radial emergency buffer** against a **directional `ENE → WSW` wind-advected plume** and projecting **10-year (`2026–2036`) cumulative health risks**.

![IAAAP Multi-State Plume & 10-Year Health Impact Poster](outputs/Iowa_IAAAP_Plume_Poster.png)

---

## Key Five-Domain Spatial & 10-Year Projection Findings
* **Isotropic `100-Mile` Radial Emergency Buffer (`31,363 sq mi` across `IA, IL, MO`):**
  * **Citizens & Vulnerable Children:** **`1,870,566` total residents**, including **`108,504` children under age 5**
  * **Topsoil & Vegetation Interception:** **`13,567,385` acres** of row-crop agricultural topsoil and **`4,229,150` acres** of forest/riparian vegetation
  * **Surface Water Exposure:** **`1,337` USGS National Hydrography Dataset (`NHD`)** farm ponds, reservoirs, and river segments
* **10-Year Topsoil Lead Persistence & Health Risk Trajectory (`2026–2036`):**
  * **Unmitigated Baseline:** Because particulate lead binds tightly to clay and organic topsoil (`0–15 cm`), **`92.3%`** of deposited topsoil lead remains bioavailable in **2036**, driving the cumulative health risk index to **`47.7`** (`2,402` cumulative children aged `0–5` exposed inside the `~148 sq mi` primary fallout zone).
  * **Active EPA Soil Excavation & Phosphate Stabilization:** Reduces bioavailable topsoil lead to **`19.2%`** by **2036** and cuts cumulative 10-year health risk by **~79% (`9.9` vs. `47.7`)**.

![Five-Domain Exposure & 10-Year Trajectory Chart](outputs/iaaap_plume_impact_chart.png)

---

## Repository Structure
```text
Iowa_IAAAP_Plume_Impact/
├── scripts/
│   ├── fetch_iaaap_study_data.py        # 7-state Census TIGERweb/ACS & USGS NHD ingestion (EPSG:26915)
│   ├── model_plume_exposure.py          # Radial vs. wind-advected plume modeling & 10-yr projection
│   └── make_iaaap_chart.py              # 4-panel 300-DPI validation & trajectory figure generator
├── data_raw/                            # Enriched counties, plume zones, NHD waterbodies & ground zero
├── outputs/
│   ├── Iowa_IAAAP_Plume_Poster.png      # 300-DPI 11"x17" QGIS cartographic poster
│   ├── Iowa_IAAAP_Plume_Poster.pdf      # Print-ready PDF poster export
│   ├── iaaap_plume_impact_chart.png     # 4-panel multi-state & 10-year trajectory chart
│   ├── iaaap_five_domain_impact_summary.csv
│   ├── iaaap_multistate_comparison.csv
│   └── iaaap_10yr_health_projection.csv
├── Iowa_IAAAP_Plume_Impact.qgz          # Self-contained QGIS 3.44 project file
├── JOURNAL.md                           # Geospatial workflow & calibration log
└── README.md                            # Project documentation
```
