"""Historical Analytics dashboard covering Soil, Crop, and Weather datasets."""

import sys
from datetime import datetime
from io import BytesIO
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from frontend.components.data_utils import (
    apply_filters,
    extract_year_quarter,
    is_uploaded_dataset,
    load_dataset,
    reset_uploaded_dataset,
    save_uploaded_dataset,
)
from frontend.components.sidebar import render_sidebar

render_sidebar()

DATASETS = {
    "Soil": "soil_data.csv",
    "Crop": "crop_production.csv",
    "Weather": "weather_data.csv",
}

SEASONS = {
    "Q1": "Rabi / Late Rabi",
    "Q2": "Late Rabi / Zaid",
    "Q3": "Kharif",
    "Q4": "Kharif / Rabi Transition",
}


def _style_axis(ax, title: str, ylabel: str = "") -> None:
    """Apply consistent AgriSmart dark-emerald styling to a Matplotlib axis."""
    ax.set_facecolor("#0b2119")
    ax.set_title(title, color="#ecfdf5", fontsize=11, fontweight="bold", pad=10)
    if ylabel:
        ax.set_ylabel(ylabel, color="#bbf7d0", fontsize=9.5, fontweight="bold")
    ax.tick_params(axis="x", colors="#d1fae5", labelsize=8.5)
    ax.tick_params(axis="y", colors="#d1fae5", labelsize=8.5)
    ax.grid(axis="y", color="#36a66c", alpha=0.22, linestyle="--")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("bottom", "left"):
        ax.spines[spine].set_color("#36a66c")


def _period_key_series(df: pd.DataFrame, selected_year) -> pd.Series:
    """Build ordered period labels ('YYYY - Qx' or 'Qx') for time-series charts."""
    if selected_year == "All Years" and "_year" in df.columns and df["_year"].notna().any():
        return df["_year"].astype("Int64").astype(str) + " - " + df["_quarter"].astype(str)
    return df["_quarter"].astype(str)


