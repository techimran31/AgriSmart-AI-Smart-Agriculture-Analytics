"""Navigation page registry for AgriSmart AI."""

from pathlib import Path

import streamlit as st

PAGES_DIR = Path(__file__).resolve().parent / "pages"

PAGES = {
    "home": st.Page(
        str(PAGES_DIR / "0_Home.py"),
        title="AgriSmart AI",
        icon="🌱",
        default=True,
    ),
    "signin": st.Page(
        str(PAGES_DIR / "Auth_SignIn.py"),
        title="Sign In",
        icon="🔐",
    ),
    "signup": st.Page(
        str(PAGES_DIR / "Auth_SignUp.py"),
        title="Sign Up",
        icon="📝",
    ),
    "historical": st.Page(
        str(PAGES_DIR / "1_Historical_Analytics.py"),
        title="Historical Analytics",
        icon="📊",
    ),
    "recommendation": st.Page(
        str(PAGES_DIR / "2_Crop_Recommendation.py"),
        title="Crop Recommendation",
        icon="🌾",
    ),
    "profile": st.Page(
        str(PAGES_DIR / "3_Profile.py"),
        title="Profile",
        icon="👤",
    ),
}
