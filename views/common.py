"""Warna, gaya, dan potongan tampilan yang dipakai kedua halaman.

Arah tampilan: web modern yang segar. Setiap halaman dibuka hero bergradasi biru IKLC dengan
pola titik halus; isi di bawahnya berupa kartu putih dengan bayangan lembut. Kelas sentimen
punya warna tetap (merah Negatif, abu Netral, hijau Positif) yang dipakai di pita, grafik,
kutipan, dan hasil cek, jadi warna selalu bermakna.

Font: Plus Jakarta Sans (Tokotype), huruf buatan studio Indonesia untuk identitas kota Jakarta.
"""

import html

import streamlit as st

from src.classifier import Classifier, ModelUnavailable, load_classifier

APP_NAME = "Rekap Masukan Aslab IKLC"

# Palet. Kontras teks dihitung terhadap SURFACE (#FFFFFF).
PAGE = "#F4F7FC"        # latar halaman
SURFACE = "#FFFFFF"     # kartu
SUNKEN = "#EEF3FA"      # jalur bar, kepala tabel, pil
LINE = "#E1E7F0"        # garis kartu dan baris tabel
TEXT = "#0F1B33"        # teks utama (17:1)
MUTED = "#55627A"       # teks sekunder (6,1:1)
NEG = "#D12F45"         # Negatif (4,9:1)
NEG_SOFT = "#FDECEF"
POS = "#0B7A5E"         # Positif (5,4:1)
POS_SOFT = "#E2F4EE"
NEU_BAR = "#97A3B6"     # Netral, hanya untuk bar
NEU_SOFT = "#EEF1F6"
# Warna resmi IKLC: 5,4:1 dengan teks putih, jadi aman untuk tombol, fokus, dan tautan.
ACCENT = "#0065D9"
ACCENT_TEXT = "#0057BD"
ACCENT_SOFT = "#E4EEFD"
ON_ACCENT = "#FFFFFF"
# Varian terang untuk dipakai di atas hero biru.
HERO_NEG, HERO_NEU, HERO_POS = "#FF8A99", "#C3CEE0", "#5BE0B5"
# Dipertahankan untuk kode yang masih mengimpor nama lama.
BG = PAPER = PAGE

LABEL_TEXT_COLOR = {"Negatif": NEG, "Netral": MUTED, "Positif": POS}
LABEL_BAR_COLOR = {"Negatif": NEG, "Netral": NEU_BAR, "Positif": POS}
LABEL_SOFT_COLOR = {"Negatif": NEG_SOFT, "Netral": NEU_SOFT, "Positif": POS_SOFT}
LABEL_HERO_COLOR = {"Negatif": HERO_NEG, "Netral": HERO_NEU, "Positif": HERO_POS}

FONT = "Plus Jakarta Sans"
FONT_BODY = FONT_HEAD = FONT

MODEL_MISSING = ("Model belum ditemukan di folder `models/` dan belum bisa diunduh dari "
                 "Hugging Face. Periksa koneksi internet atau ikuti langkah unduh model di README, "
                 "lalu muat ulang halaman.")
INSET_MISSING = ("Kamus InSet belum bisa diunduh. Periksa koneksi internet, lalu muat ulang "
                 "halaman.")

MD = '[data-testid="stMarkdownContainer"]'  # menaikkan spesifisitas di atas gaya bawaan <p>
SHADOW = "0 1px 2px rgba(15,27,51,.04), 0 12px 32px -16px rgba(15,40,90,.18)"

