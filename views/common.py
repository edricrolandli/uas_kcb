"""Warna, gaya, dan potongan tampilan yang dipakai kedua halaman.

Konsep tampilan: lembar rekap. Latar kertas terang yang dingin, struktur memakai biru IKLC, dan
kritik ditandai merah seperti coretan pena pemeriksa. Satu-satunya elemen yang mencolok adalah
kesimpulan semester di atas halaman Ringkasan (kalimat besar dan pita proporsi); sisanya tenang.
"""

import html

import streamlit as st

from src.classifier import Classifier, ModelUnavailable, load_classifier

APP_NAME = "Rekap Masukan Aslab IKLC"

# Palet. Kontras dihitung terhadap PAPER (#F3F5F9) dan SURFACE (#FFFFFF).
PAPER = "#F3F5F9"     # latar halaman
SURFACE = "#FFFFFF"   # kutipan, tabel, kotak unggah
SUNKEN = "#E8ECF2"    # panel filter, jalur bar, kepala tabel
LINE = "#D5DBE4"      # garis pemisah
TEXT = "#162033"      # tinta utama (15,9:1 di kertas)
MUTED = "#535E6F"     # teks sekunder (6,1:1 di kertas)
NEG = "#BF2A30"       # kritik, warna pena pemeriksa (5,9:1 di putih)
POS = "#1D7660"       # positif (5,6:1 di putih)
NEU_BAR = "#A4ADBA"   # netral, hanya untuk bar (bukan teks)
# Warna resmi IKLC. Di latar terang kontrasnya 5,4:1 dengan putih, jadi bisa untuk teks,
# cincin fokus, dan isi tombol bertulisan putih.
ACCENT = "#0065D9"
ACCENT_TEXT = "#0057BD"  # tautan dan teks biru kecil (6,5:1 di kertas)
ON_ACCENT = "#FFFFFF"
# Dipertahankan untuk kode lama yang masih mengimpor nama ini.
BG = PAPER

LABEL_TEXT_COLOR = {"Negatif": NEG, "Netral": MUTED, "Positif": POS}
LABEL_BAR_COLOR = {"Negatif": NEG, "Netral": NEU_BAR, "Positif": POS}

FONT_BODY = "Atkinson Hyperlegible Next"
FONT_HEAD = "Bricolage Grotesque"

MODEL_MISSING = ("Model belum ditemukan di folder `models/` dan belum bisa diunduh dari "
                 "Hugging Face. Periksa koneksi internet atau ikuti langkah unduh model di README, "
                 "lalu muat ulang halaman.")
INSET_MISSING = ("Kamus InSet belum bisa diunduh. Periksa koneksi internet, lalu muat ulang "
                 "halaman.")

