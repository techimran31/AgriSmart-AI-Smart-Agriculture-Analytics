
import streamlit as st

from frontend.navigation import PAGES

st.set_page_config(
    page_title="AgriSmart AI",
    page_icon="🌱",
    layout="wide"
)

navigation = st.navigation(
    list(PAGES.values()),
    position="hidden"
)

navigation.run()
