"""Warna, gaya, dan potongan tampilan yang dipakai kedua halaman."""

import html

import streamlit as st

from src.classifier import Classifier, ModelUnavailable, load_classifier

APP_NAME = "Rekap Masukan Aslab IKLC"

BG = "#14161A"
SURFACE = "#1C1F24"
LINE = "#6B7280"
TEXT = "#ECEAE4"
MUTED = "#A9AEB6"
NEG = "#E8735C"
POS_TEXT = "#86A898"
POS_BAR = "#5E7A6E"
NEU_BAR = "#6B7280"
# Warna resmi IKLC. Kontrasnya 3,33:1 di latar, cukup untuk cincin fokus dan isi tombol
# bertulisan putih (5,44:1), tetapi tidak untuk teks biasa. Tautan memakai warna yang lebih
# terang, #5C9EEB (5,94:1 di permukaan), lewat linkColor di .streamlit/config.toml.
ACCENT = "#0065D9"
ON_ACCENT = "#FFFFFF"

LABEL_TEXT_COLOR = {"Negatif": NEG, "Netral": MUTED, "Positif": POS_TEXT}
LABEL_BAR_COLOR = {"Negatif": NEG, "Netral": NEU_BAR, "Positif": POS_BAR}

MODEL_MISSING = ("Model belum ditemukan di folder `models/` dan belum bisa diunduh dari "
                 "Hugging Face. Periksa koneksi internet atau ikuti langkah unduh model di README, "
                 "lalu muat ulang halaman.")
INSET_MISSING = ("Kamus InSet belum bisa diunduh. Periksa koneksi internet, lalu muat ulang "
                 "halaman.")

CSS = f"""
<style>
[data-testid="stMainBlockContainer"] {{ max-width: 1100px; padding-top: 88px; }}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{ min-height: 44px; }}
[data-testid^="stBaseButton-primary"], [data-testid^="stBaseButton-primary"] p {{ color: {ON_ACCENT}; }}
a:focus-visible, button:focus-visible, [role="switch"]:focus-visible {{
  outline: 2px solid {ACCENT} !important; outline-offset: 2px; }}
[data-baseweb="select"] > div:focus-within {{ box-shadow: 0 0 0 1px {ACCENT}; }}
[data-testid="stCheckbox"] label:has(input:focus-visible) {{
  outline: 2px solid {ACCENT}; outline-offset: 2px; border-radius: 4px; }}
/* Petunjuk bawaan "Press Ctrl+Enter to submit form" berbahasa Inggris. */
[data-testid="InputInstructions"] {{ display: none; }}
.app-name {{ font-size: 14px; font-weight: 700; color: {MUTED}; margin: 0 0 8px 0; }}
.lead {{ color: {MUTED}; margin: -8px 0 24px 0; }}
.note {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 8px;
         padding: 12px 16px; margin: 8px 0 16px 0; }}
.note strong {{ font-weight: 700; }}
.caption {{ color: {MUTED}; font-size: 14px; margin: 4px 0; }}
.numbers {{ font-size: 18px; margin: 24px 0 40px 0; line-height: 1.6; }}
.numbers .neg {{ color: {NEG}; font-weight: 700; }}
.numbers .sep {{ color: {MUTED}; padding: 0 8px; }}
.quote {{ border-left: 3px solid {NEG}; padding: 2px 0 2px 16px; margin: 0 0 24px 0; }}
.quote p {{ font-size: 18px; font-weight: 600; line-height: 1.5; margin: 0 0 4px 0; }}
.quote .meta {{ color: {MUTED}; font-size: 14px; font-weight: 400; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 16px; color: {MUTED}; font-size: 14px;
           margin: 0 0 40px 0; }}
.legend span::before {{ content: ""; display: inline-block; width: 12px; height: 12px;
                        margin-right: 6px; vertical-align: -1px; background: var(--sw); }}
/* Tanpa overflow pada pembungkus: overflow membuat header sticky menempel pada pembungkus,
   bukan pada halaman. Di bawah 640 px tabel berubah menjadi blok (lihat @media di bawah). */
.neg-table {{ width: 100%; border-collapse: collapse; }}
.neg-table th, .neg-table td {{ border: none; }}
.neg-table td.nowrap {{ white-space: nowrap; }}
.neg-table th {{ text-align: left; font-size: 14px; font-weight: 700; color: {MUTED};
                 padding: 8px; border-bottom: 1px solid {LINE}; position: sticky; top: 60px;
                 background: {BG}; z-index: 1; }}
.neg-table td {{ padding: 12px 8px; vertical-align: top; border-bottom: 1px solid #2E3238; }}
.neg-table td.text {{ width: 50%; }}
.neg-table .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.neg-table .flag {{ font-weight: 600; white-space: nowrap; }}
.result-label {{ font-size: 28px; font-weight: 700; margin: 8px 0 16px 0; }}
.prob-row {{ display: grid; grid-template-columns: 72px 1fr 48px; align-items: center;
             gap: 12px; margin: 0 0 8px 0; }}
.prob-track {{ background: {SURFACE}; border: 1px solid #2E3238; height: 16px; }}
.prob-fill {{ height: 100%; }}
.prob-pct {{ text-align: right; font-variant-numeric: tabular-nums; }}
/* Halaman aktif ditandai huruf tebal dan garis bawah aksen, bukan hanya latar abu. */
[data-testid="stTopNavLink"][aria-current="page"],
[data-testid="stSidebarNavLink"][aria-current="page"] {{
  font-weight: 700; box-shadow: inset 0 -2px 0 {ACCENT}; border-radius: 6px 6px 0 0; }}
/* Bilah alat grafik bawaan (Show data, Download as PNG, ...) berbahasa Inggris dan tidak
   dibutuhkan BPH; tanpa ini juga ada empat langkah Tab tambahan sebelum filter. */
[data-testid="stElementToolbar"] {{ display: none; }}
/* Keterangan bawaan kotak unggah diganti lewat CSS karena Streamlit 1.67 belum menyediakan
   pengaturannya. Tulisan tombol "Upload" sengaja tidak diganti: CSS hanya mengubah tampilan,
   sehingga nama yang dibaca pembaca layar dan kontrol suara akan berbeda dari yang terlihat. */
[data-testid="stFileUploaderDropzoneInstructions"] span {{ font-size: 0; }}
[data-testid="stFileUploaderDropzoneInstructions"] span::after {{
  content: "File CSV, maksimal 200 MB"; font-size: 14px; color: {MUTED}; }}
.quote.clamp p:first-child {{ display: -webkit-box; -webkit-line-clamp: 4; line-clamp: 4;
  -webkit-box-orient: vertical; overflow: hidden; }}
.numbers-block {{ margin: 24px 0 40px 0; }}
.numbers-block .numbers {{ margin: 0; }}
.numbers-block .caption {{ margin: 8px 0 0 0; }}
/* Di layar sempit setiap baris tabel menjadi blok: komentar dulu, lalu konteks dalam satu
   baris kecil. Tabel lebar yang digeser ke samping menyembunyikan aslab dan praktikum. */
@media (max-width: 640px) {{
  /* Area sentuh centang dan saklar minimal 44 px; bawaannya hanya 21 px. */
  [data-testid="stCheckbox"] label {{ min-height: 44px; align-items: center; }}
  .neg-table thead {{ display: none; }}
  .neg-table tr {{ display: block; padding: 12px 0; border-bottom: 1px solid #2E3238; }}
  .neg-table td {{ display: inline; padding: 0; border: none; }}
  .neg-table td.text {{ display: block; width: auto; margin-bottom: 4px; }}
  .neg-table td:not(.text) {{ color: {MUTED}; font-size: 14px; white-space: normal; }}
  .neg-table td:not(.text):not(:last-child)::after {{ content: " · "; }}
  .neg-table td[data-label]::before {{ content: attr(data-label) " "; }}
  .neg-table td.flag:empty {{ display: none; }}
}}
</style>
"""


