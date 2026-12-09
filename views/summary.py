"""Halaman Ringkasan semester."""

import hashlib
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from src.classifier import classify_in_batches
from src.feedback import (LABELS, REVIEW_THRESHOLD, CsvReadError, aslab_codes,
                          find_context_columns, find_text_column, mask_names, NameMasker,
                          proportions_by, read_csv)
from views.common import (BG, LABEL_BAR_COLOR, MUTED, NEG, TEXT, caption, esc, get_classifier,
                          method_banner, note, quote, setup_page)

SAMPLE_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_feedback_anonymized.csv"
ALL = "__semua__"

MISSING_NOTES = {
    "praktikum": ("Kolom Mata Praktikum tidak ada di file ini, jadi grafik per praktikum dan "
                  "filter Praktikum tidak tersedia."),
    "lab": "Kolom Lab tidak ada di file ini, jadi filter Lab tidak tersedia.",
    "aslab": ("Kolom Aslab tidak ada di file ini, jadi filter Aslab dan saklar nama tidak "
              "tersedia."),
}


def _set_source(name: str, data: bytes, sample: bool) -> None:
    st.session_state.source = {"name": name, "data": data, "sample": sample}


def _reset() -> None:
    for key in ("source", "results", "results_key", "text_col_choice",
                "f_praktikum", "f_lab", "f_aslab", "f_review", "show_names"):
        st.session_state.pop(key, None)


