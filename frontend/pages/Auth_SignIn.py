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

st.html('<div style="height: 5vh;"></div>')

_, center_col, _ = st.columns([1.3, 2.0, 1.3])

with center_col:
    st.html(
        '<div class="agri-glass-card" style="margin-top: 0.75rem; margin-bottom: 1rem;">'
        '<h2 style="margin: 0 0 0.35rem 0;">Sign In</h2>'
        '<p style="margin: 0; color: #bbf7d0;">Access your AgriSmart AI workspace.</p>'
        '</div>'
    )

    with st.form("signin_form", clear_on_submit=False):
        identifier = st.text_input("Username or Email", placeholder="Enter username or email")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submitted = st.form_submit_button("Sign In", type="primary", width="stretch")

    if submitted:
        ok, result = authenticate_user(identifier, password)
        if ok:
            login_session(result)
            st.switch_page(PAGES["historical"])
        else:
            st.error(result)

    if st.button("Need an account? Go to Sign Up", width="stretch"):
        st.switch_page(PAGES["signup"])
