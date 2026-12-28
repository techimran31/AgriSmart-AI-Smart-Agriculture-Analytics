"""Sign In page for AgriSmart AI."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import authenticate_user, is_authenticated, login_session
from frontend.components.sidebar import apply_auth_styles, apply_theme, render_brand_logo
from frontend.navigation import PAGES

if is_authenticated():
    st.switch_page(PAGES["historical"])

apply_theme(hide_sidebar=True)
apply_auth_styles()

# Top-right header logo
render_brand_logo(key="signin_brand_logo", align="right")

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
