import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT_DIR = r"C:\QGIS_Work\Iowa_IAAAP_Plume_Impact\outputs"

summary_df = pd.read_csv(os.path.join(OUT_DIR, "iaaap_five_domain_impact_summary.csv"))
state_df = pd.read_csv(os.path.join(OUT_DIR, "iaaap_multistate_comparison.csv"))
proj_df = pd.read_csv(os.path.join(OUT_DIR, "iaaap_10yr_health_projection.csv"))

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

# Panel B: Cropland Soil, Forest Vegetation & Surface Water Interception
sc_labels = ["5-Mi\nBuffer", "Core Fallout\n(~148 mi2)", "100-Mi\nWind Plume", "100-Mi\nRadial Buffer"]
x2 = np.arange(len(sc_labels))
ax2.bar(x2 - 0.18, summary_df["cropland_soil_acres"] / 1e6, width=0.36, color="#D4AC0D", label="Row-Crop Topsoil (Millions Acres)")
ax2.bar(x2 + 0.18, summary_df["forest_veg_acres"] / 1e6, width=0.36, color="#229954", label="Forest/Riparian Veg (Millions Acres)")
ax2_t = ax2.twinx()
ax2_t.plot(x2, summary_df["nhd_waterbodies"], color="#1F618D", marker="o", linewidth=2.2, markersize=7, label="NHD Waterbodies")
ax2.set_xticks(x2)
ax2.set_xticklabels(sc_labels, fontsize=8.5, fontweight="bold")
ax2.set_ylabel("Land & Vegetation Area (Millions Acres)", fontsize=9.5, fontweight="bold")
ax2_t.set_ylabel("USGS NHD Waterbodies", fontsize=9, fontweight="bold", color="#1F618D")
ax2.set_title("B. Soil, Vegetation & Surface Water Interception", fontsize=10.5, fontweight="bold")
ax2.grid(axis="y", linestyle="--", alpha=0.35)
ax2.legend(frameon=True, fontsize=8, loc="upper left")

# Panel C: 10-Year (2026-2036) Topsoil Lead Persistence & Health Risk Trajectory
years = proj_df["year"].values
ax3.plot(years, proj_df["topsoil_pb_unmitigated_pct"], "o-", color="#7E5109", linewidth=2.2, label="Unmitigated Topsoil Lead Retention (%)")
ax3.plot(years, proj_df["health_risk_unmitigated_idx"], "s-", color="#C0392B", linewidth=2.4, label="Cumulative Health Risk Index (No Remediation)")
ax3.plot(years, proj_df["health_risk_remediated_idx"], "^--", color="#1E8449", linewidth=2.2, label="Health Risk w/ EPA Soil Excavation & Stabilization")
ax3.fill_between(years, proj_df["health_risk_remediated_idx"], proj_df["health_risk_unmitigated_idx"], color="#FADBD8", alpha=0.45, label="Preventable 10-Yr Health Burden")
ax3.set_xlabel("Projection Year (2026–2036)", fontsize=9.5, fontweight="bold")
ax3.set_ylabel("Relative Retention / Risk Index (0–100)", fontsize=9.5, fontweight="bold")
ax3.set_title("C. 10-Year Topsoil Lead Persistence & Health Risk Trajectory", fontsize=10.5, fontweight="bold")
ax3.set_ylim(0, 110)
ax3.grid(True, linestyle="--", alpha=0.35)
ax3.legend(frameon=True, fontsize=7.8, loc="lower left")

# Panel D: 10-Year Cumulative Total Population & Pediatric Cohort (Ages 0-5) in Core Zone
t = proj_df["years_post_detonation"].values
base_pop = float(proj_df["core_zone_total_residents"].iloc[0]) if "core_zone_total_residents" in proj_df.columns else 14800.0
cum_pop = np.round(base_pop * (1.0 + 0.048 * t)) / 1000.0
ped_col = "cum_pediatric_0to5_core_zone" if "cum_pediatric_0to5_core_zone" in proj_df.columns else "cum_pediatric_cohort_core_zone"

ax4.bar(years - 0.18, cum_pop, width=0.36, color="#2874A6", edgecolor="black", label="Cumulative Total Residents (Thousands)")
ax4_t = ax4.twinx()
ax4_t.bar(years + 0.18, proj_df[ped_col], width=0.36, color="#C0392B", edgecolor="black", label="Cumulative Pediatric Cohort Ages 0–5")
ax4.set_xlabel("Projection Year (2026–2036)", fontsize=9.5, fontweight="bold")
ax4.set_ylabel("Cumulative Residents (Thousands)", fontsize=9.5, fontweight="bold", color="#2874A6")
ax4_t.set_ylabel("Cumulative Children Ages 0–5", fontsize=9.5, fontweight="bold", color="#C0392B")
ax4.set_title("D. 10-Year Population & Pediatric Cohort Exposure (Core Zone)", fontsize=10.5, fontweight="bold")
ax4.grid(axis="y", linestyle="--", alpha=0.35)
lines1, labels1 = ax4.get_legend_handles_labels()
lines2, labels2 = ax4_t.get_legend_handles_labels()
ax4.legend(lines1 + lines2, labels1 + labels2, frameon=True, fontsize=7.8, loc="upper left")

plt.tight_layout()
chart_path = os.path.join(OUT_DIR, "iaaap_plume_impact_chart.png")
plt.savefig(chart_path, dpi=300)
print("Saved 300-DPI chart to:", chart_path)