def _build_analytical_graph_png(
    dataset_label: str,
    selected_state: str,
    selected_year,
    selected_quarter: str,
    filtered_df: pd.DataFrame,
    clean_df: pd.DataFrame,
) -> bytes:
    """Render a downloadable PNG graph report for Soil, Crop, or Weather analytics."""
    panels = []

    if dataset_label == "Soil":
        nutrients = [
            c for c in ["ph", "nitrogen", "phosphorus", "potassium", "organic_carbon"]
            if c in filtered_df.columns
        ]
        q_df = filtered_df.dropna(subset=["_quarter"]).copy()
        if not q_df.empty and nutrients:
            q_means = (
                q_df.groupby("_quarter")[nutrients]
                .mean()
                .reindex(["Q1", "Q2", "Q3", "Q4"])
                .dropna(how="all")
            )
            if not q_means.empty:
                panels.append(("line", "Quarterly Average Soil Nutrients", "Mean Value", q_means))
        if "soil_type" in filtered_df.columns and filtered_df["soil_type"].notna().any():
            soil_counts = filtered_df["soil_type"].value_counts()
            panels.append(("bar", "Soil Type Distribution", "Records", soil_counts))

    elif dataset_label == "Crop":
        q_df = filtered_df.dropna(subset=["_quarter"]).copy()
        if not q_df.empty and "production" in q_df.columns:
            q_df["_period"] = _period_key_series(q_df, selected_year)
            prod_series = q_df.groupby("_period")["production"].sum()
            if selected_year != "All Years":
                prod_series = prod_series.reindex(["Q1", "Q2", "Q3", "Q4"]).dropna()
            if not prod_series.empty:
                panels.append(("bar", "Crop Production by Period", "Production", prod_series))
        if "crop" in filtered_df.columns and "production" in filtered_df.columns:
            crop_prod = filtered_df.groupby("crop")["production"].sum().sort_values(ascending=False)
            if not crop_prod.empty:
                panels.append(("bar", "Crop Production Comparison", "Total Production", crop_prod))

    else:
        q_df = filtered_df.dropna(subset=["_quarter"]).copy()
        if not q_df.empty:
            q_df["_period"] = _period_key_series(q_df, selected_year)
            if "temperature" in q_df.columns and "humidity" in q_df.columns:
                th_df = q_df.groupby("_period")[["temperature", "humidity"]].mean()
                if selected_year != "All Years":
                    th_df = th_df.reindex(["Q1", "Q2", "Q3", "Q4"]).dropna(how="all")
                if not th_df.empty:
                    panels.append(("line", "Temperature & Humidity Trends", "Mean Value", th_df))
            if "rainfall" in q_df.columns:
                rain_series = q_df.groupby("_period")["rainfall"].sum()
                if selected_year != "All Years":
                    rain_series = rain_series.reindex(["Q1", "Q2", "Q3", "Q4"]).dropna()
                if not rain_series.empty:
                    panels.append(("bar", "Total Rainfall (mm)", "Rainfall (mm)", rain_series))

    if not panels:
        numeric_cols = clean_df.select_dtypes(include="number").columns.tolist()
        if numeric_cols:
            means = clean_df[numeric_cols].mean().dropna()
            if not means.empty:
                panels.append(("bar", f"{dataset_label} Mean Metrics", "Mean Value", means))

    n_panels = max(len(panels), 1)
    fig, axes = plt.subplots(n_panels, 1, figsize=(10.5, 4.0 * n_panels + 1.4), dpi=200)
    if n_panels == 1:
        axes = [axes]
    fig.patch.set_facecolor("#071812")

    palette = ["#4ade80", "#38bdf8", "#fbbf24", "#f472b6", "#a78bfa"]

    if not panels:
        _style_axis(axes[0], f"{dataset_label} Summary")
        axes[0].text(0.5, 0.5, "No plottable numeric data available.", color="#bbf7d0", ha="center", va="center")
    else:
        for ax, (kind, chart_title, ylabel, data) in zip(axes, panels):
            _style_axis(ax, chart_title, ylabel)
            if kind == "line":
                x_labels = [str(idx) for idx in data.index]
                for idx, col in enumerate(data.columns):
                    ax.plot(
                        x_labels,
                        data[col].values,
                        marker="o",
                        linewidth=2.2,
                        color=palette[idx % len(palette)],
                        label=str(col).replace("_", " ").title(),
                    )
                leg = ax.legend(facecolor="#071812", edgecolor="#36a66c", fontsize=8.5)
                for text in leg.get_texts():
                    text.set_color("#ecfdf5")
            else:
                x_labels = [str(idx) for idx in data.index]
                ax.bar(x_labels, data.values, color="#20a45f", edgecolor="#86efac", width=0.58)
            if len(data.index) > 6:
                ax.tick_params(axis="x", rotation=30)

    fig.suptitle(
        f"AgriSmart AI — {dataset_label} Analytics Graph Result",
        color="#ecfdf5",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.935 if n_panels == 1 else 0.95,
        f"State: {selected_state}  |  Year: {selected_year}  |  Quarter: {selected_quarter}  |  Records: {len(clean_df):,}",
        ha="center",
        color="#86efac",
        fontsize=9.8,
    )
    fig.text(
        0.5,
        0.01,
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        ha="center",
        color="#bbf7d0",
        fontsize=8.2,
    )
    fig.tight_layout(rect=[0.02, 0.03, 0.98, 0.91])

    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    return buf.getvalue()


def _build_analytical_report_csv(clean_df: pd.DataFrame, filtered_df: pd.DataFrame) -> bytes:
    """Create a summary statistics CSV for the filtered dataset."""
    numeric_cols = clean_df.select_dtypes(include="number").columns.tolist()
    if numeric_cols:
        summary = clean_df[numeric_cols].describe().round(2).T.reset_index()
        summary = summary.rename(columns={"index": "metric"})
        return summary.to_csv(index=False).encode("utf-8")
    return filtered_df.drop(columns=["_year", "_quarter"], errors="ignore").to_csv(index=False).encode("utf-8")


