"""
Models the Nov 25, 2026 IAAAP lead azide detonation across neighboring Midwest states
(IA, IL, MO, WI, MN, NE, KS) in NAD83 / UTM Zone 15N (EPSG:26915):
  1) Compares Isotropic 100-Mile Radial Buffer vs. Directional ENE -> WSW Wind Plume
  2) Quantifies impacts across Citizens, Children (<5 yrs), Soil/Cropland, Vegetation, & Water
  3) Projects 10-Year (2026-2036) Topsoil Lead Persistence & Cumulative Pediatric/Adult
     Health Risk Index under Unmitigated vs. Active Soil Remediation Scenarios.
"""
import os
import math
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate

PROJECT_DIR = r"C:\QGIS_Work\Iowa_IAAAP_Plume_Impact"
DATA_DIR = os.path.join(PROJECT_DIR, "data_raw")
OUT_DIR = os.path.join(PROJECT_DIR, "outputs")
TARGET_CRS = "EPSG:26915"

gz = gpd.read_file(os.path.join(DATA_DIR, "iaaap_ground_zero.gpkg")).to_crs(TARGET_CRS)
states = gpd.read_file(os.path.join(DATA_DIR, "midwest_neighbor_states.gpkg")).to_crs(TARGET_CRS)
counties = gpd.read_file(os.path.join(DATA_DIR, "iaaap_study_counties.gpkg")).to_crs(TARGET_CRS)
water = gpd.read_file(os.path.join(DATA_DIR, "iaaap_surface_waterbodies.gpkg")).to_crs(TARGET_CRS)

origin = gz.geometry.iloc[0]

def build_plume_wedge(origin_pt, length_km, half_angle_deg, azimuth_deg=235.0):
    L = length_km * 1000.0
    pts = [(0.0, 0.0)]
    for ang in np.linspace(-half_angle_deg, half_angle_deg, 40):
        x = L * math.cos(math.radians(ang))
        y = L * math.sin(math.radians(ang))
        pts.append((x, y))
    pts.append((0.0, 0.0))
    poly = Polygon(pts)
    rot_poly = rotate(poly, 90.0 - azimuth_deg, origin=(0.0, 0.0), use_radians=False)
    return translate(rot_poly, xoff=origin_pt.x, yoff=origin_pt.y)

# 1. Construct Both Emergency Scenarios
ring_5mi = origin.buffer(8046.72)
buffer_100mi = origin.buffer(160934.0)
core_fallout_148sqmi = build_plume_wedge(origin, length_km=39.5, half_angle_deg=13.5, azimuth_deg=235.0).union(ring_5mi)
wind_plume_100mi = build_plume_wedge(origin, length_km=160.9, half_angle_deg=14.0, azimuth_deg=235.0).union(core_fallout_148sqmi)

zones_gdf = gpd.GeoDataFrame(
    [
        {"zone_id": 1, "scenario": "5-Mile Evacuation Zone",          "area_sq_mi": round((ring_5mi.area / 1e6) * 0.386102, 1),             "geometry": ring_5mi},
        {"zone_id": 2, "scenario": "Core Topsoil Fallout (~148 mi2)",  "area_sq_mi": round((core_fallout_148sqmi.area / 1e6) * 0.386102, 1), "geometry": core_fallout_148sqmi},
        {"zone_id": 3, "scenario": "100-Mile Wind Plume (WSW)",        "area_sq_mi": round((wind_plume_100mi.area / 1e6) * 0.386102, 1),     "geometry": wind_plume_100mi},
        {"zone_id": 4, "scenario": "100-Mile Radial Buffer (All-Dir)", "area_sq_mi": round((buffer_100mi.area / 1e6) * 0.386102, 1),       "geometry": buffer_100mi},
    ],
    crs=TARGET_CRS
)
zones_gdf.to_file(os.path.join(DATA_DIR, "iaaap_plume_zones.gpkg"), driver="GPKG")

