"""Warna, gaya, dan potongan tampilan yang dipakai kedua halaman.

Arah tampilan: tema gelap yang tenang dan presisi. Semua token mengikuti Tailwind CSS
(palet slate, skala jarak 4 px, skala huruf text-xs sampai text-3xl). Dekorasi dibuang:
tanpa gradasi, tanpa glow, tanpa pil di sekitar teks statis, tanpa garis warna hiasan.
Warna hanya dipakai untuk data (kelas sentimen) dan satu aksen (biru IKLC pada tombol utama).

Skala yang dipakai:
- Huruf: 12 (kepala tabel), 14 (teks sekunder), 16 (teks utama), 20 (judul kartu),
  30 (judul halaman, angka ringkasan, label hasil). Setara text-xs/sm/base/xl/3xl.
- Jarak: 8, 16, 24, 32 px (gap-2/4/6/8). Kartu p-6, jarak antarkartu gap-6.
- Sudut: 8 px untuk kartu (rounded-lg), 6 px untuk tombol dan input (rounded-md).

Font: Libre Baskerville, serif klasik. Font ini hanya punya ketebalan 400 dan 700, jadi CSS
hanya memakai dua ketebalan itu. Teks serif diberi jarak baris sedikit lebih longgar.
"""

import html

import streamlit as st

from src.classifier import Classifier, ModelUnavailable, load_classifier

APP_NAME = "Rekap Masukan Aslab IKLC"

# Palet Tailwind slate. Angka dalam kurung adalah kontras terhadap SURFACE (slate-800).
PAGE = "#000000"        # hitam pekat, latar halaman
SURFACE = "#1E293B"     # slate-800, kartu
RAISED = "#273449"      # slate-700/50 di atas slate-800: panel filter, kepala tabel, kutipan
LINE = "#334155"        # slate-700, garis kartu dan baris tabel
TEXT = "#F1F5F9"        # slate-100 (13,4:1)
MUTED = "#94A3B8"       # slate-400 (5,7:1; 4,9:1 di RAISED)
NEG = "#FB7185"         # rose-400 (5,4:1)
POS = "#34D399"         # emerald-400 (7,6:1)
NEU_BAR = "#64748B"     # slate-500, Netral, hanya untuk bar
# Warna resmi IKLC untuk tombol utama (5,4:1 dengan teks putih). Teks biru memakai blue-300.
ACCENT = "#0065D9"
ACCENT_HOVER = "#1D74E0"
ACCENT_TEXT = "#93C5FD"
ON_ACCENT = "#FFFFFF"
# Dipertahankan untuk kode yang masih mengimpor nama lama.
BG = PAPER = PAGE
NEG_SOFT = POS_SOFT = NEU_SOFT = RAISED

LABEL_TEXT_COLOR = {"Negatif": NEG, "Netral": MUTED, "Positif": POS}
LABEL_BAR_COLOR = {"Negatif": NEG, "Netral": NEU_BAR, "Positif": POS}
LABEL_SOFT_COLOR = {lab: RAISED for lab in LABEL_TEXT_COLOR}
LABEL_HERO_COLOR = LABEL_BAR_COLOR

FONT = "Libre Baskerville"
FONT_BODY = FONT_HEAD = FONT

MODEL_MISSING = ("Model belum ditemukan di folder `models/` dan belum bisa diunduh dari "
                 "Hugging Face. Periksa koneksi internet atau ikuti langkah unduh model di README, "
                 "lalu muat ulang halaman.")
INSET_MISSING = ("Kamus InSet belum bisa diunduh. Periksa koneksi internet, lalu muat ulang "
                 "halaman.")

MD = '[data-testid="stMarkdownContainer"]'  # menaikkan spesifisitas di atas gaya bawaan <p>

