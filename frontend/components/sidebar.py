"""Shared agriculture background theme and post-login sidebar."""

import base64
from pathlib import Path

import streamlit as st

from frontend.components.auth import logout_session, require_auth
from frontend.navigation import PAGES

ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"
BG_IMAGE_PATH = ASSETS_DIR / "agri_bg.jpg"


@st.cache_data(show_spinner=False)
def _load_bg_base64() -> str:
    """Read and base64-encode the agriculture background image."""
    if not BG_IMAGE_PATH.exists():
        return ""
    return base64.b64encode(BG_IMAGE_PATH.read_bytes()).decode("ascii")


def apply_theme(hide_sidebar: bool = False) -> None:
    """Apply the agriculture background theme and clean UI chrome."""
    bg_b64 = _load_bg_base64()
    if bg_b64:
        app_bg_css = (
            "background-image: "
            "linear-gradient(135deg, rgba(6, 20, 15, 0.78) 0%, "
            "rgba(9, 29, 21, 0.80) 55%, rgba(12, 34, 24, 0.84) 100%), "
            f"url('data:image/jpeg;base64,{bg_b64}');"
            "background-size: cover;"
            "background-position: center;"
            "background-attachment: fixed;"
        )
    else:
        app_bg_css = (
            "background: linear-gradient(135deg, #071812 0%, #0b2119 55%, #10291e 100%);"
        )

    sidebar_css = ""
    if hide_sidebar:
        sidebar_css = """
[data-testid="stHeader"],
[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}
"""

    css = f"""
<style>
.stApp {{
    {app_bg_css}
    color: #ecfdf5;
}}

[data-testid="stHeader"] {{
    background: transparent !important;
    pointer-events: none !important;
}}

[data-testid="stHeader"] button,
[data-testid="stHeader"] [role="button"] {{
    pointer-events: auto !important;
}}

[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu,
footer {{
    display: none !important;
}}

{sidebar_css}

[data-testid="stSidebar"] {{
    background: rgba(6, 20, 15, 0.92) !important;
    backdrop-filter: blur(10px);
    border-right: 1px solid rgba(52, 211, 153, 0.22);
}}

h1, h2, h3 {{
    color: #d1fae5 !important;
}}

p, label, .stMarkdown {{
    color: #d1e7d9;
}}

[data-testid="stMetric"] {{
    background: rgba(13, 38, 28, 0.86);
    border: 1px solid rgba(54, 166, 108, 0.45);
    backdrop-filter: blur(8px);
    padding: 18px;
    border-radius: 14px;
}}

[data-testid="stMetricValue"] {{
    color: #86efac !important;
}}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {{
    background-color: rgba(13, 38, 28, 0.9) !important;
    border-color: rgba(54, 166, 108, 0.45) !important;
    border-radius: 9px;
}}

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {{
    background: #16834b;
    color: #ffffff;
    border: 1px solid #36a66c;
    border-radius: 10px;
    font-weight: 600;
}}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {{
    background: #20a45f;
    color: #ffffff;
    border-color: #86efac;
}}

button[kind="tertiary"],
[data-testid="stBaseButton-tertiary"] {{
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0.15rem 0 !important;
    color: #ecfdf5 !important;
    font-size: 1.35rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.01em !important;
    line-height: 1.2 !important;
    justify-content: flex-start !important;
}}

button[kind="tertiary"]:hover,
[data-testid="stBaseButton-tertiary"]:hover {{
    background: transparent !important;
    border: none !important;
    color: #86efac !important;
}}

[data-testid="stDataFrame"],
[data-testid="stFileUploader"] {{
    background: rgba(13, 38, 28, 0.78);
    border: 1px solid rgba(54, 166, 108, 0.35);
    border-radius: 12px;
    padding: 8px;
}}

[data-testid="stAlert"] {{
    border-radius: 12px;
}}

hr {{
    border-color: rgba(54, 166, 108, 0.35);
}}

.agri-glass-card {{
    background: rgba(8, 26, 19, 0.84);
    border: 1px solid rgba(74, 222, 128, 0.28);
    backdrop-filter: blur(14px);
    border-radius: 20px;
    padding: 2.5rem 2.25rem;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
}}

.agri-hero-title {{
    font-size: 2.5rem;
    font-weight: 700;
    color: #ecfdf5;
    margin: 0 0 0.75rem 0;
    line-height: 1.2;
}}

.agri-hero-subtitle {{
    font-size: 1.08rem;
    color: #bbf7d0;
    margin: 0;
    line-height: 1.6;
}}
</style>
"""
    st.html(css)


def render_brand_logo(container=st, key: str = "brand_logo_btn") -> None:
    """Render the clickable AgriSmart AI logo linking to the Home page."""
    if container.button("🌱 AgriSmart AI", key=key, type="tertiary"):
        st.session_state["allow_home_view"] = True
        st.switch_page(PAGES["home"])


def render_sidebar() -> dict:
    """Protect post-login pages and render the minimal authenticated sidebar."""
    user = require_auth(PAGES["home"])
    apply_theme(hide_sidebar=False)

    render_brand_logo(container=st, key="page_brand_logo")
    render_brand_logo(container=st.sidebar, key="sidebar_brand_logo")
    st.sidebar.caption(f"Signed in as **{user['full_name']}**")
    st.sidebar.divider()

    st.sidebar.page_link(
        PAGES["historical"],
        label="Historical Analytics",
        icon="📊",
    )
    st.sidebar.caption("(Soil, Crop, Weather)")

    st.sidebar.page_link(
        PAGES["recommendation"],
        label="Crop Recommendation",
        icon="🌾",
    )

    st.sidebar.divider()
    if st.sidebar.button("Logout", width="stretch"):
        logout_session()
        st.switch_page(PAGES["home"])

    return user
