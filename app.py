"""Aplikasi Streamlit untuk analisis sentimen feedback aslab IKLC."""

import streamlit as st

from views import check_comment, summary
from views.common import APP_NAME

st.set_page_config(page_title=APP_NAME, layout="wide")

nav = st.navigation(
    [
        st.Page(summary.page, title="Ringkasan semester", url_path="ringkasan", default=True),
        st.Page(check_comment.page, title="Cek komentar", url_path="cek-komentar"),
    ],
    position="top",
)
nav.run()
