"""Halaman Ringkasan semester."""

import hashlib
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from src.classifier import classify_in_batches
from src.feedback import (LABELS, REVIEW_THRESHOLD, CsvReadError, EmptyCsvError, aslab_codes,
                          find_context_columns, find_text_column, mask_names, NameMasker,
                          proportions_by, read_csv)
from views.common import (FONT, LABEL_BAR_COLOR, LABEL_HERO_COLOR, MUTED, NEG, SURFACE, TEXT,
                          caption, card, esc, get_classifier, hero, method_banner, note, pill,
                          quote, section, setup_page)

SAMPLE_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_feedback_anonymized.csv"
ALL = "__semua__"

# Nama kolom dan bagian yang hilang jika kolom itu tidak ada di file.
MISSING_PARTS = {
    "praktikum": ("Mata Praktikum", ["grafik per praktikum", "filter Praktikum"]),
    "lab": ("Lab", ["filter Lab"]),
    "aslab": ("Aslab", ["filter Aslab", "saklar nama"]),
}
# Token dari praproses; di layar ditulis lebih jelas untuk BPH.
NAME_TOKEN, NAME_TOKEN_SHOWN = "[aslab]", "[nama aslab]"


def _join(items: list[str]) -> str:
    if len(items) <= 2:
        return " dan ".join(items)
    return ", ".join(items[:-1]) + ", dan " + items[-1]


def _missing_note(ctx: dict) -> str | None:
    """Satu kalimat untuk semua kolom konteks yang tidak ada, bukan satu kalimat per kolom."""
    missing = [key for key in MISSING_PARTS if ctx[key] is None]
    if not missing:
        return None
    cols = _join([MISSING_PARTS[k][0] for k in missing])
    parts = _join([p for k in missing for p in MISSING_PARTS[k][1]])
    return f"Kolom {cols} tidak ada di file ini, jadi {parts} tidak tersedia."


def _set_source(name: str, data: bytes, sample: bool) -> None:
    st.session_state.source = {"name": name, "data": data, "sample": sample}


def _reset() -> None:
    for key in ("source", "results", "results_key", "text_col_choice",
                "f_praktikum", "f_lab", "f_aslab", "f_review", "show_names"):
        st.session_state.pop(key, None)


def _format_example() -> None:
    """Contoh susunan kolom, supaya BPH tahu bentuk file sebelum mengekspor dari Google Sheets."""
    section("Bentuk file yang dibaca", "Ekspor sheet jawaban form sebagai CSV.")
    st.markdown(
        '<div class="format-cols"><span class="req">Masukan</span><span>Mata Praktikum</span>'
        '<span>Lab</span><span>Aslab</span></div>'
        '<div class="format-example"><b>Contoh satu baris:</b> Basis Data, 6, Aslab-14, '
        '&ldquo;Materinya jelas bang&rdquo;</div>', unsafe_allow_html=True)
    caption("Kolom teks masukan boleh bernama Masukan, Komentar, Saran, atau Feedback. Kolom "
            "Mata Praktikum, Lab, dan Aslab dipakai untuk grafik dan filter jika ada.")


def _start_screen() -> None:
    hero("Ringkasan masukan praktikan",
         "Unggah file feedback satu semester. Aplikasi menandai komentar yang berisi kritik "
         "atau saran perbaikan, lalu merangkumnya per praktikum.")
    left, right = st.columns([3, 2], gap="medium")
    with left, card("upload"):
        section("Unggah file", "Satu file CSV untuk satu semester.")
        uploaded = st.file_uploader("Pilih file feedback", key="uploader",
                                    label_visibility="collapsed")
        if uploaded is not None:
            _set_source(uploaded.name, uploaded.getvalue(), sample=False)
            st.rerun()
        st.write("")
        if st.button("Coba dengan data contoh", type="primary"):
            if SAMPLE_PATH.exists():
                _set_source(SAMPLE_PATH.name, SAMPLE_PATH.read_bytes(), sample=True)
                st.rerun()
            else:
                note("File data contoh belum ada di folder <code>data/</code>.")
        caption("30 komentar dengan nama aslab yang sudah diganti kode.")
    with right, card("format"):
        _format_example()


def _file_line(src: dict) -> None:
    left, right = st.columns([4, 1], vertical_alignment="center")
    kind = "Data contoh yang sudah disamarkan" if src["sample"] else "File"
    left.markdown(f'<p class="file-line">{kind}: <strong>{esc(src["name"])}</strong></p>',
                  unsafe_allow_html=True)
    right.button("Ganti file", on_click=_reset, width="stretch")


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


