"""Sign In page for AgriSmart AI."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import authenticate_user, is_authenticated, login_session
from frontend.components.sidebar import apply_theme
from frontend.navigation import PAGES

if is_authenticated():
    st.switch_page(PAGES["historical"])

apply_theme(hide_sidebar=True)

st.html(
    """
<style>
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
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

/* Unified glassmorphic auth card */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(7, 24, 18, 0.86) !important;
    border: 1px solid rgba(74, 222, 128, 0.28) !important;
    border-radius: 22px !important;
    backdrop-filter: blur(18px) !important;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45) !important;
    padding: 1.5rem 1.4rem 1.35rem 1.4rem !important;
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

/* Primary Sign In button */
[data-testid="stFormSubmitButton"] > button {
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

[data-testid="stFormSubmitButton"] > button:hover {
    filter: brightness(1.08) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 12px 26px rgba(16, 185, 129, 0.38) !important;
}

/* Secondary ghost buttons (Back to Home & Create Account) */
.stButton > button {
    background: rgba(16, 185, 129, 0.08) !important;
    border: 1px solid rgba(52, 211, 153, 0.3) !important;
    border-radius: 11px !important;
    color: #a7f3d0 !important;
    font-weight: 500 !important;
    transition: background 0.2s ease, border-color 0.2s ease, color 0.2s ease !important;
}

.stButton > button:hover {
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

# Top navigation bar
top_left, top_spacer, top_right = st.columns([3, 5.5, 1.5], vertical_alignment="center")
with top_left:
    st.html(
        '<div style="display:flex;align-items:center;gap:0.55rem;">'
        '<span style="font-size:1.65rem;line-height:1;">🌱</span>'
        '<span style="font-size:1.25rem;font-weight:700;color:#ecfdf5;letter-spacing:0.01em;">'
        "AgriSmart AI</span>"
        "</div>"
    )
with top_right:
    if st.button("← Home", width="stretch", key="signin_home_btn"):
        st.switch_page(PAGES["home"])

st.html('<div style="height: 3.5vh;"></div>')

# Split hero + unified glassmorphic Sign In card
left_col, gap_col, right_col = st.columns([1.15, 0.18, 1.0], vertical_alignment="center")

with left_col:
    st.html(
        """
<div>
  <div class="auth-badge">🌿 Smart Agriculture Platform</div>
  <h1 class="auth-hero-title">Grow smarter with data-driven insights.</h1>
  <p class="auth-hero-sub">
    Monitor historical crop yields, explore soil and weather patterns, and get
    AI-powered crop recommendations in one workspace.
  </p>
  <div class="auth-feature-list">
    <div class="auth-feature-item">
      <div class="auth-feature-icon">📊</div>
      <div>
        <p class="auth-feature-title">Historical Analytics</p>
        <p class="auth-feature-desc">Interactive trends across crops, seasons, soil health, and rainfall.</p>
      </div>
    </div>
    <div class="auth-feature-item">
      <div class="auth-feature-icon">🌾</div>
      <div>
        <p class="auth-feature-title">ML Crop Recommendation</p>
        <p class="auth-feature-desc">Tailored crop suggestions from NPK levels, pH, temperature, and humidity.</p>
      </div>
    </div>
    <div class="auth-feature-item">
      <div class="auth-feature-icon">🔒</div>
      <div>
        <p class="auth-feature-title">Personal Workspace</p>
        <p class="auth-feature-desc">Securely save your analyses and agricultural planning sessions.</p>
      </div>
    </div>
  </div>
</div>
"""
    )

with right_col:
    with st.container(border=True):
        st.html(
            '<div style="margin-bottom: 1.15rem;">'
            '<h2 style="margin: 0 0 0.25rem 0; font-size: 1.65rem; font-weight: 700; color: #ecfdf5;">'
            "Welcome back</h2>"
            '<p style="margin: 0; font-size: 0.92rem; color: #a7f3d0; opacity: 0.88;">'
            "Sign in to access your AgriSmart AI workspace.</p>"
            "</div>"
        )

        with st.form("signin_form", clear_on_submit=False, border=False):
            identifier = st.text_input(
                "Username or Email",
                placeholder="you@example.com or username",
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
            )
            submitted = st.form_submit_button("Sign In →", type="primary", width="stretch")

        if submitted:
            ok, result = authenticate_user(identifier, password)
            if ok:
                login_session(result)
                st.switch_page(PAGES["historical"])
            else:
                st.error(result)

        st.html('<div class="auth-divider">New to AgriSmart AI?</div>')

        if st.button("Create an account", width="stretch", key="goto_signup_btn"):
            st.switch_page(PAGES["signup"])
