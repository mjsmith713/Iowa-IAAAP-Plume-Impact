# Geospatial Development Journal: IAAAP Multi-State Plume & 10-Year Health Impact

## Entry 1: Multi-State Boundary, Demographic & Hydrologic Ingestion (`EPSG:26915`)
* **Objective:** Standardize Iowa and all six neighboring Midwest states (`IA, IL, MO, WI, MN, NE, KS`), county ACS demographics (`pop_total`, `pct_under5`), and `1,867` USGS NHD surface waterbodies into `NAD83 / UTM Zone 15N (EPSG:26915)`.
* **Technical Solutions:** Queried U.S. Census TIGERweb state-by-state (`STATE='19'`, etc.) to prevent ArcGIS REST geometry payload timeouts and intersected county polygons with directional and radial dispersion envelopes.

## Entry 2: Radial Buffer vs. Wind-Advected Plume & 10-Year Health Trajectory (`2026–2036`)
* **Objective:** Contrast an isotropic `100-mile` emergency buffer against the `ENE → WSW` (`~235°` azimuth) wind-advected plume and model 10-year topsoil lead retention (`92.3%` unmitigated vs. `19.2%` remediated by 2036).

## Entry 3: Cartographic Production (`ANSI B` `17" × 11"`)
* **Objective:** Produce a 300-DPI multi-state cartographic poster (`PDF` + `PNG`) pairing concentric plume scenarios, state borders, NHD surface water, and the 4-panel statistical trajectory figure in QGIS 3.44.
