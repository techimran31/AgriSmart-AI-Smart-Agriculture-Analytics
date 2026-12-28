"""Sign Up page for AgriSmart AI."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import is_authenticated, login_session, register_user
from frontend.components.sidebar import apply_auth_styles, apply_theme, render_brand_logo
from frontend.navigation import PAGES

if is_authenticated():
    st.switch_page(PAGES["historical"])

apply_theme(hide_sidebar=True)
apply_auth_styles()

# Top-right header logo
render_brand_logo(key="signup_brand_logo", align="right")

st.html('<div style="height: 2vh;"></div>')

# Split hero + fixed-size unified glassmorphic Sign Up card
left_col, gap_col, right_col = st.columns([1.05, 0.15, 1.15], vertical_alignment="center")

with left_col:
    st.html(
        """
<div>
  <div class="auth-badge">🌿 Smart Agriculture Platform</div>
  <h1 class="auth-hero-title">Create your agricultural workspace.</h1>
  <p class="auth-hero-sub">
    Join AgriSmart AI to unlock historical crop analytics, soil &amp; weather
    insights, and personalized ML crop recommendations.
  </p>
  <div class="auth-feature-list">
    <div class="auth-feature-item">
      <div class="auth-feature-icon">📊</div>
      <div>
        <p class="auth-feature-title">Historical Analytics</p>
        <p class="auth-feature-desc">Explore multi-year crop production, soil nutrients, and rainfall trends.</p>
      </div>
    </div>
    <div class="auth-feature-item">
      <div class="auth-feature-icon">🌾</div>
      <div>
        <p class="auth-feature-title">ML Crop Recommendation</p>
        <p class="auth-feature-desc">Get quarter-based crop predictions tailored to your field conditions.</p>
      </div>
    </div>
    <div class="auth-feature-item">
      <div class="auth-feature-icon">⚡</div>
      <div>
        <p class="auth-feature-title">Instant Setup</p>
        <p class="auth-feature-desc">Upload your own CSV datasets or start immediately with built-in data.</p>
      </div>
    </div>
  </div>
</div>
"""
    )

with right_col:
    with st.container(border=True):
        st.html(
            '<div style="margin-bottom: 1rem;">'
            '<h2 style="margin: 0 0 0.25rem 0; font-size: 1.6rem; font-weight: 700; color: #ecfdf5;">'
            "Create Account</h2>"
            '<p style="margin: 0; font-size: 0.9rem; color: #a7f3d0; opacity: 0.88;">'
            "Set up your personal AgriSmart AI workspace.</p>"
            "</div>"
        )

        with st.form("signup_form", clear_on_submit=False, border=False):
            row1_left, row1_right = st.columns(2)
            with row1_left:
                full_name = st.text_input("Full Name", placeholder="Your full name")
            with row1_right:
                username = st.text_input("Username", placeholder="Min 3 characters")

            email = st.text_input("Email", placeholder="you@example.com")

            row3_left, row3_right = st.columns(2)
            with row3_left:
                password = st.text_input("Password", type="password", placeholder="Min 6 characters")
            with row3_right:
                confirm_password = st.text_input(
                    "Confirm Password", type="password", placeholder="Re-enter password"
                )

            submitted = st.form_submit_button("Create Account →", type="primary", width="stretch")

        if submitted:
            if password != confirm_password:
                st.error("Passwords do not match.")
            else:
                ok, result = register_user(full_name, username, email, password)
                if ok:
                    login_session(result)
                    st.switch_page(PAGES["historical"])
                else:
                    st.error(result)

        st.html('<div class="auth-divider">Already have an account?</div>')

        if st.button("Sign In", width="stretch", key="goto_signin_btn"):
            st.switch_page(PAGES["signin"])
