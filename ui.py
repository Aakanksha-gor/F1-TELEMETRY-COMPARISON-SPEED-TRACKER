"""Streamlit dashboard. Run with: streamlit run ui.py"""
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from telemetry import generate_telemetry

st.set_page_config(page_title="F1 Telemetry Tracker", page_icon="🏎️", layout="wide")

telemetry = st.cache_data(generate_telemetry)()

# -------------------- HEADER --------------------
st.title("🏎️ F1 Telemetry Comparison & Speed Tracker")
st.caption("Interactive simulator using sample telemetry data — not official race telemetry.")
st.markdown("---")

# -------------------- SIDEBAR --------------------
st.sidebar.header("⚙️ Comparison Settings")
driver_names = list(telemetry.keys())
driver_a = st.sidebar.selectbox("Select Driver A", driver_names, index=0)
driver_b = st.sidebar.selectbox("Select Driver B", driver_names, index=1)
max_distance = int(telemetry[driver_a]["Distance (m)"].max())
distance_range = st.sidebar.slider(
    "Track distance range (m)", 0, max_distance, (0, max_distance), step=100
)

a = telemetry[driver_a]
b = telemetry[driver_b]
mask_a = a["Distance (m)"].between(*distance_range)
mask_b = b["Distance (m)"].between(*distance_range)
a_view = a.loc[mask_a].copy()
b_view = b.loc[mask_b].copy()

# -------------------- METRICS --------------------
avg_a = a_view["Speed (km/h)"].mean()
avg_b = b_view["Speed (km/h)"].mean()
max_a = a_view["Speed (km/h)"].max()
max_b = b_view["Speed (km/h)"].max()
difference = avg_a - avg_b

c1, c2, c3, c4 = st.columns(4)
c1.metric(f"{driver_a} Average Speed", f"{avg_a:.1f} km/h")
c2.metric(f"{driver_b} Average Speed", f"{avg_b:.1f} km/h")
c3.metric("Average Speed Difference", f"{difference:+.1f} km/h")
c4.metric("Distance Selected", f"{distance_range[1]-distance_range[0]:,} m")

# -------------------- SPEED GRAPH --------------------
st.subheader("📈 Speed vs Track Distance")
fig, ax = plt.subplots(figsize=(12, 4.5))
ax.plot(a_view["Distance (m)"], a_view["Speed (km/h)"], label=driver_a, linewidth=2)
ax.plot(b_view["Distance (m)"], b_view["Speed (km/h)"], label=driver_b, linewidth=2)
ax.set_xlabel("Track Distance (m)")
ax.set_ylabel("Speed (km/h)")
ax.set_title("Telemetry Speed Comparison")
ax.grid(True, alpha=0.3)
ax.legend()
st.pyplot(fig, use_container_width=True)
plt.close(fig)

# -------------------- SPEED DIFFERENCE --------------------
st.subheader("⚡ Speed Difference")
comparison = pd.DataFrame({
    "Distance (m)": a_view["Distance (m)"].to_numpy(),
    f"{driver_a} Speed": a_view["Speed (km/h)"].to_numpy(),
    f"{driver_b} Speed": b_view["Speed (km/h)"].to_numpy()
})
comparison["Difference (km/h)"] = comparison[f"{driver_a} Speed"] - comparison[f"{driver_b} Speed"]
fig2, ax2 = plt.subplots(figsize=(12, 3.5))
ax2.plot(comparison["Distance (m)"], comparison["Difference (km/h)"], color="purple")
ax2.axhline(0, color="black", linewidth=1)
ax2.fill_between(comparison["Distance (m)"], comparison["Difference (km/h)"], 0,
                 where=comparison["Difference (km/h)"] >= 0, alpha=0.2)
ax2.fill_between(comparison["Distance (m)"], comparison["Difference (km/h)"], 0,
                 where=comparison["Difference (km/h)"] < 0, alpha=0.2)
ax2.set_xlabel("Track Distance (m)")
ax2.set_ylabel("Speed Difference (km/h)")
ax2.set_title(f"Positive = {driver_a} faster | Negative = {driver_b} faster")
ax2.grid(True, alpha=0.3)
st.pyplot(fig2, use_container_width=True)
plt.close(fig2)

# -------------------- TRACK MAP --------------------
st.subheader("🗺️ Circuit Visualization")
fig3, ax3 = plt.subplots(figsize=(8, 5))
track = telemetry[driver_a]
ax3.plot(track["X"], track["Y"], color="gray", linewidth=3, label="Circuit")
selected_a = a_view
ax3.scatter(selected_a["X"], selected_a["Y"], c=selected_a["Speed (km/h)"],
            cmap="viridis", s=12, label=f"{driver_a} speed")
ax3.scatter(selected_a["X"].iloc[0], selected_a["Y"].iloc[0],
            marker="o", s=100, color="red", label="Start/Finish")
ax3.set_aspect("equal", adjustable="datalim")
ax3.set_title("Track colored by selected driver's speed")
ax3.axis("off")
ax3.legend(loc="upper right")
st.pyplot(fig3, use_container_width=True)
plt.close(fig3)

# -------------------- SECTOR ANALYSIS --------------------
st.subheader("🏁 Sector Performance")
sector_edges = np.linspace(0, max_distance, 4)
sector_rows = []
for i in range(3):
    lo, hi = sector_edges[i], sector_edges[i+1]
    sector_rows.append({
        "Sector": f"Sector {i+1}",
        f"{driver_a} Avg Speed": a[a["Distance (m)"].between(lo, hi)]["Speed (km/h)"].mean(),
        f"{driver_b} Avg Speed": b[b["Distance (m)"].between(lo, hi)]["Speed (km/h)"].mean()
    })
sector_df = pd.DataFrame(sector_rows)
sector_df[f"Difference ({driver_a} - {driver_b})"] = (
    sector_df[f"{driver_a} Avg Speed"] - sector_df[f"{driver_b} Avg Speed"]
)
st.dataframe(sector_df.round(2), use_container_width=True, hide_index=True)

winner = driver_a if avg_a > avg_b else driver_b if avg_b > avg_a else "Tie"
st.success(f"🏆 Faster average speed in selected range: **{winner}**")

# -------------------- DATA TABLE / DOWNLOAD --------------------
with st.expander("View telemetry data"):
    st.dataframe(comparison.round(2), use_container_width=True)
    st.download_button(
        "Download comparison CSV",
        comparison.to_csv(index=False).encode("utf-8"),
        file_name="f1_telemetry_comparison.csv",
        mime="text/csv"
    )

st.markdown("---")
st.caption("PBL Demo | F1 Telemetry Comparison | Sample data generated for educational use")