def _numbers_line(results: pd.DataFrame, skipped: int) -> None:
    """Kesimpulan semester di dalam hero: kalimat, pita proporsi, dan tiga ubin jumlah.

    Pita memakai urutan Negatif, Netral, Positif seperti grafik per praktikum di bawahnya."""
    total = len(results)
    counts = results["label"].value_counts().reindex(LABELS, fill_value=0)
    neg = int(counts["Negatif"])
    if neg == 0:
        sentence = f"Tidak ada kritik di antara {total} komentar semester ini."
    else:
        sentence = f"{neg} dari {total} komentar berisi kritik atau saran perbaikan."
    ribbon = "".join(
        f'<span style="flex:{int(counts[lab])};background:{LABEL_HERO_COLOR[lab]}"></span>'
        for lab in LABELS if counts[lab])
    tiles = "".join(
        f'<div class="tile" style="--sw:{LABEL_HERO_COLOR[lab]}"><span class="t-label">{lab}</span>'
        f'<span class="t-num"><b>{int(counts[lab])}</b><span>{round(100 * counts[lab] / total)}%'
        f'</span></span></div>' for lab in LABELS)
    note_html = (f'<p class="hero-note">{skipped} baris tanpa masukan dilewati.</p>'
                 if skipped else "")
    st.markdown(
        f'<div class="verdict"><p class="verdict-text">{sentence}</p>'
        f'<div class="ribbon" role="img" aria-label="Proporsi: '
        f'{", ".join(f"{int(counts[lab])} {lab}" for lab in LABELS)}">{ribbon}</div>'
        f'<div class="tiles">{tiles}</div>{note_html}</div>', unsafe_allow_html=True)


def _meta(row: pd.Series, ctx: dict) -> list[str]:
    parts = []
    if ctx["praktikum"]:
        parts.append(row["praktikum"])
    if ctx["lab"]:
        parts.append(f"Lab {row['lab']}")
    if ctx["aslab"]:
        parts.append(row["aslab_tampil"])
    return [p for p in parts if p]


def _chart(view: pd.DataFrame) -> None:
    long = proportions_by(view, "praktikum")
    order = long.drop_duplicates("praktikum")["praktikum"].tolist()
    long["urut"] = long["label"].map({lab: i for i, lab in enumerate(LABELS)})
    # Tooltip memuat satu baris per kelas ("56 komentar (43%)"). Satu kalimat panjang berisi
    # ketiga kelas terpotong di tengah angka dan sulit dibaca.
    for lab in LABELS:
        rows = long[long["label"] == lab].set_index("praktikum")
        detail = rows["jumlah"].astype(str) + " komentar (" + (100 * rows["persen"]).round() \
            .astype(int).astype(str) + "%)"
        long[f"tt_{lab}"] = long["praktikum"].map(detail)
    ends = long.drop_duplicates("praktikum").assign(
        x0=0.0, x1=1.0, teks=lambda d: "Negatif " + (100 * d["persen_negatif"]).round()
        .astype(int).astype(str) + "%")

    # Nama praktikum dan persen Negatif ditulis di atas bar, bukan di sumbu, supaya bar
    # tetap selebar wadah di layar HP.
    y = alt.Y("praktikum:N", sort=order, title=None, axis=None)
    bars = alt.Chart(long).mark_bar(stroke=SURFACE, strokeWidth=2, size=12, yOffset=10, cornerRadius=3).encode(
        y=y,
        x=alt.X("persen:Q", stack="zero", scale=alt.Scale(domain=[0, 1]), title=None,
                axis=alt.Axis(format="%", values=[0, 0.5, 1], grid=False, domain=False,
                              ticks=False, labelColor=MUTED, labelFontSize=13)),
        color=alt.Color("label:N", legend=None,
                        scale=alt.Scale(domain=LABELS,
                                        range=[LABEL_BAR_COLOR[lab] for lab in LABELS])),
        order=alt.Order("urut:Q"),
        tooltip=[alt.Tooltip("praktikum:N", title="Praktikum")]
        + [alt.Tooltip(f"tt_{lab}:N", title=lab) for lab in LABELS],
    )
    names = alt.Chart(ends).mark_text(align="left", baseline="bottom", dy=-2, fontSize=15,
                                      color=TEXT, font=FONT, fontWeight=600).encode(y=y, x="x0:Q", text="praktikum:N")
    shares = alt.Chart(ends).mark_text(align="right", baseline="bottom", dy=-2, fontSize=15,
                                       color=NEG, fontWeight=700).encode(
        y=y, x="x1:Q", text="teks:N")
    chart = (alt.layer(bars, names, shares)
             .properties(height=56 * len(order), padding={"left": 0, "top": 4, "bottom": 4,
                                                          "right": 4})
             .configure(background="transparent", font=FONT)
             .configure_view(stroke=None))
    st.altair_chart(chart, theme=None, width="stretch")
    legend = "".join(f'<span style="--sw:{LABEL_BAR_COLOR[lab]}">{lab}</span>' for lab in LABELS)
    st.markdown(f'<div class="legend">{legend}</div>', unsafe_allow_html=True)


