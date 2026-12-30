"""User Profile page for AgriSmart AI."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.components.auth import get_user_profile, login_session, update_user_profile
from frontend.components.data_utils import list_uploaded_datasets, reset_uploaded_dataset
from frontend.components.sidebar import render_footer, render_sidebar

user = render_sidebar()
profile = get_user_profile(user["id"]) or user

header_col, action_col = st.columns([5, 1.4], vertical_alignment="center")
with header_col:
    st.title("👤 Profile")
    st.caption("View and edit your account details, and manage datasets uploaded in your current session.")
with action_col:
    if not st.session_state.get("editing_profile", False):
        if st.button("✏️ Edit Profile", key="edit_profile_btn", width="stretch"):
            st.session_state["editing_profile"] = True
            st.rerun()

if st.session_state.pop("profile_update_success", False):
    st.success("Profile updated successfully.")

if st.session_state.get("editing_profile", False):
    with st.form("edit_profile_form", clear_on_submit=False):
        st.subheader("Edit Profile Details")
        f_col1, f_col2 = st.columns(2)
        with f_col1:
            new_full_name = st.text_input("Full Name", value=profile["full_name"])
            new_username = st.text_input("Username", value=profile["username"])
        with f_col2:
            new_email = st.text_input("Email", value=profile["email"])
            new_password = st.text_input(
                "New Password (optional)",
                type="password",
                placeholder="Leave blank to keep current password",
            )
            confirm_password = st.text_input(
                "Confirm New Password",
                type="password",
                placeholder="Re-enter new password",
            )

        btn_save, btn_cancel, _ = st.columns([1.2, 1.2, 3.6])
        with btn_save:
            save_clicked = st.form_submit_button("Save Changes", type="primary", width="stretch")
        with btn_cancel:
            cancel_clicked = st.form_submit_button("Cancel", width="stretch")

    if cancel_clicked:
        st.session_state["editing_profile"] = False
        st.rerun()

    if save_clicked:
        if new_password and new_password != confirm_password:
            st.error("New passwords do not match.")
        else:
            ok, result = update_user_profile(
                user["id"],
                new_full_name,
                new_username,
                new_email,
                new_password,
            )
            if ok:
                login_session(result)
                st.session_state["editing_profile"] = False
                st.session_state["profile_update_success"] = True
                st.rerun()
            else:
                st.error(result)
else:
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Full Name", profile["full_name"])
        st.metric("Username", profile["username"])
    with col2:
        st.metric("Email", profile["email"])
        st.metric("Password", "••••••••")

st.divider()
st.subheader("📂 Uploaded Session Datasets")

uploaded = list_uploaded_datasets()
if not uploaded:
    st.info("No datasets uploaded in this session yet. Upload CSV files from Historical Analytics or Crop Recommendation.")
else:
    for filename, df in uploaded.items():
        c1, c2, c3 = st.columns([3, 2, 1.5], vertical_alignment="center")
        c1.write(f"**{filename}**")
        c2.write(f"{len(df):,} rows × {len(df.columns)} columns")
        if c3.button("Clear", key=f"clear_profile_{filename}", width="stretch"):
            reset_uploaded_dataset(filename)
            st.rerun()

render_footer()