CSS = f"""
<style>
/* ================= Kerangka ================= */
[data-testid="stMainBlockContainer"] {{ max-width: 1120px; padding-top: 84px; padding-bottom: 96px; }}
[data-testid="stHeader"] {{ background: rgba(244,247,252,.82); backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px); border-bottom: 1px solid {LINE}; }}
h1, h2, h3 {{ font-family: "{FONT}", sans-serif; color: {TEXT}; }}
.stMainBlockContainer h1 {{ letter-spacing: -0.035em; line-height: 1.05; padding: 0; }}
.stMainBlockContainer h2 {{ letter-spacing: -0.02em; padding: 0; }}
{MD} .caption {{ color: {MUTED}; font-size: 14px; line-height: 1.55; margin: 4px 0; max-width: 72ch; }}
{MD} .section-desc {{ color: {MUTED}; font-size: 15px; margin: 2px 0 16px 0 !important; }}
.note {{ background: {ACCENT_SOFT}; border: 1px solid #C9DCFA; border-radius: 14px;
         padding: 14px 18px; margin: 8px 0 20px 0; line-height: 1.55; color: {TEXT}; }}
.note strong {{ font-weight: 700; }}

/* Menu atas: halaman aktif berupa pil biru muda. */
[data-testid="stTopNavLink"] {{ border-radius: 999px !important; padding: 6px 14px !important; }}
[data-testid="stTopNavLink"][aria-current="page"],
[data-testid="stSidebarNavLink"][aria-current="page"] {{
  background: {ACCENT_SOFT} !important; color: {ACCENT_TEXT} !important; font-weight: 700; }}

/* ================= Hero ================= */
.st-key-hero {{
  position: relative; overflow: hidden; border-radius: 28px; padding: 40px 44px 36px 44px;
  color: #fff;
  background:
    radial-gradient(circle at 1px 1px, rgba(255,255,255,.16) 1px, transparent 0) 0 0 / 22px 22px,
    radial-gradient(120% 140% at 100% 0%, #3D9BFF 0%, rgba(61,155,255,0) 55%),
    linear-gradient(135deg, #0A2F78 0%, #0057C2 48%, #0065D9 100%);
  box-shadow: 0 30px 60px -30px rgba(0,70,170,.55); margin-bottom: 28px; }}
.st-key-hero h1, .st-key-hero p, .st-key-hero span, .st-key-hero strong {{ color: #fff; }}
.st-key-hero h1 {{ font-size: 48px; max-width: 18ch; }}
.brand {{ display: inline-flex; align-items: center; gap: 8px; padding: 6px 12px 6px 8px;
          border-radius: 999px; background: rgba(255,255,255,.14);
          border: 1px solid rgba(255,255,255,.24); font-size: 13px; font-weight: 700;
          margin: 0 0 22px 0; }}
.brand::before {{ content: ""; width: 16px; height: 16px; border-radius: 5px;
                  background: #fff; box-shadow: inset 0 0 0 4px {ACCENT}; }}
{MD} .hero-lead {{ font-size: 18px; line-height: 1.55; max-width: 58ch; margin: 4px 0 4px 0 !important;
                   color: rgba(255,255,255,.86) !important; }}
{MD} .file-line {{ font-size: 15px; margin: 0 !important; color: rgba(255,255,255,.82) !important; }}
.file-line strong {{ font-weight: 700; word-break: break-all; }}
.st-key-hero [data-testid^="stBaseButton-secondary"] {{
  background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.4); color: #fff; }}
.st-key-hero [data-testid^="stBaseButton-secondary"]:hover {{
  background: rgba(255,255,255,.22); border-color: #fff; color: #fff; }}
.st-key-hero [data-testid^="stBaseButton-secondary"] p {{ color: #fff; }}

/* Kesimpulan semester di dalam hero */
.verdict {{ margin: 28px 0 0 0; padding-top: 28px; border-top: 1px solid rgba(255,255,255,.18); }}
{MD} .verdict-text {{ font-weight: 800; font-size: 34px !important; line-height: 1.15 !important;
  letter-spacing: -0.03em; max-width: 24ch; margin: 0 0 22px 0 !important; }}
.ribbon {{ display: flex; gap: 4px; height: 12px; margin: 0 0 18px 0; }}
.ribbon span {{ display: block; height: 100%; min-width: 4px; border-radius: 999px;
                transform-origin: left; animation: grow .9s cubic-bezier(.2,.8,.2,1) both; }}
.ribbon span:nth-child(2) {{ animation-delay: .12s; }}
.ribbon span:nth-child(3) {{ animation-delay: .24s; }}
@keyframes grow {{ from {{ transform: scaleX(0); opacity: 0; }} to {{ transform: scaleX(1); opacity: 1; }} }}
.tiles {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
.tile {{ background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.2);
         border-radius: 16px; padding: 14px 16px; }}
.tile .t-label {{ display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 600;
                  color: rgba(255,255,255,.86); }}
.tile .t-label::before {{ content: ""; width: 10px; height: 10px; border-radius: 999px;
                          background: var(--sw); }}
.tile .t-num {{ display: flex; align-items: baseline; gap: 8px; margin-top: 4px; }}
.tile .t-num b {{ font-size: 32px; font-weight: 800; letter-spacing: -0.03em; color: #fff;
                  font-variant-numeric: tabular-nums; }}
.tile .t-num span {{ font-size: 15px; color: rgba(255,255,255,.75); }}
{MD} .hero-note {{ font-size: 14px; margin: 14px 0 0 0 !important; color: rgba(255,255,255,.75) !important; }}

/* ================= Kartu ================= */
[class*="st-key-card_"] {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 20px;
  padding: 26px 28px; box-shadow: {SHADOW}; margin-bottom: 24px; }}
[class*="st-key-card_"] h2 {{ font-size: 22px; }}

/* ================= Tombol dan kontrol ================= */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{
  min-height: 44px; padding: 0 20px; font-weight: 700;
  transition: transform .15s ease, box-shadow .15s ease, background .15s ease; }}
[data-testid^="stBaseButton-primary"] {{
  background: linear-gradient(180deg, #1F7FF2 0%, {ACCENT} 100%); border: none;
  box-shadow: 0 8px 18px -8px rgba(0,101,217,.7); }}
[data-testid^="stBaseButton-primary"]:hover {{ transform: translateY(-1px);
  box-shadow: 0 12px 22px -10px rgba(0,101,217,.8); }}
[data-testid^="stBaseButton-primary"], [data-testid^="stBaseButton-primary"] p {{ color: {ON_ACCENT}; }}
[data-testid^="stBaseButton-secondary"] {{ background: {SURFACE}; border-color: #C9D3E2; }}
[data-testid^="stBaseButton-secondary"]:hover {{ border-color: {ACCENT}; color: {ACCENT_TEXT};
  background: {ACCENT_SOFT}; }}
a:focus-visible, button:focus-visible, [role="switch"]:focus-visible {{
  outline: 2px solid {ACCENT} !important; outline-offset: 2px; }}
.st-key-hero button:focus-visible {{ outline-color: #fff !important; }}
[data-baseweb="select"] > div:focus-within {{ box-shadow: 0 0 0 3px rgba(0,101,217,.25); border-color: {ACCENT}; }}
[data-testid="stTextArea"] textarea {{ background: #FAFCFF; font-size: 17px; line-height: 1.55; }}
[data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within {{ box-shadow: 0 0 0 3px rgba(0,101,217,.25); }}
[data-testid="stCheckbox"] label:has(input:focus-visible) {{
  outline: 2px solid {ACCENT}; outline-offset: 2px; border-radius: 4px; }}
/* Petunjuk bawaan "Press Ctrl+Enter to submit form" berbahasa Inggris. */
[data-testid="InputInstructions"] {{ display: none; }}
/* Bilah alat grafik bawaan (Show data, Download as PNG, ...) berbahasa Inggris dan tidak
   dibutuhkan BPH; tanpa ini juga ada empat langkah Tab tambahan sebelum filter. */
[data-testid="stElementToolbar"] {{ display: none; }}

/* ================= Unggah ================= */
[data-testid="stFileUploaderDropzone"] {{ background: #F8FAFE; border: 2px dashed #B9C7DD;
  border-radius: 16px; min-height: 128px; padding: 28px; transition: background .15s, border-color .15s; }}
[data-testid="stFileUploaderDropzone"]:hover {{ border-color: {ACCENT}; background: {ACCENT_SOFT}; }}
/* Keterangan bawaan kotak unggah diganti lewat CSS karena Streamlit 1.67 belum menyediakan
   pengaturannya. Tulisan tombol "Upload" sengaja tidak diganti: CSS hanya mengubah tampilan,
   sehingga nama yang dibaca pembaca layar dan kontrol suara akan berbeda dari yang terlihat. */
[data-testid="stFileUploaderDropzoneInstructions"] span {{ font-size: 0; }}
[data-testid="stFileUploaderDropzoneInstructions"] span::after {{
  content: "Seret file CSV ke sini, maksimal 200 MB"; font-size: 15px; color: {MUTED}; }}
.format-cols {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 4px 0 16px 0; }}
.format-cols span {{ display: inline-flex; align-items: center; gap: 6px; padding: 7px 12px;
  border-radius: 999px; background: {SUNKEN}; font-size: 14px; font-weight: 600; color: {TEXT}; }}
.format-cols span.req {{ background: {ACCENT}; color: #fff; }}
.format-cols span.req::after {{ content: "wajib"; font-size: 12px; font-weight: 600;
  padding: 1px 7px; border-radius: 999px; background: rgba(255,255,255,.22); }}
.format-example {{ background: {SUNKEN}; border-radius: 14px; padding: 14px 16px; font-size: 14px;
                   color: {MUTED}; line-height: 1.55; margin: 0 0 14px 0; }}
.format-example b {{ color: {TEXT}; font-weight: 700; }}

/* ================= Pil ================= */
.pill {{ display: inline-flex; align-items: center; padding: 3px 10px; border-radius: 999px;
         background: {SUNKEN}; color: {MUTED}; font-size: 13px; font-weight: 600;
         white-space: nowrap; }}

/* ================= Kutipan ================= */
.quote {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 20px;
          padding: 22px 22px 18px 22px; margin: 0 0 16px 0; box-shadow: {SHADOW};
          position: relative; }}
.quote::before {{ content: "\\201C"; display: grid; place-items: center; width: 36px; height: 36px;
  border-radius: 12px; background: var(--soft); color: var(--ink); font-size: 30px;
  font-weight: 800; line-height: 1; padding-top: 10px; box-sizing: border-box; margin-bottom: 14px; }}
{MD} .quote p.q {{ font-size: 17px; line-height: 1.55; margin: 0 0 14px 0; color: {TEXT}; }}
/* Kutipan di Ringkasan sama tinggi dalam satu baris. */
[data-testid="stColumn"]:has(> [data-testid="stVerticalBlock"] .quote) > [data-testid="stVerticalBlock"],
[data-testid="stColumn"]:has(.quote) [data-testid="stElementContainer"],
[data-testid="stColumn"]:has(.quote) [data-testid="stMarkdown"],
[data-testid="stColumn"]:has(.quote) [data-testid="stMarkdown"] > div,
[data-testid="stColumn"]:has(.quote) [data-testid="stMarkdownContainer"] {{ height: 100%; }}
[data-testid="stColumn"]:has(.quote) .quote.clamp {{ height: 100%; box-sizing: border-box; margin: 0; }}
[class*="st-key-card_"] .quote {{ box-shadow: none; background: #FAFCFF; }}
.quote .meta {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 0; }}
.quote.clamp p.q {{ display: -webkit-box; -webkit-line-clamp: 5; line-clamp: 5;
  -webkit-box-orient: vertical; overflow: hidden; }}

.legend {{ display: flex; flex-wrap: wrap; gap: 8px 20px; color: {MUTED}; font-size: 14px;
           font-weight: 600; margin: 8px 0 0 0; }}
.legend span::before {{ content: ""; display: inline-block; width: 10px; height: 10px;
  margin-right: 8px; border-radius: 999px; background: var(--sw); }}

/* ================= Filter ================= */
.st-key-filters {{ background: #F9FBFE; border: 1px solid {LINE}; border-radius: 16px; padding: 16px 18px 6px 18px;
                   margin: 0 0 18px 0; }}

/* ================= Tabel komentar ================= */
/* Tanpa overflow pada pembungkus: overflow membuat header sticky menempel pada pembungkus,
   bukan pada halaman. Di bawah 640 px tabel berubah menjadi blok (lihat @media di bawah). */
.neg-table {{ width: 100%; border-collapse: separate; border-spacing: 0; }}
.neg-table th, .neg-table td {{ border: none; }}
.neg-table td.nowrap {{ white-space: nowrap; }}
.neg-table th {{ text-align: left; font-size: 13px; font-weight: 700; color: {MUTED};
                 padding: 10px 12px; position: sticky; top: 60px; background: {SUNKEN}; z-index: 1; }}
.neg-table th:first-child {{ border-radius: 12px 0 0 12px; }}
.neg-table th:last-child {{ border-radius: 0 12px 12px 0; }}
.neg-table td {{ padding: 16px 12px; vertical-align: top; border-bottom: 1px solid {LINE};
                 color: {MUTED}; font-size: 15px; }}
.neg-table tr:last-child td {{ border-bottom: none; }}
.neg-table td.text {{ width: 46%; color: {TEXT}; font-size: 16px; line-height: 1.55; font-weight: 500; }}
.neg-table .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.conf {{ display: inline-flex; align-items: center; gap: 10px; font-weight: 700; color: {TEXT}; }}
.conf i {{ display: block; width: 56px; height: 6px; border-radius: 999px; background: {SUNKEN};
           position: relative; overflow: hidden; }}
.conf i::after {{ content: ""; position: absolute; inset: 0 auto 0 0; width: var(--w);
                  background: {NEG}; border-radius: 999px; }}
.flag-pill {{ display: inline-flex; padding: 3px 10px; border-radius: 999px; background: {ACCENT_SOFT};
              color: {ACCENT_TEXT}; font-size: 13px; font-weight: 700; white-space: nowrap; }}

/* ================= Cek komentar ================= */
.result-empty {{ display: grid; place-items: center; text-align: center; min-height: 260px;
  border: 2px dashed #C9D3E2; border-radius: 20px; padding: 28px; color: {MUTED}; line-height: 1.55; }}
.result-empty b {{ display: block; color: {TEXT}; font-size: 17px; margin-bottom: 4px; }}
.result-head {{ border-radius: 18px; padding: 20px 22px; margin: 0 0 16px 0; background: var(--soft); }}
{MD} .result-kicker {{ font-size: 14px; font-weight: 600; margin: 0 0 4px 0 !important; color: {MUTED}; }}
.result-label {{ font-size: 52px; font-weight: 800; letter-spacing: -0.04em; line-height: 1; }}
.prob-row {{ display: grid; grid-template-columns: 76px 1fr 48px; align-items: center;
             gap: 14px; margin: 0 0 12px 0; font-size: 15px; }}
.prob-track {{ background: {SUNKEN}; height: 10px; border-radius: 999px; overflow: hidden; }}
.prob-fill {{ height: 100%; border-radius: 999px; }}
.prob-pct {{ text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; }}
.prob-row.top span:first-child {{ font-weight: 700; }}

@media (prefers-reduced-motion: reduce) {{
  * {{ transition: none !important; animation: none !important; }} }}

@media (max-width: 640px) {{
  [data-testid="stMainBlockContainer"] {{ padding-top: 64px; }}
  .st-key-hero {{ padding: 28px 22px; border-radius: 22px; }}
  .st-key-hero h1 {{ font-size: 34px; }}
  {MD} .verdict-text {{ font-size: 26px !important; }}
  .tiles {{ grid-template-columns: 1fr; gap: 8px; }}
  .tile {{ display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; }}
  .tile .t-num {{ margin: 0; }}
  .tile .t-num b {{ font-size: 24px; }}
  [class*="st-key-card_"] {{ padding: 20px 18px; border-radius: 18px; }}
  .result-label {{ font-size: 40px; }}
  /* Area sentuh centang dan saklar minimal 44 px; bawaannya hanya 21 px. */
  [data-testid="stCheckbox"] label {{ min-height: 44px; align-items: center; }}
  /* Setiap baris tabel menjadi blok: komentar dulu, lalu konteks sebagai pil. */
  .neg-table thead {{ display: none; }}
  .neg-table tr {{ display: block; padding: 14px 0; border-bottom: 1px solid {LINE}; }}
  .neg-table tr:last-child {{ border-bottom: none; }}
  .neg-table td {{ display: inline-block; padding: 0; border: none; margin: 0 8px 6px 0;
                   font-size: 14px; white-space: normal; }}
  .neg-table td.text {{ display: block; width: auto; margin: 0 0 10px 0; font-size: 16px; }}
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