def _keep_choice(key: str, opts: list[str]) -> None:
    """Pilihan lama yang tidak ada lagi di daftar dikembalikan ke Semua."""
    if st.session_state.get(key, ALL) not in opts:
        st.session_state[key] = ALL


def _filters(negatives: pd.DataFrame, ctx: dict, codes: dict, show_names: bool,
             has_confidence: bool) -> dict:
    """Pilihan Lab dan Aslab hanya berisi yang punya komentar Negatif untuk pilihan di kirinya,
    supaya kombinasi yang dipilih tidak kosong."""
    with st.container(key="filters"):
        return _filter_controls(negatives, ctx, codes, show_names, has_confidence)


def _filter_controls(negatives: pd.DataFrame, ctx: dict, codes: dict, show_names: bool,
                     has_confidence: bool) -> dict:
    present = [key for key in ("praktikum", "lab", "aslab") if ctx[key]]
    cols = dict(zip(present, st.columns(3)))
    chosen = {}
    pool = negatives
    if ctx["praktikum"]:
        opts = [ALL] + sorted(pool["praktikum"].unique(), key=str.casefold)
        _keep_choice("f_praktikum", opts)
        chosen["praktikum"] = cols["praktikum"].selectbox(
            "Praktikum", opts, key="f_praktikum",
            format_func=lambda v: "Semua" if v == ALL else v)
        if chosen["praktikum"] != ALL:
            pool = pool[pool["praktikum"] == chosen["praktikum"]]
    if ctx["lab"]:
        labs = sorted(pool["lab"].unique(), key=lambda v: (not v.isdigit(), v.zfill(4)))
        _keep_choice("f_lab", [ALL] + labs)
        chosen["lab"] = cols["lab"].selectbox(
            "Lab", [ALL] + labs, key="f_lab", format_func=lambda v: "Semua" if v == ALL else v)
        if chosen["lab"] != ALL:
            pool = pool[pool["lab"] == chosen["lab"]]
    if ctx["aslab"]:
        by_code = {code: name for name, code in codes.items()}
        aslabs = [ALL] + sorted(pool["aslab_kode"].unique())
        _keep_choice("f_aslab", aslabs)
        chosen["aslab"] = cols["aslab"].selectbox(
            "Aslab", aslabs, key="f_aslab",
            format_func=lambda v: "Semua" if v == ALL else (by_code[v] if show_names else v))
    left, right = st.columns(2)
    # Centang tetap terlihat saat memakai InSet supaya pengguna tahu fiturnya ada, tetapi
    # dinonaktifkan karena kamus tidak punya angka keyakinan.
    review = left.checkbox(
        "Hanya yang perlu dibaca", key="f_review", disabled=not has_confidence,
        help=(("Tampilkan hanya komentar yang modelnya kurang yakin, yaitu keyakinan di bawah "
               f"{REVIEW_THRESHOLD:.1f}. Label komentar seperti ini paling mungkin keliru, jadi "
               "sebaiknya dibaca sendiri sebelum dipakai.").replace("0.6", "0,6")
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
    # data-label dipakai CSS di layar sempit, saat header tabel disembunyikan.
    body = []
    for _, r in rows.iterrows():
        cells = [f'<td class="text">{esc(r["teks_tampil"])}</td>']
        if ctx["praktikum"]:
            cells.append(f"<td>{esc(r['praktikum'])}</td>")
        if ctx["lab"]:
            cells.append(f'<td>{pill("Lab " + str(r["lab"]))}</td>')
        if ctx["aslab"]:
            cells.append(f'<td class="nowrap">{pill(r["aslab_tampil"])}</td>')
        if has_confidence:
            conf = f"{r['keyakinan']:.2f}".replace(".", ",")
            cells.append(f'<td class="num" data-label="keyakinan"><span class="conf">'
                         f'<i style="--w:{100 * r["keyakinan"]:.0f}%"></i>{conf}</span></td>')
            if show_flag:
                flag = '<span class="flag-pill">Perlu dibaca</span>' if r["perlu_dibaca"] else ""
                cells.append(f'<td class="flag">{flag}</td>')
        else:
            score = str(int(r["skor"])).replace("-", "−")
            cells.append(f'<td class="num" data-label="skor InSet">{score}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    # Tabel memanjang mengikuti halaman (tanpa wadah bergulir sendiri) supaya tidak ada dua
    # batang gulir; header tetap menempel di atas saat digulir.
    table = (f'<div class="table-wrap"><table class="neg-table"><thead><tr>{"".join(head)}'
             f'</tr></thead><tbody>{"".join(body)}</tbody></table></div>')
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
        out["keyakinan"] = results["keyakinan"].round(2)
        out["perlu_dibaca"] = results["perlu_dibaca"].map({True: "ya", False: ""})
    if method != "model":
        out["metode"] = "kamus InSet"
    if not show_names:
        out[text_col] = out[text_col].map(lambda t: mask_names(t, masker))
        if ctx["aslab"]:
            out[ctx["aslab"]] = out[ctx["aslab"]].str.strip().map(codes).fillna("")
    out = out.fillna({c: "" for c in ("label", "perlu_dibaca") if c in out})
    if out.empty:
        return
    if shown is None:
        label, suffix = "Unduh semua hasil (CSV)", "hasil_sentimen"
    else:
        label, suffix = f"Unduh {len(out)} komentar ini (CSV)", "komentar_negatif"
    st.download_button(label, out.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{Path(src_name).stem}_{suffix}.csv", mime="text/csv")


def page() -> None:
    setup_page()
    # Layar awal dan layar hasil punya slot sendiri. Slot yang tidak dipakai dikirim kosong,
    # sehingga isi layar sebelumnya langsung hilang. Tanpa ini, tombol data contoh dan
    # keterangannya tetap terlihat pudar di bawah bilah progres selama klasifikasi.
    start_slot, result_slot = st.empty(), st.empty()
    src = st.session_state.get("source")
    if src is None:
        with start_slot.container():
            _start_screen()
    else:
        with result_slot.container():
            _content(src)


def _content(src: dict) -> None:
    top = hero("Ringkasan masukan praktikan")
    with top:
        _file_line(src)
    try:
        if Path(src["name"]).suffix.lower() not in (".csv", ".txt"):
            raise CsvReadError(f"ekstensi {Path(src['name']).suffix}")
        df = read_csv(src["data"])
    except EmptyCsvError as err:
        print(f"CSV kosong: {err}")
        note("File ini belum berisi baris masukan. Pastikan sheet yang diekspor sudah berisi "
             "jawaban form, lalu unggah ulang.")
        return
    except CsvReadError as err:
        print(f"CSV gagal dibaca: {err}")
        note("File ini tidak bisa dibaca sebagai CSV. Pastikan file diekspor dari Google Sheets "
             "sebagai CSV, lalu unggah ulang.")
        return

    text_col = _choose_text_column(df)
    if not text_col:
        return
    ctx = find_context_columns(df)
    missing = _missing_note(ctx)
    if missing:
        caption(missing)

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
    view["teks_tampil"] = [mask_names(t, masker).replace(NAME_TOKEN, NAME_TOKEN_SHOWN)
                           for t in df.loc[rows, text_col].str.strip()]
    for key in ("praktikum", "lab"):
        if ctx[key]:
            view[key] = df.loc[rows, ctx[key]].str.strip()
    if ctx["aslab"]:
        view["aslab"] = df.loc[rows, ctx["aslab"]].str.strip()
        view["aslab_kode"] = view["aslab"].map(codes)
        view["aslab_tampil"] = view["aslab"] if show_names else view["aslab_kode"]

    with top:
        _numbers_line(view, skipped)

    has_confidence = bool(results["keyakinan"].notna().any())
    negatives = view[view["label"] == "Negatif"]
    negatives = (negatives.sort_values("keyakinan", ascending=False) if has_confidence
                 else negatives.sort_values("skor", kind="stable"))
    if negatives.empty:
        section("Kritik yang paling jelas", "Tidak ada komentar Negatif di file ini.")
    else:
        section("Kritik yang paling jelas",
                "Tiga komentar Negatif dengan keyakinan model tertinggi." if has_confidence
                else "Tiga komentar dengan skor InSet paling negatif.")
    # Komentar kembar (mis. dari praktikan berbeda) hanya dikutip sekali.
    best = negatives.drop_duplicates("teks_tampil").head(3)
    if not best.empty:
        for col, (_, row) in zip(st.columns(3, gap="medium"), best.iterrows()):
            with col:
                quote(row["teks_tampil"], _meta(row, ctx), clamp=True)
    st.write("")

    if ctx["praktikum"]:
        with card("chart"):
            section("Praktikum mana yang paling banyak menerima kritik?",
                    "Diurutkan dari persentase komentar Negatif tertinggi.")
            _chart(view)

    if negatives.empty:
        _download(df, results, text_col, ctx, codes, masker, show_names, clf.method, src["name"])
        return
    with card("table"):
        section("Semua komentar Negatif", "Saring per praktikum, lab, atau aslab.")
        chosen = _filters(negatives, ctx, codes, show_names, has_confidence)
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
