"""Main entrypoint for the AgriSmart AI Streamlit application."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import init_auth_db
from frontend.navigation import PAGES

st.set_page_config(
    page_title="AgriSmart AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_auth_db()

navigation = st.navigation(
    list(PAGES.values()),
    position="hidden",
)

navigation.run()
