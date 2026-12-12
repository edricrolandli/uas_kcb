"""Warna, gaya, dan potongan tampilan yang dipakai kedua halaman.

Arah tampilan: tema gelap yang datar. Tanpa gradasi, tanpa bayangan berpendar, tanpa animasi
dekoratif. Kedalaman dibangun dari tiga lapis warna permukaan (halaman, kartu, panel dalam).
Kelas sentimen punya warna tetap (merah Negatif, abu Netral, hijau Positif) yang dipakai di
pita, grafik, kutipan, dan hasil cek, jadi warna selalu bermakna.

Skala yang dipakai di seluruh CSS supaya ukuran konsisten:
- Huruf: 13 (pil, label kecil), 15 (teks sekunder), 16 (teks utama), 20 (judul bagian),
  28 (kesimpulan, label hasil), 40 (judul halaman).
- Jarak: 4, 8, 12, 16, 24, 32, 48 px. Kartu dan hero memakai padding 32; jarak antar kartu 24.
- Sudut: 16 (kartu, hero), 12 (panel dalam, ubin), 8 (kontrol, tombol), penuh (pil).

Font: Plus Jakarta Sans (Tokotype), huruf buatan studio Indonesia untuk identitas kota Jakarta.
"""

import html

import streamlit as st

from src.classifier import Classifier, ModelUnavailable, load_classifier

APP_NAME = "Rekap Masukan Aslab IKLC"

# Palet. Angka dalam kurung adalah kontras terhadap SURFACE (#171C26).
PAGE = "#10141C"        # latar halaman
SURFACE = "#171C26"     # kartu dan hero
RAISED = "#1E2532"      # panel di dalam kartu: filter, ubin, kepala tabel, pil
LINE = "#2A3242"        # garis kartu dan baris tabel
TEXT = "#E6EAF2"        # teks utama (14,2:1)
MUTED = "#9AA4B5"       # teks sekunder (6,8:1)
NEG = "#F2677A"         # Negatif (5,7:1)
POS = "#3FC79A"         # Positif (8,0:1)
NEU_BAR = "#6B778A"     # Netral, hanya untuk bar
NEG_SOFT = "#3A1D26"    # latar panel hasil Negatif
POS_SOFT = "#16342C"
NEU_SOFT = "#232A37"
# Warna resmi IKLC untuk isi tombol (5,4:1 dengan teks putih) dan cincin fokus. Teks dan
# tautan biru di latar gelap memakai ACCENT_TEXT yang lebih terang (7,1:1).
ACCENT = "#0065D9"
ACCENT_HOVER = "#1673E0"
ACCENT_TEXT = "#6AAAF5"
ACCENT_SOFT = "#16263F"
ON_ACCENT = "#FFFFFF"
# Dipertahankan untuk kode yang masih mengimpor nama lama.
BG = PAPER = PAGE

LABEL_TEXT_COLOR = {"Negatif": NEG, "Netral": MUTED, "Positif": POS}
LABEL_BAR_COLOR = {"Negatif": NEG, "Netral": NEU_BAR, "Positif": POS}
LABEL_SOFT_COLOR = {"Negatif": NEG_SOFT, "Netral": NEU_SOFT, "Positif": POS_SOFT}
LABEL_HERO_COLOR = LABEL_BAR_COLOR

FONT = "Plus Jakarta Sans"
FONT_BODY = FONT_HEAD = FONT

MODEL_MISSING = ("Model belum ditemukan di folder `models/` dan belum bisa diunduh dari "
                 "Hugging Face. Periksa koneksi internet atau ikuti langkah unduh model di README, "
                 "lalu muat ulang halaman.")
INSET_MISSING = ("Kamus InSet belum bisa diunduh. Periksa koneksi internet, lalu muat ulang "
                 "halaman.")

MD = '[data-testid="stMarkdownContainer"]'  # menaikkan spesifisitas di atas gaya bawaan <p>

