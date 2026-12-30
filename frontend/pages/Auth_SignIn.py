"""Sign In page for AgriSmart AI."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import authenticate_user, is_authenticated, login_session, reset_password
from frontend.components.sidebar import apply_auth_styles, apply_theme, render_brand_logo
from frontend.navigation import PAGES

if is_authenticated():
    st.switch_page(PAGES["historical"])

apply_theme(hide_sidebar=True)
apply_auth_styles()

# Top-left header logo
render_brand_logo(key="signin_brand_logo", align="left")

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
            """
<style>
.st-key-forgot_password_btn,
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stBaseButton-tertiary"] {
    display: flex !important;
    justify-content: flex-end !important;
}
.st-key-forgot_password_btn button,
[data-testid="stVerticalBlockBorderWrapper"] button[kind="tertiary"],
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stBaseButton-tertiary"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    margin: -0.25rem 0 0.45rem 0 !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    color: #6ee7b7 !important;
    min-height: 0 !important;
    height: auto !important;
    width: auto !important;
    line-height: 1.3 !important;
}
.st-key-forgot_password_btn button:hover,
[data-testid="stVerticalBlockBorderWrapper"] button[kind="tertiary"]:hover,
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stBaseButton-tertiary"]:hover {
    color: #ecfdf5 !important;
    text-decoration: underline !important;
    background: transparent !important;
    border: none !important;
}
</style>
"""
        )

        if st.session_state.get("show_forgot_password", False):
            st.html(
                '<div style="margin-bottom: 1.15rem;">'
                '<h2 style="margin: 0 0 0.25rem 0; font-size: 1.65rem; font-weight: 700; color: #ecfdf5;">'
                "Reset Password</h2>"
                '<p style="margin: 0; font-size: 0.92rem; color: #a7f3d0; opacity: 0.88;">'
                "Verify your username and email to set a new password.</p>"
                "</div>"
            )

            with st.form("forgot_password_form", clear_on_submit=False, border=False):
                fp_username = st.text_input("Username", placeholder="Enter your username")
                fp_email = st.text_input("Registered Email", placeholder="you@example.com")
                fp_new_pw = st.text_input(
                    "New Password",
                    type="password",
                    placeholder="Min 6 characters",
                )
                fp_confirm_pw = st.text_input(
                    "Confirm New Password",
                    type="password",
                    placeholder="Re-enter new password",
                )
                fp_submit = st.form_submit_button("Reset Password →", type="primary", width="stretch")

            if fp_submit:
                if fp_new_pw != fp_confirm_pw:
                    st.error("New passwords do not match.")
                else:
                    ok, msg = reset_password(fp_username, fp_email, fp_new_pw)
                    if ok:
                        st.session_state["show_forgot_password"] = False
                        st.session_state["password_reset_success"] = msg
                        st.rerun()
                    else:
                        st.error(msg)

            if st.button("← Back to Sign In", width="stretch", key="back_to_signin_btn"):
                st.session_state["show_forgot_password"] = False
                st.rerun()
        else:
            st.html(
                '<div style="margin-bottom: 1.15rem;">'
                '<h2 style="margin: 0 0 0.25rem 0; font-size: 1.65rem; font-weight: 700; color: #ecfdf5;">'
                "Welcome back</h2>"
                '<p style="margin: 0; font-size: 0.92rem; color: #a7f3d0; opacity: 0.88;">'
                "Sign in to access your AgriSmart AI workspace.</p>"
                "</div>"
            )

            if reset_msg := st.session_state.pop("password_reset_success", None):
                st.success(reset_msg)

            identifier = st.text_input(
                "Username or Email",
                placeholder="you@example.com or username",
                key="signin_identifier",
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="signin_password",
            )

            _, fp_col = st.columns([1.4, 1.0])
            with fp_col:
                if st.button("Forgot password?", key="forgot_password_btn", type="tertiary"):
                    st.session_state["show_forgot_password"] = True
                    st.rerun()

            submitted = st.button("Sign In →", type="primary", width="stretch", key="signin_submit_btn")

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
