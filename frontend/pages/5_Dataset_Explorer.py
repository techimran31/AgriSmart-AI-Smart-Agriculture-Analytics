
import streamlit as st
import pandas as pd

from frontend.components.sidebar import render_sidebar
from frontend.components.data_utils import load_dataset, apply_filters

st.set_page_config(
    page_title="Dataset Explorer | AgriSmart AI",
    page_icon="📊",
    layout="wide"
)

selected_state, selected_crop = render_sidebar()

st.title("📊 Dataset Explorer")
st.caption("Explore agricultural datasets by year and quarter")

datasets = {
    "Crop Production": "crop_production.csv",
    "Crop Recommendation": "crop_recommendation.csv",
    "Soil Data": "soil_data.csv"
}

# Dataset, year and quarter in one row
c1, c2, c3 = st.columns([1.5, 1, 1])

with c1:
    selected_dataset = st.selectbox(
        "Select Dataset:",
        list(datasets.keys())
    )

df = load_dataset(datasets[selected_dataset])

if df.empty:
    st.error(f"{datasets[selected_dataset]} is missing or empty.")
    st.stop()

df = apply_filters(df, selected_state, selected_crop)

# Detect time columns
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
    df["_year"] = pd.NA
    df["_quarter"] = pd.NA

available_years = sorted(
    [int(y) for y in df["_year"].dropna().unique()],
    reverse=True
)

with c2:
    selected_year = st.selectbox(
        "Select Year:",
        ["All Years"] + available_years,
        key="explorer_year"
    )

with c3:
    selected_quarter = st.selectbox(
        "Select Quarter:",
        ["All Quarters", "Q1", "Q2", "Q3", "Q4"],
        key="explorer_quarter"
    )

filtered = df.copy()

if selected_year != "All Years":
    if filtered["_year"].isna().all():
        st.warning("This dataset does not contain year information.")
        st.stop()
    filtered = filtered[filtered["_year"] == selected_year]

if selected_quarter != "All Quarters":
    if filtered["_quarter"].isna().all():
        st.warning(
            "This dataset does not contain month or quarter information."
        )
        st.stop()
    filtered = filtered[filtered["_quarter"] == selected_quarter]

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

st.divider()

st.subheader("Dataset Overview")

m1, m2, m3 = st.columns(3)
m1.metric("Total Records", f"{len(df):,}")
m2.metric("Filtered Records", f"{len(filtered):,}")
m3.metric("Total Columns", len(df.columns) - 2)

st.subheader("Filtered Data")

display_df = filtered.drop(
    columns=["_year", "_quarter"],
    errors="ignore"
)

st.dataframe(
    display_df,
    use_container_width=True,
    height=420
)

csv_data = display_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "⬇️ Download Filtered Dataset",
    data=csv_data,
    file_name=f"{selected_dataset.lower().replace(' ', '_')}_filtered.csv",
    mime="text/csv"
)

st.divider()

st.subheader("Dataset Statistics")

missing = display_df.isnull().sum()

st.markdown("**Missing Values**")
st.dataframe(
    missing.rename("Missing Values"),
    use_container_width=True
)

numeric_data = display_df.select_dtypes(include="number")

if not numeric_data.empty:
    st.markdown("**Numerical Summary**")
    st.dataframe(
        numeric_data.describe().round(2),
        use_container_width=True
    )
