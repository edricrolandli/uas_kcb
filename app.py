"""Aplikasi Streamlit untuk analisis sentimen feedback aslab IKLC."""

import streamlit as st

from views import check_comment, summary
from views.common import APP_NAME

st.set_page_config(page_title=APP_NAME, layout="wide")

summary_page = st.Page(summary.page, title="Ringkasan semester", url_path="ringkasan", default=True)
check_page = st.Page(check_comment.page, title="Cek komentar", url_path="cek-komentar")
nav = st.navigation([summary_page, check_page], position="hidden")

# Navigasi bawaan disembunyikan dan diganti bilah melayang di tengah bawah layar. Posisi dan
# efek kacanya diatur di views/common.py (.st-key-floatnav).
with st.container(key="floatnav", horizontal=True, width="content", gap="small"):
    st.page_link(summary_page)
    st.page_link(check_page)

nav.run()