CSS = f"""
<style>
:root {{ --fs-xs: 13px; --fs-sm: 15px; --fs-md: 16px; --fs-lg: 20px; --fs-xl: 28px; --fs-2xl: 40px; }}

/* ================= Kerangka ================= */
[data-testid="stMainBlockContainer"] {{ max-width: 1120px; padding-top: 88px; padding-bottom: 96px; }}
[data-testid="stHeader"] {{ background: {PAGE}; border-bottom: 1px solid {LINE}; }}
h1, h2, h3 {{ font-family: "{FONT}", sans-serif; color: {TEXT}; }}
.stMainBlockContainer h1 {{ font-size: var(--fs-2xl); letter-spacing: -0.03em; line-height: 1.1; padding: 0; }}
/* Streamlit memberi wadah judul tinggi tetap dan margin bawah -16 px, sehingga judul besar
   menimpa teks di bawahnya. Jarak setelah judul diatur oleh gap wadah. */
[data-testid="stElementContainer"]:has(> [data-testid="stHeading"]) {{ height: auto !important; }}
[data-testid="stHeading"] {MD} {{ margin-bottom: 0 !important; }}
.st-key-hero [data-testid="stElementContainer"]:has(h1) {{ margin-bottom: 4px; }}
.stMainBlockContainer h2 {{ font-size: var(--fs-lg); letter-spacing: -0.01em; line-height: 1.3; padding: 0; }}
{MD} p, {MD} li {{ font-size: var(--fs-md); }}
{MD} .caption {{ color: {MUTED}; font-size: var(--fs-sm); line-height: 1.5; margin: 0 !important; max-width: 72ch; }}
/* Jarak antarelemen di wadah Streamlit 16 px; deskripsi ditarik naik 12 px supaya menempel
   4 px di bawah judulnya, dan isi bagian tetap berjarak 16 px di bawahnya. */
{MD} .section-desc {{ color: {MUTED}; font-size: var(--fs-sm); margin: -12px 0 0 0 !important; }}
.note {{ background: {ACCENT_SOFT}; border: 1px solid #24426B; border-radius: 12px;
         padding: 16px; margin: 0 0 24px 0; line-height: 1.5; font-size: var(--fs-md); color: {TEXT}; }}
.note strong {{ font-weight: 700; }}
.note code {{ color: {TEXT}; }}

/* Menu atas: halaman aktif ditandai pil dan huruf tebal. */
[data-testid="stTopNavLink"] {{ border-radius: 999px !important; padding: 4px 12px !important; }}
[data-testid="stTopNavLink"][aria-current="page"],
[data-testid="stSidebarNavLink"][aria-current="page"] {{
  background: {RAISED} !important; color: {TEXT} !important; font-weight: 700; }}

/* ================= Hero dan kartu ================= */
/* Hero dan kartu memakai bentuk yang sama: permukaan datar, garis tipis, tanpa bayangan. */
.st-key-hero, [class*="st-key-card_"] {{ background: {SURFACE}; border: 1px solid {LINE};
  border-radius: 16px; padding: 32px; margin-bottom: 24px; gap: 16px; }}
.st-key-hero {{ gap: 8px; }}
.brand {{ display: inline-flex; align-items: center; gap: 8px; font-size: var(--fs-xs);
          font-weight: 600; color: {MUTED}; margin: 0 0 8px 0; }}
.brand::before {{ content: ""; width: 12px; height: 12px; border-radius: 3px; background: {ACCENT}; }}
{MD} .hero-lead {{ font-size: var(--fs-md); line-height: 1.6; max-width: 62ch; margin: 0 !important;
                   color: {MUTED}; }}
{MD} .file-line {{ font-size: var(--fs-sm); margin: 0 !important; color: {MUTED}; }}
.file-line strong {{ color: {TEXT}; font-weight: 600; word-break: break-all; }}

/* Kesimpulan semester di dalam hero */
.verdict {{ margin: 16px 0 0 0; padding-top: 24px; border-top: 1px solid {LINE}; }}
{MD} .verdict-text {{ font-weight: 700; font-size: var(--fs-xl) !important; line-height: 1.25 !important;
  letter-spacing: -0.02em; max-width: 30ch; margin: 0 0 24px 0 !important; color: {TEXT}; }}
.ribbon {{ display: flex; gap: 4px; height: 8px; margin: 0 0 16px 0; }}
.ribbon span {{ display: block; height: 100%; min-width: 4px; border-radius: 999px; }}
.tiles {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
.tile {{ background: {RAISED}; border-radius: 12px; padding: 16px; }}
.tile .t-label {{ display: flex; align-items: center; gap: 8px; font-size: var(--fs-sm);
                  font-weight: 600; color: {MUTED}; }}
.tile .t-label::before {{ content: ""; width: 8px; height: 8px; border-radius: 999px; background: var(--sw); }}
.tile .t-num {{ display: flex; align-items: baseline; gap: 8px; margin-top: 8px; }}
.tile .t-num b {{ font-size: var(--fs-xl); font-weight: 700; letter-spacing: -0.02em; color: {TEXT};
                  font-variant-numeric: tabular-nums; line-height: 1; }}
.tile .t-num span {{ font-size: var(--fs-sm); color: {MUTED}; }}
{MD} .hero-note {{ font-size: var(--fs-sm); margin: 16px 0 0 0 !important; color: {MUTED}; }}

/* ================= Tombol dan kontrol ================= */
/* Datar: hanya warna yang berubah saat disorot, tanpa bayangan atau gerakan. */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{
  min-height: 44px; padding: 0 16px; font-weight: 600; box-shadow: none !important; }}
.stButton button p, .stDownloadButton button p, .stFormSubmitButton button p {{ font-size: var(--fs-sm); }}
[data-testid^="stBaseButton-primary"] {{ background: {ACCENT}; border: 1px solid {ACCENT}; }}
[data-testid^="stBaseButton-primary"]:hover {{ background: {ACCENT_HOVER}; border-color: {ACCENT_HOVER}; }}
[data-testid^="stBaseButton-primary"], [data-testid^="stBaseButton-primary"] p {{ color: {ON_ACCENT}; }}
[data-testid^="stBaseButton-secondary"] {{ background: transparent; border: 1px solid #3A4458; color: {TEXT}; }}
[data-testid^="stBaseButton-secondary"]:hover {{ background: {RAISED}; border-color: #4A566D; color: {TEXT}; }}
a:focus-visible, button:focus-visible, [role="switch"]:focus-visible {{
  outline: 2px solid {ACCENT_TEXT} !important; outline-offset: 2px; }}
[data-baseweb="select"] > div:focus-within {{ border-color: {ACCENT_TEXT}; }}
[data-testid="stTextArea"] textarea {{ font-size: var(--fs-md); line-height: 1.6; }}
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
[data-testid="stFileUploaderDropzone"] {{ background: {PAGE}; border: 1px dashed #3A4458;
  border-radius: 12px; min-height: 120px; padding: 24px; }}
[data-testid="stFileUploaderDropzone"]:hover {{ border-color: {ACCENT_TEXT}; }}
/* Keterangan bawaan kotak unggah diganti lewat CSS karena Streamlit 1.67 belum menyediakan
   pengaturannya. Tulisan tombol "Upload" sengaja tidak diganti: CSS hanya mengubah tampilan,
   sehingga nama yang dibaca pembaca layar dan kontrol suara akan berbeda dari yang terlihat. */
[data-testid="stFileUploaderDropzoneInstructions"] span {{ font-size: 0; }}
[data-testid="stFileUploaderDropzoneInstructions"] span::after {{
  content: "Seret file CSV ke sini, maksimal 200 MB"; font-size: var(--fs-sm); color: {MUTED}; }}
.format-cols {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 16px 0; }}
.format-cols span {{ display: inline-flex; align-items: center; gap: 8px; padding: 4px 12px;
  border-radius: 999px; background: {RAISED}; font-size: var(--fs-xs); font-weight: 600; color: {TEXT}; }}
.format-cols span.req {{ background: {ACCENT_SOFT}; color: {ACCENT_TEXT}; box-shadow: inset 0 0 0 1px #24426B; }}
.format-cols span.req::after {{ content: "wajib"; font-weight: 400; color: {ACCENT_TEXT}; }}
.format-example {{ background: {RAISED}; border-radius: 12px; padding: 16px; font-size: var(--fs-sm);
                   color: {MUTED}; line-height: 1.5; margin: 0 0 16px 0; }}
.format-example b {{ color: {TEXT}; font-weight: 600; }}

/* ================= Pil ================= */
.pill {{ display: inline-flex; align-items: center; padding: 2px 8px; border-radius: 999px;
         background: {RAISED}; color: {MUTED}; font-size: var(--fs-xs); font-weight: 600;
         white-space: nowrap; line-height: 1.6; }}

/* ================= Kutipan ================= */
.quote {{ background: {SURFACE}; border: 1px solid {LINE}; border-left: 3px solid var(--ink);
          border-radius: 12px; padding: 24px; margin: 0 0 16px 0; }}
{MD} .quote p.q {{ font-size: var(--fs-md); line-height: 1.6; margin: 0 0 16px 0 !important; color: {TEXT}; }}
.quote .meta {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 0; }}
.quote.clamp p.q {{ display: -webkit-box; -webkit-line-clamp: 5; line-clamp: 5;
  -webkit-box-orient: vertical; overflow: hidden; }}
/* Kutipan di Ringkasan sama tinggi dalam satu baris. */
[data-testid="stColumn"]:has(> [data-testid="stVerticalBlock"] .quote) > [data-testid="stVerticalBlock"],
[data-testid="stColumn"]:has(.quote) [data-testid="stElementContainer"],
[data-testid="stColumn"]:has(.quote) [data-testid="stMarkdown"],
[data-testid="stColumn"]:has(.quote) [data-testid="stMarkdown"] > div,
[data-testid="stColumn"]:has(.quote) [data-testid="stMarkdownContainer"] {{ height: 100%; }}
[data-testid="stColumn"]:has(.quote) .quote.clamp {{ height: 100%; box-sizing: border-box; margin: 0; }}
[class*="st-key-card_"] .quote {{ background: {RAISED}; border-color: {RAISED}; border-left-color: var(--ink); }}

.legend {{ display: flex; flex-wrap: wrap; gap: 8px 24px; color: {MUTED}; font-size: var(--fs-xs);
           font-weight: 600; margin: 8px 0 0 0; }}
.legend span::before {{ content: ""; display: inline-block; width: 8px; height: 8px;
  margin-right: 8px; border-radius: 999px; background: var(--sw); vertical-align: 1px; }}

/* ================= Filter ================= */
.st-key-filters {{ background: {RAISED}; border-radius: 12px; padding: 16px 16px 8px 16px;
                   margin: 0 0 8px 0; }}
.st-key-filters [data-baseweb="select"] > div {{ background: {SURFACE}; }}

/* ================= Tabel komentar ================= */
/* Tanpa overflow pada pembungkus: overflow membuat header sticky menempel pada pembungkus,
   bukan pada halaman. Di bawah 640 px tabel berubah menjadi blok (lihat @media di bawah). */
.neg-table {{ width: 100%; border-collapse: separate; border-spacing: 0; }}
.neg-table th, .neg-table td {{ border: none; }}
.neg-table td.nowrap {{ white-space: nowrap; }}
.neg-table th {{ text-align: left; font-size: var(--fs-xs); font-weight: 600; color: {MUTED};
                 padding: 12px; position: sticky; top: 60px; background: {RAISED}; z-index: 1; }}
.neg-table th:first-child {{ border-radius: 8px 0 0 8px; }}
.neg-table th:last-child {{ border-radius: 0 8px 8px 0; }}
.neg-table td {{ padding: 16px 12px; vertical-align: top; border-bottom: 1px solid {LINE};
                 color: {MUTED}; font-size: var(--fs-sm); }}
.neg-table tr:last-child td {{ border-bottom: none; }}
.neg-table td.text {{ width: 46%; color: {TEXT}; font-size: var(--fs-md); line-height: 1.5; }}
.neg-table .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.conf {{ display: inline-flex; align-items: center; gap: 8px; font-weight: 600; color: {TEXT}; }}
.conf i {{ display: block; width: 48px; height: 4px; border-radius: 999px; background: {LINE};
           position: relative; overflow: hidden; }}
.conf i::after {{ content: ""; position: absolute; inset: 0 auto 0 0; width: var(--w);
                  background: {NEG}; border-radius: 999px; }}
.flag-pill {{ display: inline-flex; padding: 2px 8px; border-radius: 999px; background: {ACCENT_SOFT};
              color: {ACCENT_TEXT}; font-size: var(--fs-xs); font-weight: 600; white-space: nowrap; }}

/* ================= Cek komentar ================= */
.result-empty {{ display: grid; place-items: center; text-align: center; min-height: 240px;
  border: 1px dashed #3A4458; border-radius: 12px; padding: 24px; color: {MUTED};
  font-size: var(--fs-sm); line-height: 1.5; }}
.result-empty b {{ display: block; color: {TEXT}; font-size: var(--fs-md); font-weight: 600; margin-bottom: 4px; }}
.result-head {{ border-radius: 12px; padding: 16px; margin: 0 0 16px 0; background: var(--soft); }}
{MD} .result-kicker {{ font-size: var(--fs-sm); font-weight: 600; margin: 0 0 4px 0 !important; color: {MUTED}; }}
.result-label {{ font-size: var(--fs-xl); font-weight: 700; letter-spacing: -0.02em; line-height: 1.2; }}
.prob-row {{ display: grid; grid-template-columns: 72px 1fr 48px; align-items: center;
             gap: 12px; margin: 0 0 12px 0; font-size: var(--fs-sm); }}
.prob-track {{ background: {LINE}; height: 8px; border-radius: 999px; overflow: hidden; }}
.prob-fill {{ height: 100%; border-radius: 999px; }}
.prob-pct {{ text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; }}
.prob-row.top span:first-child {{ font-weight: 700; color: {TEXT}; }}

@media (max-width: 640px) {{
  :root {{ --fs-xl: 24px; --fs-2xl: 32px; }}
  [data-testid="stMainBlockContainer"] {{ padding-top: 72px; }}
  .st-key-hero, [class*="st-key-card_"] {{ padding: 24px 16px; }}
  .tiles {{ grid-template-columns: 1fr; gap: 8px; }}
  .tile {{ display: flex; justify-content: space-between; align-items: center; padding: 12px 16px; }}
  .tile .t-num {{ margin: 0; }}
  /* Area sentuh centang dan saklar minimal 44 px; bawaannya hanya 21 px. */
  [data-testid="stCheckbox"] label {{ min-height: 44px; align-items: center; }}
  /* Setiap baris tabel menjadi blok: komentar dulu, lalu konteks sebagai pil. */
  .neg-table thead {{ display: none; }}
  .neg-table tr {{ display: block; padding: 16px 0; border-bottom: 1px solid {LINE}; }}
  .neg-table tr:last-child {{ border-bottom: none; }}
  .neg-table td {{ display: inline-block; padding: 0; border: none; margin: 0 8px 8px 0;
                   white-space: normal; }}
  .neg-table td.text {{ display: block; width: auto; margin: 0 0 8px 0; }}
  .neg-table td[data-label]::before {{ content: attr(data-label) " "; }}
  .neg-table td.flag:empty {{ display: none; }}
}}
</style>
"""


