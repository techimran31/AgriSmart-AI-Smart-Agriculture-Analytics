"""User Profile page for AgriSmart AI."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import get_user_profile
from frontend.components.data_utils import list_uploaded_datasets, reset_uploaded_dataset
from frontend.components.sidebar import render_sidebar
from frontend.navigation import PAGES

user = render_sidebar()
profile = get_user_profile(user["id"]) or user

st.title("👤 Profile")
st.caption("View your account details and manage datasets uploaded in your current session.")

col1, col2 = st.columns(2)
with col1:
    st.metric("Full Name", profile["full_name"])
    st.metric("Username", profile["username"])
with col2:
    st.metric("Email", profile["email"])
    created_at = str(profile.get("created_at", "Active Session"))
    st.metric("Member Since", created_at.split(" ")[0])

st.divider()
st.subheader("📂 Uploaded Session Datasets")

uploaded = list_uploaded_datasets()
if not uploaded:
    st.info("No datasets uploaded in this session yet. Upload CSV files from Historical Analytics or Crop Recommendation.")
else:
    for filename, df in uploaded.items():
        c1, c2, c3 = st.columns([3, 2, 1.5], vertical_alignment="center")
        c1.write(f"**{filename}**")
        c2.write(f"{len(df):,} rows × {len(df.columns)} columns")
        if c3.button("Clear", key=f"clear_profile_{filename}", width="stretch"):
            reset_uploaded_dataset(filename)
            st.rerun()

st.divider()
nav1, nav2 = st.columns(2)
with nav1:
    if st.button("📊 Go to Historical Analytics", width="stretch", key="profile_goto_hist"):
        st.switch_page(PAGES["historical"])
with nav2:
    if st.button("🌾 Go to Crop Recommendation", width="stretch", key="profile_goto_rec"):
        st.switch_page(PAGES["recommendation"])