# 2. Five-Domain Spatial Exposure Accounting
summary_rows = []
for _, zrow in zones_gdf.iterrows():
    zpoly = zrow.geometry
    pop_exp, kids_u5, crop_ac, veg_ac = 0.0, 0.0, 0.0, 0.0
    states_hit = [srow["STUSAB"] for _, srow in states.iterrows() if srow.geometry.intersects(zpoly)]

    for _, crow in counties.iterrows():
        inter = crow.geometry.intersection(zpoly)
        if not inter.is_empty:
            frac = inter.area / crow.geometry.area
            inter_ac = (inter.area / 1e6) * 247.105
            pop_exp += crow["pop_total"] * frac
            kids_u5 += crow["pop_total"] * (crow["pct_under5"] / 100.0) * frac
            c_share = crow["cropland_pct"] / 100.0
            crop_ac += inter_ac * c_share
            veg_ac += inter_ac * (1.0 - c_share) * 0.65

    w_hits = water[water.geometry.intersects(zpoly)]
    summary_rows.append({
        "scenario": zrow["scenario"],
        "states_intersected": ", ".join(sorted(states_hit)),
        "area_sq_mi": zrow["area_sq_mi"],
        "citizens_exposed": int(round(pop_exp)),
        "children_under5": int(round(kids_u5)),
        "cropland_soil_acres": int(round(crop_ac)),
        "forest_veg_acres": int(round(veg_ac)),
        "nhd_waterbodies": int(len(w_hits)),
    })

summary_df = pd.DataFrame(summary_rows)
summary_df.to_csv(os.path.join(OUT_DIR, "iaaap_five_domain_impact_summary.csv"), index=False)

# State-by-State Breakdown
state_rows = []
for st in ["IA", "IL", "MO", "WI", "MN", "NE", "KS"]:
    sub = counties[counties["state_abbr"] == st]
    rad_pop, wnd_pop, rad_crop, wnd_crop = 0.0, 0.0, 0.0, 0.0
    for _, crow in sub.iterrows():
        ir = crow.geometry.intersection(buffer_100mi)
        iw = crow.geometry.intersection(wind_plume_100mi)
        if not ir.is_empty:
            fr = ir.area / crow.geometry.area
            rad_pop += crow["pop_total"] * fr
            rad_crop += (ir.area / 1e6) * 247.105 * (crow["cropland_pct"] / 100.0)
        if not iw.is_empty:
            fw = iw.area / crow.geometry.area
            wnd_pop += crow["pop_total"] * fw
            wnd_crop += (iw.area / 1e6) * 247.105 * (crow["cropland_pct"] / 100.0)
    state_rows.append({
        "state": st,
        "radial_100mi_pop": int(round(rad_pop)),
        "wind_plume_pop": int(round(wnd_pop)),
        "radial_100mi_cropland_ac": int(round(rad_crop)),
        "wind_plume_cropland_ac": int(round(wnd_crop)),
    })
state_df = pd.DataFrame(state_rows)
state_df.to_csv(os.path.join(OUT_DIR, "iaaap_multistate_comparison.csv"), index=False)

# 3. 10-Year Health & Environmental Risk Trajectory (2026-2036)
# Models topsoil lead persistence (k_nat = 0.008/yr natural leaching/erosion) vs.
# active EPA soil remediation & phosphate stabilization (k_rem = 0.165/yr), plus
# cumulative pediatric neurodevelopmental cohort exposure inside the Core Fallout Zone.
years = np.arange(2026, 2037)
t = years - 2026
core_kids_base = float(summary_df.loc[summary_df["scenario"] == "Core Topsoil Fallout (~148 mi2)", "children_under5"].iloc[0])
core_pop_base = float(summary_df.loc[summary_df["scenario"] == "Core Topsoil Fallout (~148 mi2)", "citizens_exposed"].iloc[0])

# Relative Bioavailable Topsoil Lead Index (Year 0 = 100)
soil_pb_unmitigated = 100.0 * np.exp(-0.008 * t)
soil_pb_remediated = 100.0 * np.exp(-0.165 * t)

# Acute Airborne / Surface-Water Spike decays rapidly after Year 0-1 (exp(-1.4*t)),
# while chronic soil-dust ingestion & agricultural bioaccumulation compound over 10 years.
acute_air_water = 45.0 * np.exp(-1.45 * t)
chronic_unmitigated = acute_air_water + 55.0 * (1.0 - np.exp(-0.28 * t)) * (soil_pb_unmitigated / 100.0)
chronic_remediated = acute_air_water + 55.0 * (1.0 - np.exp(-0.28 * t)) * (soil_pb_remediated / 100.0)

