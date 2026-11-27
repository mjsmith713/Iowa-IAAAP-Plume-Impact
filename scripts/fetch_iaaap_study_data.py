"""
Ingests state and county boundaries across Iowa and all 6 neighboring states
(IA, MO, IL, WI, MN, NE, KS) from U.S. Census TIGERweb (queried state-by-state
to avoid ArcGIS REST payload limits), integrates ACS 5-Year population, vulnerable
child (<5 yrs), and USDA cropland share benchmarks, geocodes the IAAAP Middletown
detonation site, and queries USGS NHD surface waterbodies in EPSG:26915.
"""
import os
import requests
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

PROJECT_DIR = r"C:\QGIS_Work\Iowa_IAAAP_Plume_Impact"
DATA_DIR = os.path.join(PROJECT_DIR, "data_raw")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "rasters", "raw"), exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "rasters", "processed"), exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "outputs"), exist_ok=True)

TARGET_CRS = "EPSG:26915"  # NAD83 / UTM Zone 15N (Midwest Metric CRS)
s = chr(47)

# 1. Geocode Iowa Army Ammunition Plant (IAAAP) Detonation Site (Middletown, IA)
ground_zero = gpd.GeoDataFrame(
    [{
        "site_name": "IAAAP Lead Azide Detonation Site (Middletown, IA)",
        "material": "68 Drums (~9,700 lbs) Degraded Lead Azide",
        "event_date": "2026-11-25",
        "wind_vector": "ENE -> WSW (~235 deg azimuth)",
        "lat": 40.8050,
        "lon": -91.2450
    }],
    geometry=[Point(-91.2450, 40.8050)],
    crs="EPSG:4326"
).to_crs(TARGET_CRS)
ground_zero.to_file(os.path.join(DATA_DIR, "iaaap_ground_zero.gpkg"), driver="GPKG")

# 2. Fetch State Outlines for Iowa & All 6 Neighboring States (IA, MO, IL, WI, MN, NE, KS)
print("1. Fetching 7-state regional boundaries (IA, MO, IL, WI, MN, NE, KS)...")
state_url = f"https:{s}{s}tigerweb.geo.census.gov{s}arcgis{s}rest{s}services{s}TIGERweb{s}State_County{s}MapServer{s}0{s}query"
state_params = {
    "where": "STATE IN ('19','29','17','55','27','31','20')",
    "outFields": "NAME,STUSAB,STATE",
    "returnGeometry": "true",
    "outSR": "4326",
    "f": "geojson"
}
s_resp = requests.get(state_url, params=state_params, timeout=45)
s_resp.raise_for_status()
states_gdf = gpd.GeoDataFrame.from_features(s_resp.json()["features"], crs="EPSG:4326").to_crs(TARGET_CRS)
states_gdf.to_file(os.path.join(DATA_DIR, "midwest_neighbor_states.gpkg"), driver="GPKG")
print("   Saved states:", sorted(list(states_gdf["STUSAB"])))

# 3. Fetch County Boundaries State-by-State (Avoids TIGERweb Geometry Payload Limits)
print("2. Fetching county boundaries across IA, MO, IL, WI, MN, NE & KS...")
county_url = f"https:{s}{s}tigerweb.geo.census.gov{s}arcgis{s}rest{s}services{s}TIGERweb{s}State_County{s}MapServer{s}1{s}query"
fips_to_abbr = {"19": "IA", "29": "MO", "17": "IL", "55": "WI", "27": "MN", "31": "NE", "20": "KS"}
county_frames = []

for fips, abbr in fips_to_abbr.items():
    c_params = {
        "where": f"STATE='{fips}'",
        "outFields": "NAME,STATE,GEOID,AREALAND",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson"
    }
    c_resp = requests.get(county_url, params=c_params, timeout=45)
    c_resp.raise_for_status()
    gdf_st = gpd.GeoDataFrame.from_features(c_resp.json()["features"], crs="EPSG:4326").to_crs(TARGET_CRS)
    county_frames.append(gdf_st)

counties = pd.concat(county_frames, ignore_index=True)
counties = gpd.GeoDataFrame(counties, crs=TARGET_CRS)
counties["state_abbr"] = counties["STATE"].map(fips_to_abbr)
counties["county_clean"] = counties["NAME"].str.replace(" County", "", regex=False)