CSS = f"""
<style>
:root {{ --fs-xs: 12px; --fs-sm: 14px; --fs-base: 16px; --fs-xl: 20px; --fs-3xl: 30px; }}

/* ================= Kerangka ================= */
/* Ruang bawah 144 px supaya isi terakhir tidak tertutup navigasi melayang. */
[data-testid="stMainBlockContainer"] {{ max-width: 1120px; padding-top: 72px; padding-bottom: 144px; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stApp"], [data-testid="stMain"] {{ background: {PAGE}; }}
h1, h2, h3 {{ font-family: "{FONT}", serif; color: {TEXT}; }}
.stMainBlockContainer h1 {{ font-size: var(--fs-3xl); font-weight: 700; letter-spacing: -0.01em;
  line-height: 1.2; padding: 0; }}
.stMainBlockContainer h2 {{ font-size: var(--fs-xl); font-weight: 700; letter-spacing: 0;
  line-height: 1.4; padding: 0; }}
/* Streamlit memberi wadah judul tinggi tetap dan margin bawah -16 px, sehingga judul besar
   menimpa teks di bawahnya. Jarak setelah judul diatur oleh gap wadah. */
[data-testid="stElementContainer"]:has(> [data-testid="stHeading"]) {{ height: auto !important; }}
/* Streamlit juga memberi setiap blok markdown margin bawah -16 px, sehingga wadahnya lebih
   pendek dari isinya dan jarak antarblok tidak rata. Jarak sepenuhnya diatur oleh gap wadah. */
{MD} {{ margin-bottom: 0 !important; }}
{MD} p, {MD} li {{ font-size: var(--fs-base); }}
{MD} .caption {{ color: {MUTED}; font-size: var(--fs-sm); line-height: 1.5; margin: 0 !important; max-width: 72ch; }}
/* Jarak antarelemen di wadah Streamlit 16 px; deskripsi ditarik naik 12 px supaya menempel
   4 px di bawah judulnya, dan isi bagian tetap berjarak 16 px di bawahnya. */
{MD} .section-desc {{ color: {MUTED}; font-size: var(--fs-sm); margin: -12px 0 0 0 !important; }}
.note {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 8px; padding: 16px;
         margin: 0 0 24px 0; line-height: 1.5; font-size: var(--fs-base); color: {TEXT}; }}
.note strong {{ font-weight: 700; }}
.note code {{ color: {TEXT}; }}

/* ================= Navigasi melayang ================= */
/* Bilah horizontal di tengah bawah dengan efek kaca: latar tembus pandang yang diburamkan,
   garis tepi 1 px yang tetap terlihat di atas isi apa pun, dan kilau tipis di tepi atas.
   Peramban tanpa backdrop-filter mendapat latar solid (lihat @supports di bawah). */
.st-key-floatnav {{ position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%);
  z-index: 999990; width: max-content !important; max-width: calc(100vw - 32px);
  flex-wrap: nowrap; padding: 6px; gap: 4px; border-radius: 999px;
  background: rgba(30,41,59,.55);
  -webkit-backdrop-filter: blur(20px) saturate(180%); backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid rgba(148,163,184,.45);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.16), inset 0 -1px 0 rgba(0,0,0,.25),
              0 12px 32px -12px rgba(0,0,0,.7); }}
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {{
  .st-key-floatnav {{ background: {SURFACE}; }} }}
.st-key-floatnav [data-testid="stElementContainer"] {{ width: auto !important; }}
.st-key-floatnav [data-testid="stPageLink"] a {{ display: flex; align-items: center; min-height: 40px;
  padding: 0 18px; border-radius: 999px; background: transparent; white-space: nowrap;
  transition: background-color .15s ease-out; }}
.st-key-floatnav [data-testid="stPageLink"] a p, .st-key-floatnav [data-testid="stPageLink"] a span {{
  font-size: var(--fs-sm); font-weight: 400; color: {MUTED}; }}
.st-key-floatnav [data-testid="stPageLink"] a:hover {{ background: rgba(255,255,255,.06); }}
.st-key-floatnav [data-testid="stPageLink"] a:hover p {{ color: {TEXT}; }}
/* Gaya halaman aktif ditambahkan setup_page() sesuai urutan halaman di bilah, karena
   st.page_link tidak menandai tautan halaman yang sedang dibuka. */

/* ================= Kepala halaman ================= */
/* Kepala halaman langsung di atas latar, tanpa kotak. */
.st-key-hero {{ padding: 0; gap: 8px; margin-bottom: 16px; }}
{MD} .app-name {{ font-size: var(--fs-sm); font-weight: 400; color: {MUTED}; margin: 0 !important; }}
{MD} .hero-lead {{ font-size: var(--fs-base); line-height: 1.7; max-width: 62ch; margin: 0 !important;
                   color: {MUTED}; }}
{MD} .file-line {{ font-size: var(--fs-sm); margin: 0 !important; color: {MUTED}; }}
.file-line strong {{ color: {TEXT}; font-weight: 700; word-break: break-all; }}

/* ================= Kartu ================= */
[class*="st-key-card_"] {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 8px;
  padding: 24px; margin-bottom: 8px; gap: 16px;
  box-shadow: 0 1px 2px 0 rgba(0,0,0,.25); }}

/* Ringkasan semester: judul kartu menyatakan temuannya, lalu bar dan tiga angka. */
.stack {{ display: flex; gap: 2px; height: 8px; border-radius: 4px; overflow: hidden; margin: 0 0 24px 0; }}
.stack span {{ display: block; height: 100%; min-width: 2px; }}
.stats {{ display: grid; grid-template-columns: repeat(3, 1fr); }}
.stat {{ padding: 0 24px; border-left: 1px solid {LINE}; }}
.stat:first-child {{ padding-left: 0; border-left: none; }}
.stat .s-label {{ display: flex; align-items: center; gap: 8px; font-size: var(--fs-sm); color: {MUTED}; }}
.stat .s-label::before {{ content: ""; width: 8px; height: 8px; border-radius: 2px; background: var(--sw); }}
.stat .s-num {{ display: flex; align-items: baseline; gap: 8px; margin-top: 8px; }}
.stat .s-num b {{ font-size: var(--fs-3xl); font-weight: 700; letter-spacing: -0.01em; color: {TEXT};
                  font-variant-numeric: tabular-nums; line-height: 1; }}
.stat .s-num span {{ font-size: var(--fs-sm); color: {MUTED}; font-variant-numeric: tabular-nums; }}
{MD} .stats-note {{ font-size: var(--fs-sm); color: {MUTED}; margin: 16px 0 0 0 !important; }}

/* ================= Tombol dan kontrol ================= */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{
  min-height: 40px; padding: 0 16px; font-weight: 700; border-radius: 6px; box-shadow: none !important;
  transition: background-color .15s ease-out, border-color .15s ease-out; }}
.stButton button p, .stDownloadButton button p, .stFormSubmitButton button p {{ font-size: var(--fs-sm); }}
[data-testid^="stBaseButton-primary"] {{ background: {ACCENT}; border: 1px solid {ACCENT}; }}
[data-testid^="stBaseButton-primary"]:hover {{ background: {ACCENT_HOVER}; border-color: {ACCENT_HOVER}; }}
[data-testid^="stBaseButton-primary"], [data-testid^="stBaseButton-primary"] p {{ color: {ON_ACCENT}; }}
[data-testid^="stBaseButton-secondary"] {{ background: {SURFACE}; border: 1px solid #475569; color: {TEXT}; }}
[data-testid^="stBaseButton-secondary"]:hover {{ background: {RAISED}; border-color: #64748B; color: {TEXT}; }}
a:focus-visible, button:focus-visible, [role="switch"]:focus-visible {{
  outline: 2px solid {ACCENT_TEXT} !important; outline-offset: 2px; }}
[data-baseweb="select"] > div {{ border-radius: 6px; }}
[data-baseweb="select"] > div:focus-within {{ border-color: {ACCENT_TEXT}; }}
[data-testid="stTextArea"] textarea {{ font-size: var(--fs-base); line-height: 1.7; }}
[data-testid="stWidgetLabel"] p {{ font-size: var(--fs-sm); color: {MUTED}; }}
[data-testid="stCheckbox"] label p {{ font-size: var(--fs-sm); }}
[data-testid="stCheckbox"] label:has(input:focus-visible) {{
  outline: 2px solid {ACCENT_TEXT}; outline-offset: 2px; border-radius: 4px; }}
/* Petunjuk bawaan "Press Ctrl+Enter to submit form" berbahasa Inggris. */
[data-testid="InputInstructions"] {{ display: none; }}
/* Bilah alat grafik bawaan (Show data, Download as PNG, ...) berbahasa Inggris dan tidak
   dibutuhkan BPH; tanpa ini juga ada empat langkah Tab tambahan sebelum filter. */
[data-testid="stElementToolbar"] {{ display: none; }}

/* ================= Unggah ================= */
/* Isi kotak unggah disusun di tengah: keterangan di atas, tombol Upload di bawahnya. */
[data-testid="stFileUploaderDropzone"] {{ background: {PAGE}; border: 1px dashed #475569;
  border-radius: 8px; min-height: 144px; padding: 24px; flex-direction: column;
  align-items: center; justify-content: center; gap: 16px; text-align: center;
  transition: border-color .15s ease-out; }}
[data-testid="stFileUploaderDropzone"]:hover {{ border-color: {ACCENT_TEXT}; }}
[data-testid="stFileUploaderDropzoneInstructions"] {{ order: -1; justify-content: center; margin: 0;
  width: 100%; }}
[data-testid="stFileUploaderDropzoneInstructions"] * {{ white-space: normal; overflow: visible;
  text-overflow: clip; max-width: 100%; }}
[data-testid="stFileUploaderDropzone"] > span {{ display: flex; justify-content: center; }}
[data-testid="stFileUploaderDropzone"] button, [data-testid="stFileUploaderDropzone"] button p {{
  font-size: var(--fs-sm); font-weight: 700; }}
/* Keterangan bawaan kotak unggah diganti lewat CSS karena Streamlit 1.67 belum menyediakan
   pengaturannya. Tulisan tombol "Upload" sengaja tidak diganti: CSS hanya mengubah tampilan,
   sehingga nama yang dibaca pembaca layar dan kontrol suara akan berbeda dari yang terlihat. */
[data-testid="stFileUploaderDropzoneInstructions"] span {{ font-size: 0; }}
[data-testid="stFileUploaderDropzoneInstructions"] span::after {{
  content: "Seret file CSV ke sini, maksimal 200\\00a0MB"; font-size: var(--fs-sm); color: {MUTED};
  display: block; text-align: center; }}
[data-testid="stFileUploaderDropzoneInstructions"] span, [data-testid="stFileUploaderDropzoneInstructions"] > div {{
  width: 100%; text-align: center; align-items: center; }}

/* Tabel kolom yang dibaca */
.cols-table {{ width: 100%; border-collapse: collapse; font-size: var(--fs-sm); margin: 0; }}
.cols-table th, .cols-table td {{ border: none; }}
.cols-table th {{ text-align: left; font-size: var(--fs-xs); font-weight: 700; color: {MUTED};
                  padding: 0 0 8px 0; border-bottom: 1px solid {LINE}; }}
.cols-table td {{ padding: 12px 0; border-bottom: 1px solid {LINE}; color: {MUTED}; vertical-align: top; }}
.cols-table tr:last-child td {{ border-bottom: none; }}
.cols-table td:first-child {{ color: {TEXT}; font-weight: 700; padding-right: 16px; white-space: nowrap; }}

/* ================= Kritik teratas ================= */
.quote-list {{ display: flex; flex-direction: column; }}
.quote {{ padding: 16px 0; border-top: 1px solid {LINE}; }}
.quote:first-child {{ padding-top: 0; border-top: none; }}
.quote:last-child {{ padding-bottom: 0; }}
{MD} .quote p.q {{ font-size: var(--fs-base); line-height: 1.7; margin: 0 0 8px 0 !important; color: {TEXT}; }}
.quote .meta {{ display: flex; flex-wrap: wrap; gap: 4px 16px; font-size: var(--fs-sm); color: {MUTED}; }}
.quote.clamp p.q {{ display: -webkit-box; -webkit-line-clamp: 3; line-clamp: 3;
  -webkit-box-orient: vertical; overflow: hidden; }}
/* Kutipan tunggal di halaman Cek komentar */
.quote.single {{ background: {RAISED}; border: none; border-radius: 6px; padding: 16px; }}

.legend {{ display: flex; flex-wrap: wrap; gap: 8px 24px; color: {MUTED}; font-size: var(--fs-sm); margin: 0; }}
.legend span::before {{ content: ""; display: inline-block; width: 8px; height: 8px;
  margin-right: 8px; border-radius: 2px; background: var(--sw); vertical-align: 1px; }}

/* ================= Filter ================= */
.st-key-filters {{ background: {RAISED}; border-radius: 6px; padding: 16px 16px 8px 16px; }}
.st-key-filters [data-baseweb="select"] > div {{ background: {SURFACE}; }}

/* ================= Tabel komentar ================= */
/* Tanpa overflow pada pembungkus: overflow membuat header sticky menempel pada pembungkus,
   bukan pada halaman. Di bawah 640 px tabel berubah menjadi blok (lihat @media di bawah). */
.neg-table {{ width: 100%; border-collapse: collapse; margin: 0; }}
.neg-table th, .neg-table td {{ border: none; }}
.neg-table td.nowrap {{ white-space: nowrap; }}
.neg-table th {{ text-align: left; font-size: var(--fs-xs); font-weight: 700; color: {MUTED};
                 padding: 8px 12px; position: sticky; top: 60px; background: {SURFACE}; z-index: 1;
                 border-bottom: 1px solid {LINE}; }}
.neg-table td {{ padding: 16px 12px; vertical-align: top; border-bottom: 1px solid {LINE};
                 color: {MUTED}; font-size: var(--fs-sm); }}
.neg-table tr:last-child td {{ border-bottom: none; }}
.neg-table td.text {{ width: 50%; color: {TEXT}; font-size: var(--fs-base); line-height: 1.5; }}
.neg-table th:first-child, .neg-table td:first-child {{ padding-left: 0; }}
.neg-table th:last-child, .neg-table td:last-child {{ padding-right: 0; }}
.neg-table .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.neg-table td.num {{ color: {TEXT}; }}
.neg-table .flag {{ color: {ACCENT_TEXT}; font-weight: 700; white-space: nowrap; }}

/* ================= Cek komentar ================= */
.result-empty {{ display: grid; place-items: center; text-align: center; min-height: 240px;
  border: 1px dashed #475569; border-radius: 8px; padding: 24px; color: {MUTED};
  font-size: var(--fs-sm); line-height: 1.5; }}
.result-empty b {{ display: block; color: {TEXT}; font-size: var(--fs-base); font-weight: 700; margin-bottom: 4px; }}
{MD} .result-kicker {{ font-size: var(--fs-sm); margin: 0 0 4px 0 !important; color: {MUTED}; }}
.result-head {{ margin: 0 0 16px 0; }}
.result-label {{ font-size: var(--fs-3xl); font-weight: 700; letter-spacing: -0.01em; line-height: 1.2; }}
.prob-row {{ display: grid; grid-template-columns: 72px 1fr 48px; align-items: center;
             gap: 16px; margin: 0 0 8px 0; font-size: var(--fs-sm); color: {MUTED}; }}
.prob-track {{ background: {RAISED}; height: 8px; border-radius: 4px; overflow: hidden; }}
.prob-fill {{ height: 100%; }}
.prob-pct {{ text-align: right; font-variant-numeric: tabular-nums; color: {TEXT}; }}
.prob-row.top span:first-child {{ font-weight: 700; color: {TEXT}; }}

@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; }} }}

@media (max-width: 640px) {{
  :root {{ --fs-3xl: 26px; }}
  [data-testid="stMainBlockContainer"] {{ padding-top: 56px; }}
  .st-key-floatnav {{ bottom: 16px; }}
  .st-key-floatnav [data-testid="stPageLink"] a {{ padding: 0 14px; }}
  [class*="st-key-card_"] {{ padding: 16px; }}
  .stats {{ grid-template-columns: 1fr; }}
  .stat {{ display: flex; justify-content: space-between; align-items: center; padding: 12px 0;
           border-left: none; border-top: 1px solid {LINE}; }}
  .stat:first-child {{ border-top: none; padding-top: 0; }}
  .stat .s-num {{ margin: 0; }}
  /* Area sentuh centang dan saklar minimal 44 px; bawaannya hanya 21 px. */
  [data-testid="stCheckbox"] label {{ min-height: 44px; align-items: center; }}
  /* Setiap baris tabel menjadi blok: komentar dulu, lalu konteks dalam satu baris kecil. */
  .neg-table thead {{ display: none; }}
  .neg-table tr {{ display: block; padding: 16px 0; border-bottom: 1px solid {LINE}; }}
  .neg-table tr:last-child {{ border-bottom: none; }}
  .neg-table td {{ display: inline-block; padding: 0 !important; border: none; margin: 0 16px 4px 0;
                   white-space: normal; color: {MUTED}; }}
  .neg-table td.text {{ display: block; width: auto; margin: 0 0 8px 0; color: {TEXT}; }}
  .neg-table td[data-label]::before {{ content: attr(data-label) " "; }}
  .neg-table td.flag:empty {{ display: none; }}
}}
</style>
"""


