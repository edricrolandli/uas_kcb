"""Aplikasi Streamlit untuk analisis sentimen feedback aslab IKLC."""

import streamlit as st

from views import summary
from views.common import APP_NAME

st.set_page_config(page_title=APP_NAME, layout="wide")

nav = st.navigation(
    [
        st.Page(summary.page, title="Ringkasan semester", url_path="ringkasan", default=True),
    ],
    position="top",
)
nav.run()
