
import streamlit as st

from frontend.components.sidebar import render_sidebar
from frontend.components.data_utils import load_dataset, apply_filters

st.set_page_config(
    page_title="AgriSmart AI",
    page_icon="🌱",
    layout="wide"
)

selected_state, selected_crop = render_sidebar()

st.title("🌱 AgriSmart AI")
st.subheader("Agricultural Intelligence Platform")

st.markdown(
    """
    An integrated agricultural analytics platform for
    crop production, soil health, weather trends and
    intelligent crop recommendations.
    """
)

crop_df = load_dataset("crop_production.csv")
soil_df = load_dataset("soil_data.csv")

crop_df = apply_filters(crop_df, selected_state, selected_crop)
soil_df = apply_filters(soil_df, selected_state, selected_crop)

st.divider()

c1, c2, c3 = st.columns(3)

c1.metric("Crop Records", f"{len(crop_df):,}")
c2.metric("Soil Records", f"{len(soil_df):,}")

if not crop_df.empty and "crop" in crop_df.columns:
    crop_count = crop_df["crop"].nunique()
else:
    crop_count = 0

c3.metric("Crop Types", crop_count)

st.divider()

st.subheader("Agricultural Analytics")

a, b, c = st.columns(3)

with a:
    st.markdown("### 🌾 Crop Analytics")
    st.write("Explore crop production, yield and quarter-wise trends.")

with b:
    st.markdown("### 🧪 Soil Analytics")
    st.write("Analyze soil pH and nutrient levels across quarters.")

with c:
    st.markdown("### 🌦️ Weather Analytics")
    st.write("Explore historical rainfall, temperature and humidity.")