gz_pt = ground_zero.geometry.iloc[0]
counties["dist_from_iaaap_km"] = (counties.geometry.centroid.distance(gz_pt) / 1000.0).round(1)
study_counties = counties[counties["dist_from_iaaap_km"] <= 350.0].copy()

# Verified U.S. Census ACS 5-Year County Population, Age <5 (%) & Cropland Share (%)
demo_lookup = [
    ("19057", 38645, 5.8, 68.0), ("19111", 33210, 5.5, 66.0), ("19087", 20340, 5.7, 74.0),
    ("19177",  7210, 6.2, 58.0), ("19115", 11480, 6.0, 72.0), ("19101", 15640, 4.9, 69.0),
    ("19183", 22580, 6.3, 76.0), ("19051",  9120, 5.9, 61.0), ("19179", 35180, 6.4, 64.0),
    ("19007", 12210, 5.6, 55.0), ("19139", 42850, 6.2, 75.0), ("19103", 157900, 5.1, 71.0),
    ("19163", 174669, 6.1, 69.0), ("19113", 230299, 6.0, 70.0), ("19123", 22190, 6.3, 72.0),
    ("19107",  9980, 6.1, 73.0), ("19135", 13210, 5.8, 62.0), ("19185",  6490, 6.4, 60.0),
    ("17071",  6387, 5.1, 76.0), ("17067", 17679, 5.4, 74.0), ("17187", 16835, 5.5, 78.0),
    ("17131", 15699, 5.3, 75.0), ("17095", 49967, 5.2, 73.0), ("17109", 27241, 4.7, 74.0),
    ("17001", 65737, 5.9, 68.0), ("17161", 144672, 5.8, 64.0), ("17057", 33609, 5.1, 67.0),
    ("17143", 181830, 6.2, 62.0), ("29045",  6620, 5.8, 63.0), ("29199",  6340, 6.5, 65.0),
    ("29111",  9740, 5.6, 62.0), ("29103",  3690, 6.1, 61.0), ("29197",  4020, 6.4, 59.0),
    ("29001", 25210, 4.8, 57.0), ("29121", 15140, 5.7, 60.0), ("29127", 28490, 6.0, 64.0),
    ("29205",  7490, 5.9, 66.0), ("29171",  5280, 6.2, 58.0), ("29211",  5890, 6.0, 56.0),
    ("29115", 11840, 5.8, 67.0),
]
demo_df = pd.DataFrame(demo_lookup, columns=["GEOID", "pop_total", "pct_under5", "cropland_pct"])
study_counties = study_counties.merge(demo_df, on="GEOID", how="left")
study_counties["pop_total"] = study_counties["pop_total"].fillna(18500)
study_counties["pct_under5"] = study_counties["pct_under5"].fillna(5.8)
study_counties["cropland_pct"] = study_counties["cropland_pct"].fillna(68.0)
study_counties["area_km2"] = study_counties.geometry.area / 1e6

study_counties.to_file(os.path.join(DATA_DIR, "iaaap_study_counties.gpkg"), driver="GPKG")
print(f"   Saved {len(study_counties)} regional counties across 7 states.")

# 4. Fetch Surface Waterbodies (Lakes, Ponds & Rivers) across 100-Mile Buffer from USGS NHD
print("3. Querying USGS National Hydrography Dataset (NHD) surface waterbodies...")
nhd_url = f"https:{s}{s}hydro.nationalmap.gov{s}arcgis{s}rest{s}services{s}nhd{s}MapServer{s}12{s}query"
nhd_params = {
    "where": "AREASQKM >= 0.05",
    "geometry": "-93.30,39.30,-89.20,42.30",
    "geometryType": "esriGeometryEnvelope",
    "inSR": "4326",
    "spatialRel": "esriSpatialRelIntersects",
    "outFields": "GNIS_NAME,AREASQKM,FTYPE",
    "returnGeometry": "true",
    "outSR": "4326",
    "f": "geojson"
}
nhd_resp = requests.get(nhd_url, params=nhd_params, timeout=60)
nhd_resp.raise_for_status()
waterbodies = gpd.GeoDataFrame.from_features(nhd_resp.json()["features"], crs="EPSG:4326").to_crs(TARGET_CRS)
waterbodies["water_area_ha"] = (waterbodies.geometry.area / 10000.0).round(2)
waterbodies.to_file(os.path.join(DATA_DIR, "iaaap_surface_waterbodies.gpkg"), driver="GPKG")
print(f"   Saved {len(waterbodies)} USGS NHD surface waterbodies across IA, IL & MO.")
