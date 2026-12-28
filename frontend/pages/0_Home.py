"""Home landing page for AgriSmart AI."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import is_authenticated
from frontend.components.sidebar import apply_theme, render_brand_logo
from frontend.navigation import PAGES

authenticated = is_authenticated()
allow_home = st.session_state.pop("allow_home_view", False)
if authenticated and not allow_home:
    st.switch_page(PAGES["historical"])

apply_theme(hide_sidebar=True)

# Header: left corner logo, right corner Sign In / Dashboard button
nav_left, nav_spacer, nav_right = st.columns([2.2, 6.4, 1.4], vertical_alignment="center")

with nav_left:
    render_brand_logo(key="home_brand_logo")

with nav_right:
    if authenticated:
        if st.button("Dashboard →", type="primary", width="stretch", key="nav_dashboard_btn"):
            st.switch_page(PAGES["historical"])
    else:
        if st.button("Sign In", type="primary", width="stretch", key="nav_signin_btn"):
            st.switch_page(PAGES["signin"])

KEY_FEATURES = [
    (
        "🌾",
        "Crop Analysis",
        "Analyze crop-related data, growth conditions, and agricultural performance to understand crop health and productivity.",
    ),
    (
        "🌱",
        "Soil Analysis",
        "Analyze soil parameters and fertility to understand soil quality and its suitability for cultivation.",
    ),
    (
        "🌦️",
        "Weather Analysis",
        "Explore weather conditions and environmental factors to support better agricultural planning.",
    ),
    (
        "🌿",
        "Crop Recommendation",
        "Get suitable crop recommendations based on soil properties and environmental conditions.",
    ),
]

features_html = "".join(
    f'<div class="agri-feature-item">'
    f'<div class="agri-feature-icon">{icon}</div>'
    f'<div class="agri-feature-body">'
    f'<div class="agri-feature-title">{title}</div>'
    f'<div class="agri-feature-desc">{desc}</div>'
    f'</div>'
    f'</div>'
    for icon, title, desc in KEY_FEATURES
)

# Body (on open page cover, without outer box border)
st.html(
    """
    <style>
    [data-testid="stMainBlockContainer"] {
        padding: 1.5rem 2.5rem 1.5rem 2.5rem !important;
        max-width: 100% !important;
        position: relative;
        z-index: 10;
    }
    .agri-cover-body {
        text-align: center;
        max-width: 1080px;
        margin: 0 auto;
        padding: 3rem 1rem 2.5rem 1rem;
    }
    .agri-cover-title {
        font-size: 2.85rem;
        font-weight: 700;
        color: #ecfdf5;
        margin: 0 0 0.85rem 0;
        line-height: 1.18;
    }
    .agri-cover-subtitle {
        font-size: 1.18rem;
        font-weight: 500;
        color: #bbf7d0;
        margin: 0;
        line-height: 1.55;
    }
    .agri-cover-desc {
        font-size: 1.02rem;
        color: #d1fae5;
        max-width: 740px;
        margin: 1.15rem auto 0 auto;
        line-height: 1.65;
        opacity: 0.92;
    }
    .agri-features-heading {
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #86efac;
        margin: 2.5rem 0 1.25rem 0;
    }
    .agri-features-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1.15rem;
        max-width: 960px;
        margin: 0 auto;
        text-align: left;
    }
    @media (max-width: 640px) {
        .agri-features-grid {
            grid-template-columns: 1fr;
        }
    }
    .agri-feature-item {
        display: flex;
        align-items: flex-start;
        gap: 0.85rem;
        background: rgba(6, 20, 15, 0.45);
        backdrop-filter: blur(8px);
        border: none;
        border-radius: 12px;
        padding: 1.15rem 1.25rem;
    }
    .agri-feature-icon {
        font-size: 1.5rem;
        line-height: 1.2;
        flex-shrink: 0;
    }
    .agri-feature-title {
        font-size: 1.02rem;
        font-weight: 600;
        color: #ecfdf5;
        margin-bottom: 0.3rem;
    }
    .agri-feature-desc {
        font-size: 0.92rem;
        color: #bbf7d0;
        line-height: 1.5;
        opacity: 0.92;
    }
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
    """
    f'<div class="agri-cover-body">'
    f'<h1 class="agri-cover-title">Welcome to AgriSmart AI 🌱</h1>'
    f'<p class="agri-cover-subtitle">'
    f'Empowering Farmers with Artificial Intelligence and Data-Driven Agricultural Insights.'
    f'</p>'
    f'<p class="agri-cover-desc">'
    f'Transform the future of farming with intelligent agricultural solutions. '
    f'AgriSmart AI helps farmers make smarter decisions through advanced data analytics, '
    f'machine learning, and predictive insights.'
    f'</p>'
    f'<div class="agri-features-heading">Key Features</div>'
    f'<div class="agri-features-grid">{features_html}</div>'
    f'</div>'
    f'<div class="agri-page-footer">'
    f'<p class="agri-footer-tagline">Smart Decisions. Better Farming.</p>'
    f'<p class="agri-footer-mission">Building a Sustainable Agricultural Future 🌍</p>'
    f'<p class="agri-footer-copy">© 2026 AgriSmart AI. All Rights Reserved.</p>'
    f'</div>'
)
