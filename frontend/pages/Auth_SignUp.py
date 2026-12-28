"""Sign Up page for AgriSmart AI."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import is_authenticated, login_session, register_user
from frontend.components.sidebar import apply_theme, render_brand_logo
from frontend.navigation import PAGES

if is_authenticated():
    st.switch_page(PAGES["historical"])

apply_theme(hide_sidebar=True)

top_left, top_spacer, top_right = st.columns([3, 5.5, 1.5], vertical_alignment="center")
with top_left:
    render_brand_logo(key="signup_brand_logo")
with top_right:
    if st.button("← Home", width="stretch", key="signup_home_btn"):
        st.switch_page(PAGES["home"])

st.html('<div style="height: 3vh;"></div>')

_, center_col, _ = st.columns([1.3, 2.0, 1.3])

with center_col:
    st.html(
        '<div class="agri-glass-card" style="margin-top: 0.75rem; margin-bottom: 1rem;">'
        '<h2 style="margin: 0 0 0.35rem 0;">Sign Up</h2>'
        '<p style="margin: 0; color: #bbf7d0;">Create your personal agricultural workspace.</p>'
        '</div>'
    )

    with st.form("signup_form", clear_on_submit=False):
        full_name = st.text_input("Full Name", placeholder="Enter your full name")
        username = st.text_input("Username", placeholder="Choose a username (min 3 chars)")
        email = st.text_input("Email", placeholder="Enter your email address")
        password = st.text_input("Password", type="password", placeholder="Create a password (min 6 chars)")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Re-enter your password")
        submitted = st.form_submit_button("Create Account", type="primary", width="stretch")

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

    if st.button("Already have an account? Go to Sign In", width="stretch"):
        st.switch_page(PAGES["signin"])