def setup_page(nav_index: int = 1) -> None:
    """nav_index adalah urutan halaman ini di bilah navigasi (1 = Ringkasan, 2 = Cek komentar)."""
    active = (f'.st-key-floatnav > div:nth-child({nav_index}) a {{ background: rgba(255,255,255,.12);'
              f' box-shadow: inset 0 1px 0 rgba(255,255,255,.12); }}'
              f'.st-key-floatnav > div:nth-child({nav_index}) a p {{ color: {TEXT}; font-weight: 700; }}')
    st.markdown(CSS.replace("</style>", active + "</style>"), unsafe_allow_html=True)


def hero(title: str, lead_text: str = ""):
    """Kepala halaman tanpa kotak. Mengembalikan wadahnya supaya baris file bisa ditambahkan."""
    box = st.container(key="hero")
    with box:
        st.markdown(f'<p class="app-name">{APP_NAME}</p>', unsafe_allow_html=True)
        st.title(title, anchor=False)
        if lead_text:
            st.markdown(f'<p class="hero-lead">{lead_text}</p>', unsafe_allow_html=True)
    return box


def card(key: str):
    """Kartu putih. key harus unik di satu halaman."""
    return st.container(key=f"card_{key}")


def section(title: str, desc: str = "") -> None:
    st.header(title, anchor=False)
    if desc:
        st.markdown(f'<p class="section-desc">{desc}</p>', unsafe_allow_html=True)


