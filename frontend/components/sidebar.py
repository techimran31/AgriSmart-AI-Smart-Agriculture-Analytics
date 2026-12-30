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
[data-testid="InputInstructions"],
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
    background-color: rgba(10, 32, 23, 0.92) !important;
    border-color: rgba(54, 166, 108, 0.45) !important;
    border-radius: 9px !important;
    color: #ecfdf5 !important;
}}

div[data-baseweb="select"] span,
div[data-baseweb="select"] svg,
div[data-baseweb="select"] input {{
    color: #ecfdf5 !important;
    fill: #a7f3d0 !important;
}}

div[data-baseweb="popover"] > div,
ul[role="listbox"] {{
    background-color: #081c14 !important;
    border: 1px solid rgba(54, 166, 108, 0.45) !important;
    border-radius: 10px !important;
}}

li[role="option"] {{
    background-color: transparent !important;
    color: #d1fae5 !important;
}}

li[role="option"]:hover,
li[role="option"][aria-selected="true"] {{
    background-color: rgba(16, 185, 129, 0.24) !important;
    color: #ffffff !important;
}}

[data-testid="stNumberInput"] > div,
[data-testid="stNumberInput"] button {{
    background-color: rgba(10, 32, 23, 0.92) !important;
    border-color: rgba(54, 166, 108, 0.45) !important;
    color: #ecfdf5 !important;
}}