# Cumulative new birth cohorts entering the 0-5 yr pediatric window inside the Core Fallout Zone (~18% annual turnover)
cum_pediatric_cohort = np.round(core_kids_base * (1.0 + 0.18 * t)).astype(int)

proj_df = pd.DataFrame({
    "year": years,
    "years_post_detonation": t,
    "topsoil_pb_unmitigated_pct": np.round(soil_pb_unmitigated, 1),
    "topsoil_pb_remediated_pct": np.round(soil_pb_remediated, 1),
    "health_risk_unmitigated_idx": np.round(chronic_unmitigated, 1),
    "health_risk_remediated_idx": np.round(chronic_remediated, 1),
    "cum_pediatric_cohort_core_zone": cum_pediatric_cohort,
    "core_zone_total_residents": int(core_pop_base)
})
proj_path = os.path.join(OUT_DIR, "iaaap_10yr_health_projection.csv")
proj_df.to_csv(proj_path, index=False)

# Enrich counties with 10-year chronic soil-health risk score for QGIS choropleth
counties["in_100mi_radial_pct"] = [round((g.intersection(buffer_100mi).area / g.area) * 100.0, 1) for g in counties.geometry]
counties["in_wind_plume_pct"] = [round((g.intersection(wind_plume_100mi).area / g.area) * 100.0, 1) for g in counties.geometry]
counties["core_fallout_pct"] = [round((g.intersection(core_fallout_148sqmi).area / g.area) * 100.0, 1) for g in counties.geometry]
counties["ten_yr_chronic_risk_idx"] = np.round(
    0.55 * counties["core_fallout_pct"] +
    0.30 * counties["in_wind_plume_pct"] +
    0.15 * counties["in_100mi_radial_pct"],
    1
)
counties.to_file(os.path.join(DATA_DIR, "iaaap_counties_enriched.gpkg"), driver="GPKG")

print("=== MULTI-STATE SCENARIO COMPARISON (RADIAL 100-MILE BUFFER VS. WIND PLUME) ===")
print(summary_df.to_string(index=False))
print("\n=== 10-YEAR HEALTH & TOPSOIL LEAD PERSISTENCE PROJECTION (2026-2036) ===")
print(proj_df[["year", "topsoil_pb_unmitigated_pct", "topsoil_pb_remediated_pct", "health_risk_unmitigated_idx", "health_risk_remediated_idx", "cum_pediatric_cohort_core_zone"]].to_string(index=False))

# 4. Generate 4-Panel Publication Validation Chart (300 DPI)
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(13.5, 9.2), dpi=300)
fig.patch.set_facecolor("white")

# Panel A: State-by-State Population Exposure (IA, IL & MO)
active_st = state_df[state_df["radial_100mi_pop"] > 0]
x = np.arange(len(active_st))
ax1.bar(x - 0.18, active_st["radial_100mi_pop"] / 1000.0, width=0.36, color="#E67E22", label="100-Mi Radial Buffer (All-Direction)")
ax1.bar(x + 0.18, active_st["wind_plume_pop"] / 1000.0, width=0.36, color="#C0392B", label="ENE->WSW Wind-Advected Plume")
ax1.set_xticks(x)
ax1.set_xticklabels(active_st["state"], fontsize=10, fontweight="bold")
ax1.set_ylabel("Exposed Citizens (Thousands)", fontsize=9.5, fontweight="bold")
ax1.set_title("A. Multi-State Population Exposure (IA, IL & MO)", fontsize=10.5, fontweight="bold")
ax1.grid(axis="y", linestyle="--", alpha=0.35)
ax1.legend(frameon=True, fontsize=8, loc="upper right")

# Panel B: Cropland Soil & Forest Vegetation Interception Across Scenarios
sc_labels = ["5-Mi\nBuffer", "Core Fallout\n(~148 mi2)", "100-Mi\nWind Plume", "100-Mi\nRadial Buffer"]
x2 = np.arange(len(sc_labels))
ax2.bar(x2 - 0.18, summary_df["cropland_soil_acres"] / 1e6, width=0.36, color="#D4AC0D", label="Row-Crop Topsoil (Millions Acres)")