def lead(text: str) -> None:
    st.markdown(f'<p class="caption">{text}</p>', unsafe_allow_html=True)


def esc(text) -> str:
    """Spasi dan baris baru dirapatkan: baris kosong akan memutus blok HTML di markdown."""
    return html.escape(" ".join(str(text).split()))


def pill(text: str) -> str:
    return f'<span class="pill">{esc(text)}</span>'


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


def quote_html(text: str, meta: list[str] | tuple = (), clamp: bool = False,
               extra: str = "") -> str:
    """Satu kutipan: teks komentar, lalu konteksnya (praktikum, lab, aslab) sebagai teks biasa."""
    parts = "".join(f"<span>{esc(m)}</span>" for m in meta if m)
    meta_html = f'<div class="meta">{parts}</div>' if parts else ""
    cls = " ".join(c for c in ("quote", "clamp" if clamp else "", extra) if c)
    return f'<div class="{cls}"><p class="q">{esc(text)}</p>{meta_html}</div>'


def quote(text: str, meta: list[str] | tuple = (), label: str = "Negatif",
          clamp: bool = False) -> None:
    """Kutipan tunggal dalam panel (dipakai di halaman Cek komentar)."""
    st.markdown(quote_html(text, meta, clamp, extra="single"), unsafe_allow_html=True)