[data-testid="stNumberInput"] input {{
    color: #ecfdf5 !important;
    -webkit-text-fill-color: #ecfdf5 !important;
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

[data-testid="stExpander"] {{
    background: rgba(8, 26, 19, 0.86) !important;
    border: 1px solid rgba(54, 166, 108, 0.38) !important;
    border-radius: 14px !important;
    overflow: hidden;
}}

[data-testid="stExpander"] details,
[data-testid="stExpander"] summary {{
    background: rgba(11, 34, 24, 0.92) !important;
    color: #ecfdf5 !important;
    border: none !important;
}}

[data-testid="stExpander"] summary:hover {{
    background: rgba(16, 50, 35, 0.95) !important;
    color: #86efac !important;
}}

[data-testid="stExpander"] summary svg {{
    fill: #86efac !important;
    color: #86efac !important;
}}

[data-testid="stDataFrame"] {{
    background: rgba(10, 32, 23, 0.88) !important;
    border: 1px solid rgba(54, 166, 108, 0.35) !important;
    border-radius: 12px !important;
    padding: 8px;
}}

[data-testid="stFileUploader"] {{
    background: rgba(10, 32, 23, 0.85) !important;
    border: 1px solid rgba(54, 166, 108, 0.35) !important;
    border-radius: 12px !important;
    padding: 8px;
}}

[data-testid="stFileUploaderDropzone"] {{
    background: rgba(7, 22, 16, 0.92) !important;
    border: 1px dashed rgba(52, 211, 153, 0.45) !important;
    border-radius: 10px !important;
    color: #d1fae5 !important;
}}

[data-testid="stFileUploaderDropzone"] * {{
    color: #d1fae5 !important;
}}

[data-testid="stFileUploaderDropzone"] button {{
    background: #16834b !important;
    color: #ffffff !important;
    border: 1px solid #36a66c !important;
    border-radius: 8px !important;
}}

[data-testid="stFileUploaderDropzone"] button:hover {{
    background: #20a45f !important;
    border-color: #86efac !important;
}}

[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlertContainer"],
[data-testid="stNotification"],
[data-baseweb="notification"],
[role="alert"] {{
    background: transparent !important;
    background-color: transparent !important;
    border-color: rgba(54, 166, 108, 0.38) !important;
    border-radius: 12px !important;
    box-shadow: none !important;
    color: #ecfdf5 !important;
}}

[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlertContainer"] p,
[data-testid="stAlertContainer"] div {{
    color: #ecfdf5 !important;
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

[data-testid="stPopover"] {{
    display: flex;
    justify-content: flex-end;
}}

[data-testid="stPopover"] > button {{
    background: rgba(10, 32, 23, 0.9) !important;
    border: 1px solid rgba(52, 211, 153, 0.45) !important;
    border-radius: 999px !important;
    color: #ecfdf5 !important;
    font-size: 0.9rem !important;
    font-weight: 600 !important;
    padding: 0.35rem 0.9rem !important;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25) !important;
}}

[data-testid="stPopover"] > button:hover {{
    background: rgba(22, 131, 75, 0.45) !important;
    border-color: #86efac !important;
    color: #ffffff !important;
}}

[data-testid="stPopoverBody"] {{
    background: rgba(6, 22, 16, 0.97) !important;
    border: 1px solid rgba(52, 211, 153, 0.38) !important;
    border-radius: 14px !important;
    backdrop-filter: blur(16px) !important;
    box-shadow: 0 16px 38px rgba(0, 0, 0, 0.55) !important;
    min-width: 205px !important;
    max-width: 225px !important;
    padding: 0.45rem !important;
}}

[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"] {{
    gap: 0.2rem !important;
}}

[data-testid="stPopoverBody"] .stButton > button {{
    background: transparent !important;
    border: none !important;
    border-radius: 8px !important;
    color: #d1fae5 !important;
    font-size: 0.87rem !important;
    font-weight: 500 !important;
    padding: 0.4rem 0.7rem !important;
    justify-content: flex-start !important;
    box-shadow: none !important;
}}

[data-testid="stPopoverBody"] .stButton > button:hover {{
    background: rgba(16, 185, 129, 0.22) !important;
    color: #ffffff !important;
}}

[data-testid="stPopoverBody"] hr {{
    margin: 0.25rem 0 !important;
    border-color: rgba(54, 166, 108, 0.28) !important;
}}
</style>
"""
    st.html(css)


def render_brand_logo(container=st, key: str = "brand_logo_btn", align: str = "left") -> None:
    """Render the clickable AgriSmart AI logo linking to the Home page."""
    if align == "right" and container is st:
        _, right_col = st.columns([7.5, 2.5], vertical_alignment="center")
        target = right_col
    else:
        target = container

    if target.button("🌱 AgriSmart AI", key=key, type="tertiary"):
        st.session_state["allow_home_view"] = True
        st.switch_page(PAGES["home"])


def apply_auth_styles() -> None:
    """Apply shared glassmorphic styling for Sign In and Sign Up pages."""
    st.html(
        """
<style>
.block-container {
    padding-top: 1.75rem !important;
    padding-bottom: 1.75rem !important;
    max-width: 1120px !important;
}

.auth-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.35rem 0.85rem;
    border-radius: 999px;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.35);
    color: #6ee7b7;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 1.1rem;
}

.auth-hero-title {
    font-size: 2.35rem !important;
    line-height: 1.18 !important;
    font-weight: 800 !important;
    color: #ecfdf5 !important;
    margin: 0 0 0.85rem 0 !important;
    letter-spacing: -0.02em;
}

.auth-hero-sub {
    font-size: 1.02rem;
    line-height: 1.6;
    color: #a7f3d0;
    margin: 0 0 1.6rem 0;
    max-width: 440px;
}

.auth-feature-list {
    display: flex;
    flex-direction: column;
    gap: 0.85rem;
    max-width: 430px;
}

.auth-feature-item {
    display: flex;
    align-items: flex-start;
    gap: 0.85rem;
    padding: 0.85rem 1rem;
    border-radius: 14px;
    background: rgba(7, 25, 18, 0.62);
    border: 1px solid rgba(52, 211, 153, 0.18);
    backdrop-filter: blur(10px);
}

.auth-feature-icon {
    font-size: 1.25rem;
    line-height: 1.2;
    flex-shrink: 0;
}

.auth-feature-title {
    font-size: 0.94rem;
    font-weight: 600;
    color: #ecfdf5;
    margin: 0 0 0.15rem 0;
}

.auth-feature-desc {
    font-size: 0.83rem;
    color: #a7f3d0;
    opacity: 0.85;
    margin: 0;
    line-height: 1.4;
}

/* Unified glassmorphic auth card with fixed comfortable width */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(7, 24, 18, 0.86) !important;
    border: 1px solid rgba(74, 222, 128, 0.28) !important;
    border-radius: 22px !important;
    backdrop-filter: blur(18px) !important;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45) !important;
    padding: 1.5rem 1.4rem 1.35rem 1.4rem !important;
    width: 100% !important;
    max-width: 480px !important;
    margin-left: auto !important;
}

/* Dark translucent inputs matching the emerald theme */
div[data-baseweb="input"],
div[data-baseweb="base-input"] {
    background-color: rgba(10, 32, 23, 0.92) !important;
    border: 1px solid rgba(52, 211, 153, 0.28) !important;
    border-radius: 11px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

div[data-baseweb="input"]:focus-within,
div[data-baseweb="base-input"]:focus-within {
    border-color: #34d399 !important;
    box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.18) !important;
}

div[data-baseweb="input"] input,
div[data-baseweb="base-input"] input {
    color: #ecfdf5 !important;
    -webkit-text-fill-color: #ecfdf5 !important;
    caret-color: #34d399 !important;
    background: transparent !important;
    font-size: 0.95rem !important;
}