st.title("📊 Historical Analytics")
st.caption("Explore Soil, Crop, and Weather historical trends, upload datasets, and download analytical reports.")

# --------------------------------------------------
# 1. UPLOAD DATA
# --------------------------------------------------
with st.expander("📤 Upload Data", expanded=True):
    u_col1, u_col2 = st.columns([1.2, 2.0])
    with u_col1:
        upload_target = st.selectbox(
            "Target Dataset for Upload:",
            list(DATASETS.keys()),
            key="upload_target_dataset",
        )
    with u_col2:
        uploaded_file = st.file_uploader(
            f"Upload CSV file for {upload_target}",
            type=["csv"],
            key="historical_csv_uploader",
        )

    target_filename = DATASETS[upload_target]
    if uploaded_file is not None:
        try:
            uploaded_df = pd.read_csv(uploaded_file)
            if uploaded_df.empty:
                st.error("The uploaded CSV file is empty.")
            else:
                save_uploaded_dataset(target_filename, uploaded_df)
                st.success(
                    f"Loaded {len(uploaded_df):,} records into {upload_target} ({target_filename})."
                )
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, OSError) as exc:
            st.error(f"Could not read uploaded CSV: {exc}")

    if is_uploaded_dataset(target_filename):
        if st.button(f"Clear Uploaded {upload_target} Dataset", key="reset_uploaded_btn"):
            reset_uploaded_dataset(target_filename)
            st.rerun()

# --------------------------------------------------
# 2. CHOOSE DATASET, YEAR, QUARTER (AND OPTIONAL STATE)
# --------------------------------------------------
c1, c2, c3, c4 = st.columns([1.2, 1.0, 1.0, 1.2])

with c1:
    selected_dataset = st.selectbox(
        "Choose Dataset:",
        list(DATASETS.keys()),
        key="historical_dataset",
    )

dataset_filename = DATASETS[selected_dataset]
raw_df = load_dataset(dataset_filename)

if raw_df.empty:
    st.info(
        f"No {selected_dataset} dataset uploaded yet. Please upload a CSV file in the "
        f"**Upload Data** section above to view {selected_dataset} analytics."
    )
    st.stop()

df = extract_year_quarter(raw_df)

available_states = ["All States"]
state_col = next((col for col in df.columns if col.lower() == "state"), None)
if state_col:
    available_states += sorted(df[state_col].dropna().astype(str).str.strip().unique().tolist())

with c4:
    selected_state = st.selectbox(
        "Filter by State:",
        available_states,
        key="historical_state",
    )

df = apply_filters(df, selected_state=selected_state)

available_years = sorted(
    [int(y) for y in df["_year"].dropna().unique()],
    reverse=True,
)

with c2:
    selected_year = st.selectbox(
        "Choose Year:",
        ["All Years"] + available_years,
        key="historical_year",
    )

with c3:
    selected_quarter = st.selectbox(
        "Choose Quarter:",
        ["All Quarters", "Q1", "Q2", "Q3", "Q4"],
        key="historical_quarter",
    )

if selected_quarter != "All Quarters":
    st.info(f"🌱 Agricultural Season ({selected_quarter}): {SEASONS[selected_quarter]}")

filtered = df.copy()

if selected_year != "All Years":
    if filtered["_year"].isna().all():
        st.warning("Year information is not available in this dataset.")
        st.stop()
    filtered = filtered[filtered["_year"] == selected_year]

if selected_quarter != "All Quarters":
    if filtered["_quarter"].isna().all():
        st.warning("Quarter information is not available in this dataset.")
        st.stop()
    filtered = filtered[filtered["_quarter"] == selected_quarter]

if filtered.empty:
    st.warning("No records match the selected dataset, state, year, and quarter filters.")
    st.stop()

st.divider()