def setup_page() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title: str, lead_text: str = ""):
    """Membuka hero bergradasi dan mengembalikan wadahnya, supaya isi lain (baris file,
    kesimpulan) bisa ditambahkan belakangan setelah dihitung."""
    box = st.container(key="hero")
    with box:
        st.markdown(f'<span class="brand">{APP_NAME}</span>', unsafe_allow_html=True)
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


def quote(text: str, meta: list[str] | tuple = (), label: str = "Negatif",
          clamp: bool = False) -> None:
    """Kartu kutipan. Ikon tanda kutip memakai warna kelas komentar, jadi bermakna.

    meta adalah daftar konteks (praktikum, lab, aslab), ditampilkan sebagai pil. clamp memotong
    kutipan di lima baris; dipakai di Ringkasan karena teks lengkapnya ada di tabel."""
    parts = "".join(pill(m) for m in meta if m)
    meta_html = f'<div class="meta">{parts}</div>' if parts else ""
    cls = "quote clamp" if clamp else "quote"
    st.markdown(f'<div class="{cls}" style="--soft:{LABEL_SOFT_COLOR[label]};'
                f'--ink:{LABEL_TEXT_COLOR[label]}"><p class="q">{esc(text)}</p>{meta_html}</div>',
                unsafe_allow_html=True)
