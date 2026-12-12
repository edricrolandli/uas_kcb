"""Halaman Cek komentar. Komentar yang dicek hanya ada di sesi ini dan tidak disimpan."""

import streamlit as st

from src.classifier import classify_in_batches
from src.feedback import LABELS, REVIEW_THRESHOLD
from views.common import (LABEL_BAR_COLOR, LABEL_SOFT_COLOR, LABEL_TEXT_COLOR, caption, card, esc,
                          get_classifier, hero, method_banner, quote, section, setup_page)


def _percentages(probs: dict) -> dict:
    """Pembulatan sisa terbesar supaya ketiga persen selalu berjumlah 100."""
    raw = {lab: 100 * probs[lab] for lab in LABELS}
    out = {lab: int(v) for lab, v in raw.items()}
    for lab in sorted(LABELS, key=lambda k: raw[k] - out[k], reverse=True)[:100 - sum(out.values())]:
        out[lab] += 1
    return out


def _probabilities(result: dict) -> None:
    rows = []
    pcts = _percentages(result["probs"])
    for lab in LABELS:
        pct = pcts[lab]
        top = " top" if lab == result["label"] else ""
        rows.append(
            f'<div class="prob-row{top}"><span>{lab}</span>'
            f'<div class="prob-track"><div class="prob-fill" '
            f'style="width:{pct}%;background:{LABEL_BAR_COLOR[lab]}"></div></div>'
            f'<span class="prob-pct">{pct}%</span></div>')
    st.markdown("".join(rows), unsafe_allow_html=True)

    if result["confidence"] < REVIEW_THRESHOLD:
        first, second = sorted(LABELS, key=lambda lab: result["probs"][lab], reverse=True)[:2]
        st.write(f"Model ragu antara {first} dan {second}. Sebaiknya komentar ini dibaca sendiri.")


def _inset_detail(result: dict) -> None:
    """InSet tidak punya probabilitas; yang bisa ditunjukkan adalah skor dan kata penyumbangnya."""
    score = str(result["score"]).replace("-", "−")
    st.write(f"Skor InSet {score}. Positif jika di atas 0, Negatif jika di bawah 0.")
    words = [f"{esc(t)} ({'+' if w > 0 else '−'}{abs(w)})"
             for t, w in result.get("terms") or [] if w]
    if words:
        caption("Kata yang dihitung: " + ", ".join(words))
    else:
        caption("Tidak ada kata bermuatan sentimen di kamus, jadi hasilnya Netral.")


def _result(text: str, result: dict) -> None:
    label = result["label"]
    st.markdown(f'<div class="result-head" style="--soft:{LABEL_SOFT_COLOR[label]}">'
                f'<p class="result-kicker">Sentimen komentar ini</p>'
                f'<div class="result-label" style="color:{LABEL_TEXT_COLOR[label]}">{label}</div>'
                f'</div>', unsafe_allow_html=True)
    quote(text, label=label)
    if result["probs"] is None:
        _inset_detail(result)
    else:
        _probabilities(result)
    if len(text.split()) <= 2:
        caption("Komentar sangat pendek, hasilnya bisa kurang tepat.")


def page() -> None:
    setup_page(nav_index=2)
    hero("Cek satu komentar",
         "Tempel atau ketik satu masukan praktikan untuk melihat sentimennya. Komentar hanya "
         "diproses di sesi ini dan tidak disimpan.")

    clf = get_classifier()
    if clf is None:
        return
    method_banner(clf.method)

    left, right = st.columns(2, gap="medium")
    with left, card("input"):
        section("Komentar", "Satu komentar per pengecekan.")
        # Form, bukan tombol yang nonaktif saat kosong: Streamlit baru mengirim isi kotak teks
        # ketika fokus pindah, sehingga klik pertama pada tombol nonaktif akan hilang.
        with st.form("check_form", border=False):
            text = st.text_area("Komentar", key="check_text", height=200,
                                label_visibility="collapsed",
                                placeholder="Contoh: penjelasannya terlalu cepat bang, "
                                            "tolong diulang bagian join")
            clicked = st.form_submit_button("Cek sentimen", type="primary")
        empty_msg = st.empty()

    with right, card("result"):
        section("Hasil")
        area = st.empty()
    if clicked and not text.strip():
        st.session_state.pop("check_result", None)
        with empty_msg:
            caption("Komentar masih kosong. Ketik atau tempel satu komentar dulu.")
    elif clicked:
        area.write("Memeriksa komentar...")
        _, out = next(classify_in_batches(clf, [text.strip()], aslab_names=[]))
        st.session_state.check_result = (text.strip(), out[0])
    if "check_result" in st.session_state:
        with area.container():
            _result(*st.session_state.check_result)
    else:
        area.markdown('<div class="result-empty"><div><b>Belum ada komentar yang dicek</b>'
                      'Hasilnya muncul di sini: label sentimen dan seberapa yakin model '
                      'terhadap setiap kelas.</div></div>', unsafe_allow_html=True)