# --------------------------------------------------
# 3. DOMAIN-SPECIFIC ANALYTICS (SOIL / CROP / WEATHER)
# --------------------------------------------------
if selected_dataset == "Soil":
    st.subheader("🧪 Soil Health & Nutrient Overview")
    nutrients = [
        c for c in ["ph", "nitrogen", "phosphorus", "potassium", "organic_carbon"]
        if c in filtered.columns
    ]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Soil Records", f"{len(filtered):,}")
    for col, (label, field) in zip(
        [m2, m3, m4],
        [("Average pH", "ph"), ("Nitrogen", "nitrogen"), ("Potassium", "potassium")],
    ):
        if field in filtered.columns:
            val = pd.to_numeric(filtered[field], errors="coerce").mean()
            col.metric(label, f"{val:.2f}" if pd.notna(val) else "N/A")
        else:
            col.metric(label, "N/A")

    st.divider()
    st.subheader("📈 Soil Nutrient Trends")

    if filtered["_quarter"].notna().any() and nutrients:
        soil_chart_df = filtered.dropna(subset=["_quarter"]).copy()
        if selected_year == "All Years" and soil_chart_df["_year"].notna().any():
            for nutrient in nutrients:
                pivot_df = soil_chart_df.pivot_table(
                    index="_year",
                    columns="_quarter",
                    values=nutrient,
                    aggfunc="mean",
                ).reindex(columns=["Q1", "Q2", "Q3", "Q4"])
                st.markdown(f"**Annual & Quarterly {nutrient.replace('_', ' ').title()} Trend**")
                st.line_chart(pivot_df)
        else:
            q_summary = (
                soil_chart_df.groupby("_quarter")[nutrients]
                .mean()
                .reindex(["Q1", "Q2", "Q3", "Q4"])
                .dropna(how="all")
            )
            st.markdown("**Quarterly Average Soil Nutrients**")
            st.line_chart(q_summary)

    if "soil_type" in filtered.columns:
        st.markdown("**Soil Type Distribution**")
        st.bar_chart(filtered["soil_type"].value_counts())

elif selected_dataset == "Crop":
    st.subheader("🌾 Crop Production & Yield Overview")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Crop Records", f"{len(filtered):,}")
    m2.metric(
        "Total Production",
        f"{pd.to_numeric(filtered['production'], errors='coerce').sum():,.2f}"
        if "production" in filtered.columns
        else "N/A",
    )
    m3.metric(
        "Cultivated Area",
        f"{pd.to_numeric(filtered['area'], errors='coerce').sum():,.2f}"
        if "area" in filtered.columns
        else "N/A",
    )
    m4.metric(
        "Average Yield",
        f"{pd.to_numeric(filtered['yield'], errors='coerce').mean():,.2f}"
        if "yield" in filtered.columns
        else "N/A",
    )

    st.divider()
    st.subheader("📈 Crop Production & Yield Trends")

    if filtered["_quarter"].notna().any():
        crop_chart_df = filtered.dropna(subset=["_quarter"]).copy()
        if "production" in crop_chart_df.columns:
            if selected_year == "All Years" and crop_chart_df["_year"].notna().any():
                crop_chart_df["_period"] = (
                    crop_chart_df["_year"].astype("Int64").astype(str)
                    + " - "
                    + crop_chart_df["_quarter"]
                )
                st.markdown("**Annual & Quarterly Production**")
                st.bar_chart(crop_chart_df.groupby("_period")["production"].sum())
            else:
                prod_q = (
                    crop_chart_df.groupby("_quarter")["production"]
                    .sum()
                    .reindex(["Q1", "Q2", "Q3", "Q4"])
                    .dropna()
                )
                st.markdown("**Quarterly Production**")
                st.bar_chart(prod_q)

        if "yield" in crop_chart_df.columns:
            if selected_year == "All Years" and crop_chart_df["_year"].notna().any():
                yield_tbl = crop_chart_df.groupby(["_year", "_quarter"])["yield"].mean().unstack()
                st.markdown("**Annual & Quarterly Average Yield**")
                st.line_chart(yield_tbl)
            else:
                yield_q = (
                    crop_chart_df.groupby("_quarter")["yield"]
                    .mean()
                    .reindex(["Q1", "Q2", "Q3", "Q4"])
                    .dropna()
                )
                st.markdown("**Quarterly Average Yield**")
                st.line_chart(yield_q)

    if "crop" in filtered.columns and "production" in filtered.columns:
        st.markdown("**Crop Production Comparison**")
        st.bar_chart(filtered.groupby("crop")["production"].sum())

