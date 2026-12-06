
import streamlit as st
from frontend.navigation import PAGES

STATES = [
    "All States", "Andhra Pradesh", "Arunachal Pradesh", "Assam",
    "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
    "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala",
    "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan",
    "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal"
]

CROPS = [
    "All Crops", "Rice", "Wheat", "Maize", "Cotton",
    "Sugarcane", "Groundnut", "Chilli", "Turmeric",
    "Soybean", "Pulses", "Millets"
]


def apply_dark_theme():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #071812 0%, #0b2119 55%, #10291e 100%);
        color: #ecfdf5;
    }

    [data-testid="stSidebar"] {
        background: #06140f;
        border-right: 1px solid #1d4934;
    }

    [data-testid="stHeader"] {
        background: rgba(7, 24, 18, 0.85);
    }

    h1, h2, h3 {
        color: #d1fae5 !important;
    }

    p, label, .stMarkdown {
        color: #d1e7d9;
    }

    [data-testid="stMetric"] {
        background: #102b20;
        border: 1px solid #286344;
        padding: 18px;
        border-radius: 14px;
    }

    [data-testid="stMetricValue"] {
        color: #86efac;
    }

    div[data-baseweb="select"] > div {
        background-color: #102b20;
        border-color: #286344;
        border-radius: 9px;
    }

    .stButton > button, .stDownloadButton > button {
        background: #16834b;
        color: white;
        border: 1px solid #36a66c;
        border-radius: 9px;
        font-weight: 600;
    }

    .stButton > button:hover, .stDownloadButton > button:hover {
        background: #20a45f;
        color: white;
        border-color: #86efac;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #286344;
        border-radius: 12px;
    }

    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    hr {
        border-color: #286344;
    }
    </style>
    """, unsafe_allow_html=True)


def render_sidebar():
    apply_dark_theme()

    # Clickable logo / Home link
    st.sidebar.page_link(
        PAGES["home"],
        label="🌱 AgriSmart AI",
        icon="🏠"
    )

    st.sidebar.caption("SMART AGRICULTURE ANALYTICS")
    st.sidebar.divider()

    st.sidebar.subheader("Agricultural Intelligence Data Filters")
    st.sidebar.markdown("**Data Filters**")

    selected_state = st.sidebar.selectbox(
        "Select State:",
        STATES,
        key="selected_state"
    )

    selected_crop = st.sidebar.selectbox(
        "Crop Analytics:",
        CROPS,
        key="selected_crop"
    )

    st.sidebar.divider()
    st.sidebar.markdown("**Analytics Pages**")

    for key in ["crop", "soil", "weather", "recommendation", "dataset"]:
        st.sidebar.page_link(PAGES[key])

    st.sidebar.divider()
    st.sidebar.caption("Growing smarter. Farming better.")

    return selected_state, selected_crop
