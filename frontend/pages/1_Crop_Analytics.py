
import streamlit as st
import pandas as pd

from frontend.components.sidebar import render_sidebar
from frontend.components.data_utils import load_dataset, apply_filters

st.set_page_config(
    page_title="Crop Analytics | AgriSmart AI",
    page_icon="🌾",
    layout="wide"
)

selected_state, selected_crop = render_sidebar()

st.title("🌾 Crop Analytics")
st.caption("Crop production, yield and annual-quarterly performance")

df = load_dataset("crop_production.csv")

if df.empty:
    st.error("Crop production dataset is missing or empty.")
    st.stop()

df = apply_filters(df, selected_state, selected_crop)

if df.empty:
    st.warning("No crop records match the selected filters.")
    st.stop()

# Find available time columns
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

# Derive year and quarter
if date_col:
    dates = pd.to_datetime(df[date_col], errors="coerce")
    df["_year"] = dates.dt.year
    df["_quarter"] = "Q" + dates.dt.quarter.astype("Int64").astype(str)
elif month_col:
    months = pd.to_numeric(df[month_col], errors="coerce")
    df["_quarter"] = "Q" + (((months - 1) // 3 + 1).astype("Int64")).astype(str)
    if year_col:
        df["_year"] = pd.to_numeric(df[year_col], errors="coerce")
    else:
        df["_year"] = pd.NA
elif quarter_col:
    df["_quarter"] = (
        df[quarter_col].astype(str).str.upper()
        .str.extract(r"(Q[1-4])", expand=False)
    )
    if year_col:
        df["_year"] = pd.to_numeric(df[year_col], errors="coerce")
    else:
        df["_year"] = pd.NA
else:
    df["_quarter"] = pd.NA
    df["_year"] = (
        pd.to_numeric(df[year_col], errors="coerce")
        if year_col else pd.NA
    )

# Select year and quarter side by side
available_years = sorted(
    [int(y) for y in df["_year"].dropna().unique()],
    reverse=True
)

filter_col1, filter_col2 = st.columns(2)

with filter_col1:
    selected_year = st.selectbox(
        "Select Year:",
        ["All Years"] + available_years,
        key="crop_year"
    )

with filter_col2:
    selected_quarter = st.selectbox(
        "Select Quarter:",
        ["All Quarters", "Q1", "Q2", "Q3", "Q4"],
        key="crop_quarter"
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
        st.warning("Year information is not available in this dataset.")
        st.stop()
    filtered = filtered[filtered["_year"] == selected_year]

if selected_quarter != "All Quarters":
    if filtered["_quarter"].isna().all():
        st.warning(
            "Quarter information is unavailable. Add a month or quarter "
            "column to crop_production.csv."
        )
        st.stop()
    filtered = filtered[filtered["_quarter"] == selected_quarter]

if filtered.empty:
    st.warning("No crop records match the selected year and quarter.")
    st.stop()

# Summary cards
st.subheader("Crop Performance Overview")

c1, c2, c3 = st.columns(3)

if "production" in filtered.columns:
    c1.metric("Total Production", f"{filtered['production'].sum():,.2f}")
else:
    c1.metric("Total Production", "N/A")

if "area" in filtered.columns:
    c2.metric("Cultivated Area", f"{filtered['area'].sum():,.2f}")
else:
    c2.metric("Cultivated Area", "N/A")

if "yield" in filtered.columns:
    c3.metric("Average Yield", f"{filtered['yield'].mean():,.2f}")
else:
    c3.metric("Average Yield", "N/A")

st.divider()

# Combined annual and quarterly analysis
st.subheader("📊 Year-wise & Quarter-wise Crop Analytics")

if filtered["_quarter"].notna().any():
    chart_df = filtered.dropna(subset=["_quarter"]).copy()

    if "production" in chart_df.columns:
        if selected_year == "All Years" and chart_df["_year"].notna().any():
            chart_df["_period"] = (
                chart_df["_year"].astype("Int64").astype(str)
                + " - " + chart_df["_quarter"]
            )
            production = chart_df.groupby("_period")["production"].sum()
            st.markdown("**Annual and Quarterly Production**")
            st.bar_chart(production)
        else:
            production = (
                chart_df.groupby("_quarter")["production"]
                .sum()
                .reindex(["Q1", "Q2", "Q3", "Q4"])
                .dropna()
            )
            st.markdown("**Quarterly Production**")
            st.bar_chart(production)

    if "yield" in chart_df.columns:
        if selected_year == "All Years" and chart_df["_year"].notna().any():
            yield_chart = chart_df.groupby(
                ["_year", "_quarter"]
            )["yield"].mean().unstack()
            st.markdown("**Annual and Quarterly Average Yield**")
            st.line_chart(yield_chart)
        else:
            yield_chart = (
                chart_df.groupby("_quarter")["yield"]
                .mean()
                .reindex(["Q1", "Q2", "Q3", "Q4"])
                .dropna()
            )
            st.markdown("**Quarterly Average Yield**")
            st.line_chart(yield_chart)

else:
    st.warning(
        "Quarter-wise analysis needs month or quarter information "
        "in crop_production.csv."
    )

if "crop" in filtered.columns and "production" in filtered.columns:
    st.subheader("Crop Production Comparison")
    crop_data = filtered.groupby("crop")["production"].sum()
    st.bar_chart(crop_data)

# No raw dataset table and no separate year-wise section.