def setup_page() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f'<p class="app-name">{APP_NAME}</p>', unsafe_allow_html=True)


def esc(text) -> str:
    """Spasi dan baris baru dirapatkan: baris kosong akan memutus blok HTML di markdown."""
    return html.escape(" ".join(str(text).split()))


def note(text: str) -> None:
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)


def caption(text: str) -> None:
    st.markdown(f'<p class="caption">{text}</p>', unsafe_allow_html=True)


# Teks ini hanya muncul saat model pertama kali disiapkan. Di server baru, model diunduh dulu
# dari Hugging Face, jadi tanpa keterangan halaman tampak diam selama beberapa menit.
@st.cache_resource(show_spinner="Menyiapkan model. Saat pertama kali dibuka, model sekitar 440 MB "
                                "diunduh dulu, jadi bisa memakan waktu beberapa menit.")
def _cached_classifier() -> Classifier:
    return load_classifier()


def get_classifier() -> Classifier | None:
    """Menampilkan pesan dan mengembalikan None jika model gagal dimuat."""
    try:
        return _cached_classifier()
    except ModelUnavailable as err:
        print(f"Model gagal dimuat: {err}")
        if err.method == "inset":
            note(esc(INSET_MISSING))
        else:
            note(esc(MODEL_MISSING).replace("`models/`", "<code>models/</code>"))
        return None


def method_banner(method: str) -> None:
    if method == "inset":
        note("<strong>Label dari kamus InSet.</strong> Model IndoBERTweet belum terpasang, jadi "
             "halaman ini memakai pembanding tanpa pelatihan. Label ditentukan dari jumlah bobot "
             "kata yang ada di kamus, tanpa angka keyakinan.")


def quote(text: str, meta: str = "", label: str = "Negatif", clamp: bool = False) -> None:
    """Garis kiri memakai warna kelas komentar, jadi bermakna, bukan hiasan.

    clamp memotong kutipan di empat baris; dipakai di Ringkasan karena teks lengkapnya ada di
    tabel di bawahnya."""
    meta_html = f'<p class="meta">{esc(meta)}</p>' if meta else ""
    cls = "quote clamp" if clamp else "quote"
    st.markdown(f'<div class="{cls}" style="border-left-color:{LABEL_BAR_COLOR[label]}">'
                f'<p>&ldquo;{esc(text)}&rdquo;</p>{meta_html}</div>', unsafe_allow_html=True)