div[data-baseweb="input"] input::placeholder,
div[data-baseweb="base-input"] input::placeholder {
    color: rgba(167, 243, 208, 0.45) !important;
    -webkit-text-fill-color: rgba(167, 243, 208, 0.45) !important;
}

div[data-baseweb="input"] button,
div[data-baseweb="base-input"] button {
    color: #a7f3d0 !important;
}

/* Primary submit / action buttons */
[data-testid="stFormSubmitButton"] > button,
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
    border: 1px solid rgba(110, 231, 183, 0.4) !important;
    border-radius: 11px !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 0.98rem !important;
    padding: 0.62rem 1rem !important;
    margin-top: 0.35rem !important;
    box-shadow: 0 8px 22px rgba(16, 185, 129, 0.28) !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease, filter 0.2s ease !important;
}

[data-testid="stFormSubmitButton"] > button:hover,
.stButton > button[kind="primary"]:hover {
    filter: brightness(1.08) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 12px 26px rgba(16, 185, 129, 0.38) !important;
}

/* Secondary ghost buttons */
.stButton > button[kind="secondary"] {
    background: rgba(16, 185, 129, 0.08) !important;
    border: 1px solid rgba(52, 211, 153, 0.3) !important;
    border-radius: 11px !important;
    color: #a7f3d0 !important;
    font-weight: 500 !important;
    transition: background 0.2s ease, border-color 0.2s ease, color 0.2s ease !important;
}

.stButton > button[kind="secondary"]:hover {
    background: rgba(16, 185, 129, 0.18) !important;
    border-color: #6ee7b7 !important;
    color: #ecfdf5 !important;
}

.auth-divider {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin: 0.85rem 0 0.75rem 0;
    color: rgba(167, 243, 208, 0.65);
    font-size: 0.82rem;
}

.auth-divider::before,
.auth-divider::after {
    content: "";
    flex: 1;
    height: 1px;
    background: rgba(52, 211, 153, 0.22);
}
</style>
"""
    )


def render_sidebar() -> dict:
    """Protect post-login pages and render the top header nav bar."""
    user = require_auth(PAGES["home"])
    apply_theme(hide_sidebar=True)

    st.html(
        """
<style>
[data-testid="stMainBlockContainer"],
.block-container {
    max-width: 100% !important;
    padding: 1.25rem 2.5rem 2rem 2.5rem !important;
}
</style>
"""
    )

    nav_left, nav_spacer, nav_right = st.columns([2.5, 5.0, 2.5], vertical_alignment="center")

    with nav_left:
        render_brand_logo(container=nav_left, key="page_brand_logo", align="left")

    with nav_right:
        with st.popover(f"👤 {user['full_name']}"):
            if st.button("👤 Profile", key="nav_menu_profile", width="stretch"):
                st.switch_page(PAGES["profile"])
            if st.button("📊 Historical Analytics", key="nav_menu_historical", width="stretch"):
                st.switch_page(PAGES["historical"])
            if st.button("🌾 Crop Recommendation", key="nav_menu_recommendation", width="stretch"):
                st.switch_page(PAGES["recommendation"])
            st.divider()
            if st.button("🚪 Sign Out", key="nav_menu_signout", width="stretch"):
                logout_session()
                st.switch_page(PAGES["home"])

    st.html('<hr style="margin: 0.35rem 0 1.25rem 0; border-color: rgba(54, 166, 108, 0.28);" />')
    return user


def render_footer() -> None:
    """Render the shared AgriSmart AI footer."""
    st.html(
        """
<style>
.agri-page-footer {
    margin-top: 2.5rem;
    padding: 1.5rem 1rem 0.5rem 1rem;
    border-top: 1px solid rgba(74, 222, 128, 0.2);
    text-align: center;
}
.agri-footer-tagline {
    font-size: 0.98rem;
    font-weight: 600;
    color: #ecfdf5;
    margin: 0 0 0.25rem 0;
}
.agri-footer-mission {
    font-size: 0.9rem;
    color: #bbf7d0;
    margin: 0 0 0.75rem 0;
}
.agri-footer-copy {
    font-size: 0.82rem;
    color: #86efac;
    opacity: 0.8;
    margin: 0;
}
</style>
<div class="agri-page-footer">
    <p class="agri-footer-tagline">Smart Decisions. Better Farming.</p>
    <p class="agri-footer-mission">Building a Sustainable Agricultural Future 🌍</p>
    <p class="agri-footer-copy">© 2026 AgriSmart AI. All Rights Reserved.</p>
</div>
"""
    )