def _start_screen() -> None:
    st.markdown('<p class="lead">Unggah file feedback satu semester untuk melihat komentar mana '
                'yang berisi kritik atau saran perbaikan.</p>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Pilih file feedback", key="uploader")
    caption('Butuh kolom berisi teks masukan, misalnya "Masukan". Kolom Mata Praktikum, Lab, '
            'dan Aslab dipakai untuk ringkasan jika ada.')
    if uploaded is not None:
        _set_source(uploaded.name, uploaded.getvalue(), sample=False)
        st.rerun()

    st.write("")
    if st.button("Coba dengan data contoh"):
        if SAMPLE_PATH.exists():
            _set_source(SAMPLE_PATH.name, SAMPLE_PATH.read_bytes(), sample=True)
            st.rerun()
        else:
            note("File data contoh belum ada di folder <code>data/</code>.")
    caption("Data contoh sudah disamarkan.")


def _file_line(src: dict) -> None:
    left, right = st.columns([4, 1], vertical_alignment="center")
    left.markdown(f"File: **{esc(src['name'])}**")
    right.button("Ganti file", on_click=_reset, width="stretch")
    if src["sample"]:
        caption("Ini data contoh yang sudah disamarkan.")


def _choose_text_column(df: pd.DataFrame) -> str | None:
    found = find_text_column(df)
    if found:
        return found
    st.write("Kolom masukan tidak ditemukan. Pilih kolom yang berisi teks komentar:")
    chosen = st.selectbox("Kolom teks komentar", list(df.columns), index=None,
                          placeholder="Pilih kolom", key="text_col_choice",
                          label_visibility="collapsed")
    # Enter atau Tab saat mengetik di kotak ini langsung memilih kolom teratas yang cocok,
    # jadi contoh isinya ditampilkan supaya kolom yang salah pilih langsung kelihatan.
    if chosen:
        sample = next((v.strip() for v in df[chosen] if v.strip()), "")
        caption(f"Kolom yang dibaca: <strong>{esc(chosen)}</strong>. Contoh isinya: "
                f"&ldquo;{esc(sample[:120])}&rdquo;" if sample else
                f"Kolom yang dibaca: <strong>{esc(chosen)}</strong>.")
    return chosen


def _classify(src: dict, df: pd.DataFrame, text_col: str, rows: pd.Index,
              aslab_names: list[str], clf) -> pd.DataFrame:
    key = (hashlib.sha1(src["data"]).hexdigest(), text_col, clf.method)
    if st.session_state.get("results_key") == key:
        return st.session_state.results

    texts = df.loc[rows, text_col].str.strip().tolist()
    message = (f"Mengklasifikasikan {len(texts)} komentar. Ini bisa memakan waktu hingga "
               f"2 menit di laptop tanpa GPU.")
    bar = st.progress(0.0, text=message)
    preds: list[dict] = []
    for done, out in classify_in_batches(clf, texts, aslab_names):
        preds.extend(out)
        bar.progress(done / len(texts), text=message)
    bar.empty()

    # InSet tidak punya keyakinan (None menjadi NaN), model tidak punya skor kamus.
    results = pd.DataFrame({
        "label": [p["label"] for p in preds],
        "keyakinan": [p["confidence"] for p in preds],
        "skor": [p.get("score") for p in preds],
    }, index=rows).astype({"keyakinan": float, "skor": float})
    results["perlu_dibaca"] = results["keyakinan"] < REVIEW_THRESHOLD
    st.session_state.results = results
    st.session_state.results_key = key
    return results


def _numbers_line(results: pd.DataFrame) -> None:
    total = len(results)
    counts = results["label"].value_counts().reindex(LABELS, fill_value=0)
    pct = round(100 * counts["Negatif"] / total)
    sep = '<span class="sep">·</span>'
    st.markdown(
        f'<p class="numbers">{total} komentar{sep}<span class="neg">{counts["Negatif"]} '
        f'Negatif ({pct}%)</span>{sep}{counts["Netral"]} Netral{sep}'
        f'{counts["Positif"]} Positif</p>', unsafe_allow_html=True)


def _meta(row: pd.Series, ctx: dict) -> str:
    parts = []
    if ctx["praktikum"]:
        parts.append(row["praktikum"])
    if ctx["lab"]:
        parts.append(f"Lab {row['lab']}")
    if ctx["aslab"]:
        parts.append(row["aslab_tampil"])
    return " · ".join(p for p in parts if p)


def _chart(view: pd.DataFrame) -> None:
    long = proportions_by(view, "praktikum")
    order = long.drop_duplicates("praktikum")["praktikum"].tolist()
    long["urut"] = long["label"].map({lab: i for i, lab in enumerate(LABELS)})
    summary = {}
    for name, grp in long.groupby("praktikum"):
        g = grp.set_index("label")
        summary[name] = " · ".join(
            f"{lab} {g.loc[lab, 'jumlah']} ({round(100 * g.loc[lab, 'persen'])}%)" for lab in LABELS)
    long["rincian"] = long["praktikum"].map(summary)
    ends = long.drop_duplicates("praktikum").assign(
        x0=0.0, x1=1.0, teks=lambda d: "Negatif " + (100 * d["persen_negatif"]).round()
        .astype(int).astype(str) + "%")

    # Nama praktikum dan persen Negatif ditulis di atas bar, bukan di sumbu, supaya bar
    # tetap selebar wadah di layar HP.
    y = alt.Y("praktikum:N", sort=order, title=None, axis=None)
    bars = alt.Chart(long).mark_bar(stroke=BG, strokeWidth=2, size=20, yOffset=10).encode(
        y=y,
        x=alt.X("persen:Q", stack="zero", scale=alt.Scale(domain=[0, 1]), title=None,
                axis=alt.Axis(format="%", values=[0, 0.5, 1], grid=False, domain=False,
                              ticks=False, labelColor=MUTED, labelFontSize=12)),
        color=alt.Color("label:N", legend=None,
                        scale=alt.Scale(domain=LABELS,
                                        range=[LABEL_BAR_COLOR[lab] for lab in LABELS])),
        order=alt.Order("urut:Q"),
        tooltip=[alt.Tooltip("praktikum:N", title="Praktikum"),
                 alt.Tooltip("rincian:N", title="Sebaran")],
    )
    names = alt.Chart(ends).mark_text(align="left", baseline="bottom", dy=-2, fontSize=14,
                                      color=TEXT).encode(y=y, x="x0:Q", text="praktikum:N")
    shares = alt.Chart(ends).mark_text(align="right", baseline="bottom", dy=-2, fontSize=14,
                                       color=NEG, fontWeight=600).encode(
        y=y, x="x1:Q", text="teks:N")
    chart = (alt.layer(bars, names, shares)
             .properties(height=60 * len(order), padding={"left": 0, "top": 4, "bottom": 4,
                                                          "right": 4})
             .configure(background="transparent", font="Nunito")
             .configure_view(stroke=None))
    st.altair_chart(chart, theme=None, width="stretch")
    legend = "".join(f'<span style="--sw:{LABEL_BAR_COLOR[lab]}">{lab}</span>' for lab in LABELS)
    st.markdown(f'<div class="legend">{legend}</div>', unsafe_allow_html=True)


def _filters(view: pd.DataFrame, ctx: dict, codes: dict, show_names: bool,
             has_confidence: bool) -> dict:
    present = [key for key in ("praktikum", "lab", "aslab") if ctx[key]]
    cols = dict(zip(present, st.columns(3)))
    chosen = {}
    if ctx["praktikum"]:
        opts = [ALL] + sorted(view["praktikum"].unique(), key=str.casefold)
        chosen["praktikum"] = cols["praktikum"].selectbox(
            "Praktikum", opts, key="f_praktikum",
            format_func=lambda v: "Semua" if v == ALL else v)
    if ctx["lab"]:
        labs = sorted(view["lab"].unique(), key=lambda v: (not v.isdigit(), v.zfill(4)))
        chosen["lab"] = cols["lab"].selectbox(
            "Lab", [ALL] + labs, key="f_lab", format_func=lambda v: "Semua" if v == ALL else v)
    if ctx["aslab"]:
        by_code = {code: name for name, code in codes.items()}
        chosen["aslab"] = cols["aslab"].selectbox(
            "Aslab", [ALL] + sorted(by_code), key="f_aslab",
            format_func=lambda v: "Semua" if v == ALL else (by_code[v] if show_names else v))
    left, right = st.columns(2)
    # Centang tetap terlihat saat memakai InSet supaya pengguna tahu fiturnya ada, tetapi
    # dinonaktifkan karena kamus tidak punya angka keyakinan.
    review = left.checkbox(
        "Hanya yang perlu dibaca", key="f_review", disabled=not has_confidence,
        help=(f"Komentar dengan keyakinan model di bawah {REVIEW_THRESHOLD:.1f}".replace(".", ",")
              if has_confidence else
              "Butuh model IndoBERTweet. Kamus InSet tidak punya angka keyakinan."))
    chosen["review"] = review and has_confidence
    if ctx["aslab"]:
        right.toggle("Tampilkan nama asli aslab", key="show_names")
    return chosen


def _empty_filter_message(chosen: dict, codes: dict, show_names: bool) -> str:
    by_code = {code: name for name, code in codes.items()}
    parts = []
    if chosen.get("praktikum", ALL) != ALL:
        parts.append(chosen["praktikum"])
    if chosen.get("lab", ALL) != ALL:
        parts.append(f"Lab {chosen['lab']}")
    if chosen.get("aslab", ALL) != ALL:
        parts.append(by_code[chosen["aslab"]] if show_names else chosen["aslab"])
    subject = "Tidak ada komentar Negatif"
    if chosen.get("review"):
        subject += " yang perlu dibaca"
    if parts:
        subject += " untuk " + ", ".join(parts)
    return subject + ". Ubah filter untuk melihat bagian lain."


def _table(rows: pd.DataFrame, ctx: dict, has_confidence: bool) -> None:
    head = ["<th>Masukan</th>"]
    if ctx["praktikum"]:
        head.append("<th>Praktikum</th>")
    if ctx["lab"]:
        head.append("<th>Lab</th>")
    if ctx["aslab"]:
        head.append("<th>Aslab</th>")
    # Kolom Status hanya muncul jika ada baris yang perlu dibaca; kolom kosong terlihat rusak.
    show_flag = has_confidence and bool(rows["perlu_dibaca"].any())
    head += ['<th class="num">Keyakinan</th>'] if has_confidence else ['<th class="num">Skor InSet</th>']
    if show_flag:
        head.append("<th>Status</th>")
    body = []
    for _, r in rows.iterrows():
        cells = [f'<td class="text">{esc(r["teks_tampil"])}</td>']
        if ctx["praktikum"]:
            cells.append(f"<td>{esc(r['praktikum'])}</td>")
        if ctx["lab"]:
            cells.append(f"<td>{esc(r['lab'])}</td>")
        if ctx["aslab"]:
            cells.append(f'<td class="nowrap">{esc(r["aslab_tampil"])}</td>')
        if has_confidence:
            conf = f"{r['keyakinan']:.2f}".replace(".", ",")
            cells.append(f'<td class="num">{conf}</td>')
            if show_flag:
                flag = "perlu dibaca" if r["perlu_dibaca"] else ""
                cells.append(f'<td class="flag">{flag}</td>')
        else:
            cells.append(f'<td class="num">{int(r["skor"])}</td>'.replace("-", "−"))
        body.append("<tr>" + "".join(cells) + "</tr>")
    table = (f'<div class="table-wrap"><table class="neg-table"><thead><tr>{"".join(head)}'
             f'</tr></thead><tbody>{"".join(body)}</tbody></table></div>')
    with st.container(height=560 if len(rows) > 6 else "content", border=False):
        st.markdown(table, unsafe_allow_html=True)
    order = "keyakinan tertinggi" if has_confidence else "skor paling negatif"
    caption(f"{len(rows)} komentar, diurutkan dari {order}.")


def _download(df: pd.DataFrame, results: pd.DataFrame, text_col: str, ctx: dict, codes: dict,
              masker, show_names: bool, method: str, src_name: str,
              shown: pd.Index | None = None) -> None:
    """Tanpa `shown`, semua baris diunduh. Dengan `shown`, hanya komentar di tabel yang tampil."""
    if shown is not None:
        df, results = df.loc[shown], results.loc[shown]
    out = df.copy()
    out["label"] = results["label"]
    if results["keyakinan"].isna().all():
        out["skor_inset"] = results["skor"].astype("Int64")
    else:
        out["keyakinan"] = results["keyakinan"].round(4)
        out["perlu_dibaca"] = results["perlu_dibaca"].map({True: "ya", False: ""})
    if method != "model":
        out["metode"] = "kamus InSet"
    if not show_names:
        out[text_col] = out[text_col].map(lambda t: mask_names(t, masker))
        if ctx["aslab"]:
            out[ctx["aslab"]] = out[ctx["aslab"]].str.strip().map(codes).fillna("")
    out = out.fillna({c: "" for c in ("label", "perlu_dibaca") if c in out})
    if shown is None:
        label, suffix = "Unduh semua hasil (CSV)", "hasil_sentimen"
    else:
        label, suffix = f"Unduh {len(out)} komentar ini (CSV)", "komentar_negatif"
    st.download_button(label, out.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{Path(src_name).stem}_{suffix}.csv", mime="text/csv",
                       disabled=out.empty)


def page() -> None:
    setup_page()
    st.title("Ringkasan masukan praktikan", anchor=False)
    src = st.session_state.get("source")
    if src is None:
        _start_screen()
        return

    _file_line(src)
    try:
        if Path(src["name"]).suffix.lower() not in (".csv", ".txt"):
            raise CsvReadError(f"ekstensi {Path(src['name']).suffix}")
        df = read_csv(src["data"])
    except CsvReadError as err:
        print(f"CSV gagal dibaca: {err}")
        note("File ini tidak bisa dibaca sebagai CSV. Pastikan file diekspor dari Google Sheets "
             "sebagai CSV, lalu unggah ulang.")
        return

    text_col = _choose_text_column(df)
    if not text_col:
        return
    ctx = find_context_columns(df)
    for key, column in ctx.items():
        if column is None:
            caption(MISSING_NOTES[key])

    rows = df.index[df[text_col].str.strip() != ""]
    skipped = len(df) - len(rows)
    if len(rows) == 0:
        note(f"Kolom {esc(text_col)} tidak berisi komentar apa pun.")
        return

    clf = get_classifier()
    if clf is None:
        return
    method_banner(clf.method)

    aslab_names = sorted(df[ctx["aslab"]].str.strip().unique()) if ctx["aslab"] else []
    results = _classify(src, df, text_col, rows, aslab_names, clf)

    show_names = bool(st.session_state.get("show_names", False)) and bool(ctx["aslab"])
    codes = aslab_codes(df[ctx["aslab"]]) if ctx["aslab"] else {}
    masker = None if show_names else NameMasker(aslab_names)

    view = results.copy()
    view["teks_tampil"] = [mask_names(t, masker) for t in df.loc[rows, text_col].str.strip()]
    for key in ("praktikum", "lab"):
        if ctx[key]:
            view[key] = df.loc[rows, ctx[key]].str.strip()
    if ctx["aslab"]:
        view["aslab"] = df.loc[rows, ctx["aslab"]].str.strip()
        view["aslab_kode"] = view["aslab"].map(codes)
        view["aslab_tampil"] = view["aslab"] if show_names else view["aslab_kode"]

    _numbers_line(view)
    if skipped:
        caption(f"{skipped} baris tanpa masukan dilewati.")

    has_confidence = bool(results["keyakinan"].notna().any())
    negatives = view[view["label"] == "Negatif"]
    negatives = (negatives.sort_values("keyakinan", ascending=False) if has_confidence
                 else negatives.sort_values("skor", kind="stable"))
    st.header("Kritik yang paling jelas", anchor=False)
    if negatives.empty:
        st.write("Tidak ada komentar Negatif di file ini.")
    for _, row in negatives.head(3).iterrows():
        quote(row["teks_tampil"], _meta(row, ctx))

    if ctx["praktikum"]:
        st.header("Praktikum mana yang paling banyak menerima kritik?", anchor=False)
        _chart(view)

    if not negatives.empty:
        st.header("Komentar Negatif", anchor=False)
        chosen = _filters(view, ctx, codes, show_names, has_confidence)
        shown = negatives
        if chosen.get("praktikum", ALL) != ALL:
            shown = shown[shown["praktikum"] == chosen["praktikum"]]
        if chosen.get("lab", ALL) != ALL:
            shown = shown[shown["lab"] == chosen["lab"]]
        if chosen.get("aslab", ALL) != ALL:
            shown = shown[shown["aslab_kode"] == chosen["aslab"]]
        if chosen["review"]:
            shown = shown[shown["perlu_dibaca"]]
        if shown.empty:
            st.write(_empty_filter_message(chosen, codes, show_names))
        else:
            _table(shown, ctx, has_confidence)
        st.write("")
        _download(df, results, text_col, ctx, codes, masker, show_names, clf.method,
                  src["name"], shown=shown.index)
    else:
        st.write("")
        _download(df, results, text_col, ctx, codes, masker, show_names, clf.method, src["name"])
