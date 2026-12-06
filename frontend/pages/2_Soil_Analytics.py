
import streamlit as st
import pandas as pd

from frontend.components.sidebar import render_sidebar
from frontend.components.data_utils import load_dataset, apply_filters

st.set_page_config(
    page_title="Soil Analytics | AgriSmart AI",
    page_icon="🧪",
    layout="wide"
)

selected_state, selected_crop = render_sidebar()

st.title("🧪 Soil Analytics")
st.caption("Soil health, nutrient levels and quarterly trends")

df = load_dataset("soil_data.csv")

if df.empty:
    st.error("Soil dataset is missing or empty.")
    st.stop()

df = apply_filters(df, selected_state, selected_crop)

if df.empty:
    st.warning("No soil records match the selected filters.")
    st.stop()

month_col = next(
    (c for c in df.columns if c.lower() in ["month", "month_number"]),
    None
)
quarter_col = next(
    (c for c in df.columns if c.lower() == "quarter"),
    None
)
year_col = next(
    (c for c in df.columns if c.lower() == "year"),
    None
)
date_col = next(
    (c for c in df.columns if c.lower() in ["date", "record_date"]),
    None
)

if date_col:
    dates = pd.to_datetime(df[date_col], errors="coerce")
    df["_year"] = dates.dt.year
    df["_quarter"] = "Q" + dates.dt.quarter.astype("Int64").astype(str)
elif month_col:
    months = pd.to_numeric(df[month_col], errors="coerce")
    df["_quarter"] = "Q" + (((months - 1) // 3 + 1).astype("Int64")).astype(str)
    df["_year"] = (
        pd.to_numeric(df[year_col], errors="coerce")
        if year_col else pd.NA
    )
elif quarter_col:
    df["_quarter"] = (
        df[quarter_col].astype(str).str.upper()
        .str.extract(r"(Q[1-4])", expand=False)
    )
    df["_year"] = (
        pd.to_numeric(df[year_col], errors="coerce")
        if year_col else pd.NA
    )
else:
    df["_quarter"] = pd.NA
    df["_year"] = (
        pd.to_numeric(df[year_col], errors="coerce")
        if year_col else pd.NA
    )

available_years = sorted(
    [int(y) for y in df["_year"].dropna().unique()],
    reverse=True
)

col1, col2 = st.columns(2)

with col1:
    selected_year = st.selectbox(
        "Select Year:",
        ["All Years"] + available_years,
        key="soil_year"
    )

with col2:
    selected_quarter = st.selectbox(
        "Select Quarter:",
        ["All Quarters", "Q1", "Q2", "Q3", "Q4"],
        key="soil_quarter"
    )

SEASONS = {
    "Q1": "Rabi / Late Rabi",
    "Q2": "Late Rabi / Zaid",
    "Q3": "Kharif",
    "Q4": "Kharif / Rabi Transition"
}

if selected_quarter != "All Quarters":
    st.info(f"🌱 Broad Season: {SEASONS[selected_quarter]}")

filtered = df.copy()

if selected_year != "All Years":
    if filtered["_year"].isna().all():
        st.warning("Year information is not available in soil_data.csv.")
        st.stop()
    filtered = filtered[filtered["_year"] == selected_year]

if selected_quarter != "All Quarters":
    if filtered["_quarter"].isna().all():
        st.warning(
            "Quarter information is unavailable. Add a month or quarter "
            "column to soil_data.csv."
        )
        st.stop()
    filtered = filtered[filtered["_quarter"] == selected_quarter]

if filtered.empty:
    st.warning("No soil records match the selected year and quarter.")
    st.stop()

st.subheader("Soil Health Overview")

nutrients = [
    c for c in [
        "ph", "nitrogen", "phosphorus",
        "potassium", "organic_carbon"
    ]
    if c in filtered.columns
]

metric_cols = st.columns(4)

metric_fields = [
    ("Average pH", "ph"),
    ("Nitrogen", "nitrogen"),
    ("Phosphorus", "phosphorus"),
    ("Potassium", "potassium")
]

for col, (label, field) in zip(metric_cols, metric_fields):
    if field in filtered.columns:
        value = pd.to_numeric(
            filtered[field], errors="coerce"
        ).mean()
        col.metric(
            label,
            f"{value:.2f}" if pd.notna(value) else "N/A"
        )
    else:
        col.metric(label, "N/A")

st.divider()

st.subheader("📊 Year-wise & Quarter-wise Soil Analytics")

if filtered["_quarter"].notna().any() and nutrients:
    soil_chart_df = filtered.dropna(subset=["_quarter"]).copy()

    if selected_year == "All Years" and soil_chart_df["_year"].notna().any():
        for nutrient in nutrients:
            summary = soil_chart_df.pivot_table(
                index="_year",
                columns="_quarter",
                values=nutrient,
                aggfunc="mean"
            ).reindex(columns=["Q1", "Q2", "Q3", "Q4"])

            st.markdown(f"**Annual and Quarterly {nutrient.title()} Trend**")
            st.line_chart(summary)
    else:
        quarterly_summary = (
            soil_chart_df.groupby("_quarter")[nutrients]
            .mean()
            .reindex(["Q1", "Q2", "Q3", "Q4"])
        )

        st.markdown("**Quarterly Average Soil Nutrients**")
        st.line_chart(quarterly_summary)

        st.markdown("**Quarterly Nutrient Summary**")
        st.dataframe(
            quarterly_summary.round(2),
            use_container_width=True
        )

else:
    st.warning(
        "Quarter-wise soil analytics requires a month or quarter column."
    )

if "soil_type" in filtered.columns:
    st.subheader("Soil Type Distribution")
    st.bar_chart(filtered["soil_type"].value_counts())

# No raw dataset table and no separate year-wise section.
