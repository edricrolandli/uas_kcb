"""Baseline sentimen berbasis kamus InSet (tanpa training).

Aturan (rancangan proyek bagian 7.3): skor komentar = jumlah bobot kata/frasa
yang cocok di kamus; skor > 0 Positif, skor < 0 Negatif, skor = 0 Netral.

Kamus InSet TIDAK disimpan di repo (repositori resminya tidak memuat lisensi).
File diunduh saat dijalankan ke folder lokal INSET_LEXICON_PATH
(default: data/inset), yang harus ada di .gitignore.

Sumber: https://github.com/fajri91/InSet
Koto, F. & Rahmaningtyas, G. Y. (2017). InSet Lexicon: Evaluation of a Word
List for Indonesian Sentiment Analysis in Microblogs. IALP 2017.

Contoh pemakaian:
    from inset_baseline import ensure_lexicon, load_lexicon, predict_labels
    lexicon = load_lexicon(ensure_lexicon())
    predict_labels(["contoh kalimat"], lexicon)

Dari terminal:
    python src/inset_baseline.py --text "contoh kalimat"
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import urllib.request
from pathlib import Path

INSET_LEXICON_PATH = os.environ.get("INSET_LEXICON_PATH", "data/inset")

# Commit dan hash dikunci supaya hasil baseline bisa diulang.
INSET_COMMIT = "9cb9d2971c575d64f4f0ed13c35048095f072a5b"
INSET_URL = "https://raw.githubusercontent.com/fajri91/InSet/{commit}/{name}"
LEXICON_FILES = {
    "positive.tsv": "4d0dc2a6b2fe88a438fe5a61663f45c5cf60ebaeb019d4ca4d31c3315121c2ae",
    "negative.tsv": "b8d4b231077967d07ae07014b9dcea255301c2b17a2452c215e3d810a4ba3be4",
}

LABEL_POSITIVE = "Positif"
LABEL_NEUTRAL = "Netral"
LABEL_NEGATIVE = "Negatif"


def ensure_lexicon(lexicon_dir: str | Path = INSET_LEXICON_PATH) -> Path:
    """Unduh file kamus yang belum ada, lalu verifikasi isinya."""
    lexicon_dir = Path(lexicon_dir)
    lexicon_dir.mkdir(parents=True, exist_ok=True)
    for name, expected in LEXICON_FILES.items():
        target = lexicon_dir / name
        if target.exists():
            data = target.read_bytes()
        else:
            url = INSET_URL.format(commit=INSET_COMMIT, name=name)
            with urllib.request.urlopen(url, timeout=30) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Checksum {name} tidak cocok. Hapus {target} lalu coba lagi.")
        if not target.exists():
            target.write_bytes(data)
    return lexicon_dir


def load_lexicon(lexicon_dir: str | Path = INSET_LEXICON_PATH) -> dict[str, int]:
    """Muat positive.tsv dan negative.tsv dari folder lokal.

    Kata yang ada di kedua file mendapat jumlah kedua bobotnya. Jika sebuah
    kata muncul dua kali dalam satu file, entri pertama yang dipakai.
    """
    lexicon: dict[str, int] = {}
    for name in LEXICON_FILES:
        path = Path(lexicon_dir) / name
        if not path.is_file():
            raise FileNotFoundError(
                f"Kamus InSet tidak ditemukan: {path}. Jalankan ensure_lexicon() "
                "atau atur variabel INSET_LEXICON_PATH."
            )
        entries: dict[str, int] = {}
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE)
            for row in reader:
                term = " ".join(row["word"].lower().split())
                entries.setdefault(term, int(row["weight"]))
        for term, weight in entries.items():
            lexicon[term] = lexicon.get(term, 0) + weight
    return lexicon


def clean_text(text: object) -> str:
    """Pembersihan sederhana: huruf kecil, buang URL, mention, token [..], tanda baca."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"https?://\S+|www\.\S+|@\w+|\[[^\]]*\]", " ", text)
    text = re.sub(r"[^a-z\s-]", " ", text)
    return " ".join(text.split())


def _shorten_repeats(token: str, lexicon: dict[str, int]) -> str:
    """Pendekkan huruf berulang hanya jika kata aslinya tidak ada di kamus."""
    if token in lexicon:
        return token
    # "kerennn" -> "keren"; kata sah seperti "maaf" aman karena dicek dulu di atas.
    short = re.sub(r"([a-z])\1+", r"\1", token)
    return short if short in lexicon else token


def match_terms(text: object, lexicon: dict[str, int]) -> list[tuple[str, int]]:
    """Cocokkan teks dengan kamus; frasa terpanjang didahulukan."""
    tokens = [_shorten_repeats(t, lexicon) for t in clean_text(text).split()]
    longest = max((term.count(" ") + 1 for term in lexicon), default=1)
    matches: list[tuple[str, int]] = []
    i = 0
    while i < len(tokens):
        for size in range(min(longest, len(tokens) - i), 0, -1):
            term = " ".join(tokens[i : i + size])
            if term in lexicon:
                matches.append((term, lexicon[term]))
                i += size
                break
        else:
            i += 1
    return matches


def score_text(text: object, lexicon: dict[str, int]) -> int:
    """Jumlah bobot semua kata/frasa yang cocok."""
    return sum(weight for _, weight in match_terms(text, lexicon))


def score_to_label(score: int) -> str:
    """Petakan skor ke label proyek."""
    if score > 0:
        return LABEL_POSITIVE
    if score < 0:
        return LABEL_NEGATIVE
    return LABEL_NEUTRAL


def predict_labels(texts, lexicon: dict[str, int]) -> list[str]:
    """Label untuk sekumpulan teks (list atau pandas Series)."""
    return [score_to_label(score_text(text, lexicon)) for text in texts]


def main() -> None:
    parser = argparse.ArgumentParser(description="Baseline sentimen InSet")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="satu komentar")
    source.add_argument("--csv", help="file CSV masukan (jangan taruh data asli di repo)")
    parser.add_argument("--text-col", default="masukan")
    parser.add_argument("--out", help="CSV hasil; wajib jika memakai --csv")
    args = parser.parse_args()
    if args.csv and not args.out:
        parser.error("--csv memerlukan --out")

    lexicon = load_lexicon(ensure_lexicon())

    if args.text is not None:
        score = score_text(args.text, lexicon)
        print(f"label={score_to_label(score)} score={score}")
        return

    with open(args.csv, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        if args.text_col not in fields:
            parser.error(f"kolom '{args.text_col}' tidak ada; kolom tersedia: {fields}")
        rows = list(reader)
    for row in rows:
        row["inset_score"] = score_text(row[args.text_col], lexicon)
        row["inset_label"] = score_to_label(row["inset_score"])
    with open(args.out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[*fields, "inset_score", "inset_label"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} baris ditulis ke {args.out}")


if __name__ == "__main__":
    main()