CSS = f"""
<style>
/* ---------- Kerangka halaman ---------- */
[data-testid="stMainBlockContainer"] {{ max-width: 1080px; padding-top: 72px; padding-bottom: 96px; }}
[data-testid="stHeader"] {{ background: {PAPER}; border-bottom: 1px solid {LINE}; }}
h1, h2, h3 {{ font-family: "{FONT_HEAD}", sans-serif; color: {TEXT}; }}
.stMainBlockContainer h1 {{ letter-spacing: -0.025em; line-height: 1.08; padding: 0; }}
.stMainBlockContainer h2 {{ letter-spacing: -0.015em; padding: 0; }}
/* Setiap bagian dibuka garis tipis: garis ini menandai awal bagian baru, bukan hiasan. */
.section-rule {{ border-top: 1px solid {LINE}; margin: 56px 0 4px 0; }}
[data-testid="stMarkdownContainer"] .section-caption {{ margin: 6px 0 20px 0 !important; }}

/* Penanda aplikasi: kotak biru kecil memakai warna resmi IKLC. */
.brand {{ display: flex; align-items: center; gap: 10px; margin: 0 0 20px 0;
          font-weight: 700; font-size: 15px; color: {TEXT}; }}
.brand::before {{ content: ""; width: 14px; height: 14px; background: {ACCENT};
                  border-radius: 2px; flex: none; }}
[data-testid="stMarkdownContainer"] .lead {{ color: {MUTED}; font-size: 18px; line-height: 1.55;
         max-width: 62ch; margin: 12px 0 36px 0; }}
.caption {{ color: {MUTED}; font-size: 14px; line-height: 1.5; margin: 4px 0; max-width: 72ch; }}
.note {{ background: {SURFACE}; border-left: 3px solid {ACCENT}; border-radius: 0 4px 4px 0;
         padding: 14px 18px; margin: 8px 0 20px 0; max-width: 72ch; line-height: 1.55; }}
.note strong {{ font-weight: 700; }}

/* ---------- Tombol dan kontrol ---------- */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{
  min-height: 44px; padding: 0 20px; font-weight: 700; }}
[data-testid^="stBaseButton-secondary"] {{ background: {SURFACE}; border-color: #AEB7C4; }}
[data-testid^="stBaseButton-secondary"]:hover {{ border-color: {ACCENT}; color: {ACCENT_TEXT}; }}
[data-testid^="stBaseButton-primary"], [data-testid^="stBaseButton-primary"] p {{ color: {ON_ACCENT}; }}
a:focus-visible, button:focus-visible, [role="switch"]:focus-visible {{
  outline: 2px solid {ACCENT} !important; outline-offset: 2px; }}
[data-baseweb="select"] > div {{ background: {SURFACE}; }}
[data-baseweb="select"] > div:focus-within {{ box-shadow: 0 0 0 1px {ACCENT}; }}
[data-testid="stTextArea"] textarea {{ background: {SURFACE}; font-size: 17px; line-height: 1.55; }}
[data-testid="stCheckbox"] label:has(input:focus-visible) {{
  outline: 2px solid {ACCENT}; outline-offset: 2px; border-radius: 4px; }}
/* Petunjuk bawaan "Press Ctrl+Enter to submit form" berbahasa Inggris. */
[data-testid="InputInstructions"] {{ display: none; }}
/* Halaman aktif ditandai huruf tebal dan garis bawah biru, bukan latar abu. */
[data-testid="stTopNavLink"] {{ background: transparent !important; border-radius: 0; }}
[data-testid="stTopNavLink"][aria-current="page"],
[data-testid="stSidebarNavLink"][aria-current="page"] {{
  font-weight: 700; box-shadow: inset 0 -2px 0 {ACCENT}; }}
/* Bilah alat grafik bawaan (Show data, Download as PNG, ...) berbahasa Inggris dan tidak
   dibutuhkan BPH; tanpa ini juga ada empat langkah Tab tambahan sebelum filter. */
[data-testid="stElementToolbar"] {{ display: none; }}

/* ---------- Kotak unggah ---------- */
[data-testid="stFileUploaderDropzone"] {{ background: {SURFACE}; border: 1.5px dashed #9AA5B4;
  border-radius: 6px; min-height: 112px; padding: 24px; }}
[data-testid="stFileUploaderDropzone"]:hover {{ border-color: {ACCENT}; }}
/* Keterangan bawaan kotak unggah diganti lewat CSS karena Streamlit 1.67 belum menyediakan
   pengaturannya. Tulisan tombol "Upload" sengaja tidak diganti: CSS hanya mengubah tampilan,
   sehingga nama yang dibaca pembaca layar dan kontrol suara akan berbeda dari yang terlihat. */
[data-testid="stFileUploaderDropzoneInstructions"] span {{ font-size: 0; }}
[data-testid="stFileUploaderDropzoneInstructions"] span::after {{
  content: "Seret file CSV ke sini, maksimal 200 MB"; font-size: 15px; color: {MUTED}; }}
.format-head {{ font-family: "{FONT_HEAD}", sans-serif; font-weight: 600; font-size: 18px;
                margin: 0 0 12px 0; }}
.format-table {{ width: 100%; border-collapse: collapse; font-size: 14px; background: {SURFACE};
                 margin: 0 0 12px 0; }}
.format-table th, .format-table td {{ border: 1px solid {LINE}; padding: 8px 10px;
                                      text-align: left; vertical-align: top; }}
.format-table th {{ background: {SUNKEN}; font-weight: 700; }}
.format-table th.req {{ background: {ACCENT}; color: {ON_ACCENT}; border-color: {ACCENT}; }}
.format-table td {{ color: {MUTED}; }}
.format-table td:not(:last-child), .format-table th:not(:last-child) {{ white-space: nowrap; }}

/* ---------- Baris file ---------- */
.file-line {{ font-size: 15px; color: {MUTED}; margin: 0; }}
.file-line strong {{ color: {TEXT}; font-weight: 700; word-break: break-all; }}

/* ---------- Kesimpulan semester (elemen utama) ---------- */
.verdict {{ margin: 36px 0 8px 0; }}
[data-testid="stMarkdownContainer"] .verdict-text {{ font-family: "{FONT_HEAD}", sans-serif; font-weight: 600;
  font-size: 36px !important; line-height: 1.15 !important; letter-spacing: -0.02em;
  max-width: 24ch; margin: 0 0 24px 0 !important; }}
.ribbon {{ display: flex; gap: 3px; height: 18px; margin: 0 0 12px 0; }}
.ribbon span {{ display: block; height: 100%; min-width: 3px; }}
.ribbon span:first-child {{ border-radius: 3px 0 0 3px; }}
.ribbon span:last-child {{ border-radius: 0 3px 3px 0; }}
.ribbon-key {{ display: flex; flex-wrap: wrap; gap: 8px 28px; font-size: 15px; margin: 0; }}
.ribbon-key span {{ display: inline-flex; align-items: baseline; gap: 8px; }}
.ribbon-key span::before {{ content: ""; width: 10px; height: 10px; border-radius: 2px;
                            background: var(--sw); align-self: center; }}
.ribbon-key b {{ font-family: "{FONT_HEAD}", sans-serif; font-weight: 700;
                 font-variant-numeric: tabular-nums; }}

/* ---------- Kutipan ---------- */
.quote {{ background: {SURFACE}; border-left: 3px solid {NEG}; border-radius: 0 4px 4px 0;
          padding: 16px 20px; margin: 0 0 16px 0; }}
.quote p {{ font-size: 17px; line-height: 1.55; margin: 0 0 10px 0; }}
.quote .meta {{ display: flex; flex-wrap: wrap; gap: 4px 14px; color: {MUTED}; font-size: 14px;
                margin: 0; }}
.quote.clamp p:first-child {{ display: -webkit-box; -webkit-line-clamp: 5; line-clamp: 5;
  -webkit-box-orient: vertical; overflow: hidden; }}

.legend {{ display: flex; flex-wrap: wrap; gap: 8px 24px; color: {MUTED}; font-size: 14px;
           margin: 4px 0 0 0; }}
.legend span::before {{ content: ""; display: inline-block; width: 10px; height: 10px;
                        margin-right: 8px; border-radius: 2px; vertical-align: 0; background: var(--sw); }}

/* ---------- Panel filter ---------- */
.st-key-filters {{ background: {SUNKEN}; border-radius: 6px; padding: 16px 20px 8px 20px;
                   margin: 8px 0 20px 0; }}

/* ---------- Tabel komentar ---------- */
/* Tanpa overflow pada pembungkus: overflow membuat header sticky menempel pada pembungkus,
   bukan pada halaman. Di bawah 640 px tabel berubah menjadi blok (lihat @media di bawah). */
.neg-table {{ width: 100%; border-collapse: collapse; background: {SURFACE}; }}
.neg-table th, .neg-table td {{ border: none; }}
.neg-table td.nowrap {{ white-space: nowrap; }}
.neg-table th {{ text-align: left; font-size: 14px; font-weight: 700; color: {TEXT};
                 padding: 10px 12px; border-bottom: 1px solid #AEB7C4; position: sticky;
                 top: 60px; background: {SUNKEN}; z-index: 1; }}
.neg-table td {{ padding: 14px 12px; vertical-align: top; border-bottom: 1px solid {LINE};
                 color: {MUTED}; font-size: 15px; }}
.neg-table td.text {{ width: 50%; color: {TEXT}; font-size: 16px; line-height: 1.55; }}
.neg-table .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
/* Komentar yang modelnya ragu ditandai garis bawah bergelombang, seperti tanda pemeriksa. */
.neg-table .flag {{ font-weight: 700; white-space: nowrap; color: {ACCENT_TEXT};
                    text-decoration: underline wavy {ACCENT}; text-underline-offset: 4px; }}

/* ---------- Cek komentar ---------- */
.result-empty {{ border: 1.5px dashed #AEB7C4; border-radius: 6px; padding: 28px 24px;
                 color: {MUTED}; line-height: 1.55; margin-top: 28px; }}
.result-kicker {{ color: {MUTED}; font-size: 15px; margin: 0 0 2px 0; }}
[data-testid="stMarkdownContainer"] .result-label {{ font-family: "{FONT_HEAD}", sans-serif; font-size: 52px; font-weight: 700;
                 letter-spacing: -0.03em; line-height: 1; margin: 0 0 24px 0 !important; }}
.prob-row {{ display: grid; grid-template-columns: 76px 1fr 48px; align-items: center;
             gap: 14px; margin: 0 0 10px 0; font-size: 15px; }}
.prob-track {{ background: {SUNKEN}; height: 10px; border-radius: 2px; overflow: hidden; }}
.prob-fill {{ height: 100%; }}
.prob-pct {{ text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; }}
.prob-row.top span:first-child {{ font-weight: 700; }}

@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; }} }}

/* Di layar sempit setiap baris tabel menjadi blok: komentar dulu, lalu konteks dalam satu
   baris kecil. Tabel lebar yang digeser ke samping menyembunyikan aslab dan praktikum. */
@media (max-width: 640px) {{
  [data-testid="stMainBlockContainer"] {{ padding-top: 56px; }}
  [data-testid="stMarkdownContainer"] .verdict-text {{ font-size: 27px !important; }}
  [data-testid="stMarkdownContainer"] .result-label {{ font-size: 40px; }}
  .format-table td:not(:last-child), .format-table th:not(:last-child) {{ white-space: normal; }}
  .stMainBlockContainer h1 {{ font-size: 32px; }}
  /* Area sentuh centang dan saklar minimal 44 px; bawaannya hanya 21 px. */
  [data-testid="stCheckbox"] label {{ min-height: 44px; align-items: center; }}
  .neg-table thead {{ display: none; }}
  .neg-table tr {{ display: block; padding: 14px 12px; border-bottom: 1px solid {LINE}; }}
  .neg-table td {{ display: inline-block; padding: 0; border: none; margin-right: 12px;
                   font-size: 14px; white-space: normal; }}
  .neg-table td.text {{ display: block; width: auto; margin: 0 0 6px 0; font-size: 16px; }}
  .neg-table td[data-label]::before {{ content: attr(data-label) " "; }}
  .neg-table td.flag:empty {{ display: none; }}
}}
</style>
"""


