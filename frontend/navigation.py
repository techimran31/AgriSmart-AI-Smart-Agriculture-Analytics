
import streamlit as st

PAGES = {
    "home": st.Page(
        "frontend/pages/0_Home.py",
        title="AgriSmart AI",
        icon="🌱",
        default=True
    ),
    "crop": st.Page(
        "frontend/pages/1_Crop_Analytics.py",
        title="Crop Analytics",
        icon="🌾"
    ),
    "soil": st.Page(
        "frontend/pages/2_Soil_Analytics.py",
        title="Soil Analytics",
        icon="🧪"
    ),
    "weather": st.Page(
        "frontend/pages/3_Weather_Analytics.py",
        title="Weather Analytics",
        icon="🌦️"
    ),
    "recommendation": st.Page(
        "frontend/pages/4_Crop_Recommendation.py",
        title="Crop Recommendation",
        icon="🌱"
    ),
    "dataset": st.Page(
        "frontend/pages/5_Dataset_Explorer.py",
        title="Dataset Explorer",
        icon="📊"
    ),
}