else:
    st.subheader("🌦️ Weather & Climate Overview")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Weather Records", f"{len(filtered):,}")
    m2.metric(
        "Average Temperature",
        f"{pd.to_numeric(filtered['temperature'], errors='coerce').mean():.1f} °C"
        if "temperature" in filtered.columns
        else "N/A",
    )
    m3.metric(
        "Total Rainfall",
        f"{pd.to_numeric(filtered['rainfall'], errors='coerce').sum():,.1f} mm"
        if "rainfall" in filtered.columns
        else "N/A",
    )
    m4.metric(
        "Average Humidity",
        f"{pd.to_numeric(filtered['humidity'], errors='coerce').mean():.1f}%"
        if "humidity" in filtered.columns
        else "N/A",
    )

    st.divider()
    st.subheader("📈 Weather Trends")

    if filtered["_quarter"].notna().any():
        weather_chart_df = filtered.dropna(subset=["_quarter"]).copy()
        if selected_year == "All Years" and weather_chart_df["_year"].notna().any():
            weather_chart_df["_period"] = (
                weather_chart_df["_year"].astype("Int64").astype(str)
                + " - "
                + weather_chart_df["_quarter"]
            )
            if "temperature" in weather_chart_df.columns and "humidity" in weather_chart_df.columns:
                st.markdown("**Temperature & Humidity by Period**")
                st.line_chart(
                    weather_chart_df.groupby("_period")[["temperature", "humidity"]].mean()
                )
            if "rainfall" in weather_chart_df.columns:
                st.markdown("**Total Rainfall by Period (mm)**")
                st.bar_chart(weather_chart_df.groupby("_period")["rainfall"].sum())
        else:
            if "temperature" in weather_chart_df.columns and "humidity" in weather_chart_df.columns:
                st.markdown("**Quarterly Temperature & Humidity**")
                st.line_chart(
                    weather_chart_df.groupby("_quarter")[["temperature", "humidity"]]
                    .mean()
                    .reindex(["Q1", "Q2", "Q3", "Q4"])
                    .dropna(how="all")
                )
            if "rainfall" in weather_chart_df.columns:
                st.markdown("**Quarterly Rainfall (mm)**")
                st.bar_chart(
                    weather_chart_df.groupby("_quarter")["rainfall"]
                    .sum()
                    .reindex(["Q1", "Q2", "Q3", "Q4"])
                    .dropna()
                )

# --------------------------------------------------
# 4. DATA PREVIEW & DOWNLOAD ANALYTICAL REPORTS
# --------------------------------------------------
st.divider()
st.subheader("📥 Download Analytical Reports")

clean_df = filtered.drop(columns=["_year", "_quarter"], errors="ignore")

with st.expander("Preview Filtered Records", expanded=False):
    st.dataframe(clean_df, width="stretch", height=340)

report_csv = _build_analytical_report_csv(clean_df, filtered)
graph_png = _build_analytical_graph_png(
    selected_dataset,
    selected_state,
    selected_year,
    selected_quarter,
    filtered,
    clean_df,
)

slug = f"{selected_dataset.lower()}_{selected_year}_{selected_quarter}".replace(" ", "_")

dl_col1, dl_col2 = st.columns(2)
with dl_col1:
    st.download_button(
        "⬇️ Download Analytical Report (CSV)",
        data=report_csv,
        file_name=f"analytical_report_{slug}.csv",
        mime="text/csv",
        width="stretch",
    )
with dl_col2:
    st.download_button(
        "⬇️ Download Graph Result (PNG)",
        data=graph_png,
        file_name=f"analytical_graph_{slug}.png",
        mime="image/png",
        width="stretch",
    )