def setup_page() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f'<p class="brand">{APP_NAME}</p>', unsafe_allow_html=True)


def section(title: str) -> None:
    """Judul bagian dengan garis pembuka di atasnya."""
    st.markdown('<div class="section-rule"></div>', unsafe_allow_html=True)
    st.header(title, anchor=False)


def lead(text: str) -> None:
    st.markdown(f'<p class="lead">{text}</p>', unsafe_allow_html=True)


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


def quote(text: str, meta: list[str] | tuple = (), label: str = "Negatif",
          clamp: bool = False) -> None:
    """Garis kiri memakai warna kelas komentar, jadi bermakna, bukan hiasan.

    meta adalah daftar konteks (praktikum, lab, aslab); setiap bagian ditulis terpisah dengan
    jarak, bukan disambung titik tengah. clamp memotong kutipan di lima baris; dipakai di
    Ringkasan karena teks lengkapnya ada di tabel di bawahnya."""
    parts = "".join(f"<span>{esc(m)}</span>" for m in meta if m)
    meta_html = f'<p class="meta">{parts}</p>' if parts else ""
    cls = "quote clamp" if clamp else "quote"
    st.markdown(f'<div class="{cls}" style="border-left-color:{LABEL_BAR_COLOR[label]}">'
                f'<p>&ldquo;{esc(text)}&rdquo;</p>{meta_html}</div>', unsafe_allow_html=True)
