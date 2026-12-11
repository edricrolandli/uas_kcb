"""Membaca file feedback, mengenali kolom, dan menyiapkan ringkasan."""

import io
import re

import pandas as pd

from src.preprocess import NameMasker

LABELS = ["Negatif", "Netral", "Positif"]
REVIEW_THRESHOLD = 0.6

# Nama kolom di file dibandingkan setelah huruf kecil dan tanpa spasi/garis bawah.
CONTEXT_COLUMNS = {
    "praktikum": ["matapraktikum", "praktikum", "matakuliah", "kodemk"],
    "lab": ["lab", "laboratorium", "kelas"],
    "aslab": ["aslab", "asisten", "asistenlaboratorium", "namaaslab"],
}
TEXT_COLUMN_NAMES = ["masukan", "komentar", "saran", "feedback"]


class CsvReadError(Exception):
    pass


class EmptyCsvError(CsvReadError):
    """File terbaca sebagai CSV tetapi belum berisi baris data."""


def _guess_sep(data: bytes) -> str:
    """Pemisah ditebak dari baris header saja. Penebak bawaan pandas (sep=None) bisa memilih
    huruf sebagai pemisah, misalnya header tunggal "Masukan" terpecah menjadi "M", "suk", "n"."""
    header = data.lstrip(b"\xef\xbb\xbf").split(b"\n", 1)[0]
    counts = {sep: header.count(sep.encode()) for sep in (",", ";", "\t")}
    best = max(counts, key=counts.get)
    return best if counts[best] else ","


def _norm(name: str) -> str:
    return re.sub(r"[\s_]+", "", str(name).strip().lower())


def read_csv(data: bytes) -> pd.DataFrame:
    """Membaca CSV ekspor Google Sheets. Pemisah koma atau titik koma dikenali otomatis."""
    if not data.strip():
        raise EmptyCsvError("file kosong")
    if any(b < 9 or 13 < b < 32 for b in data[:2048]):
        raise CsvReadError("bukan file teks")
    sep = _guess_sep(data)
    last_error = None
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            df = pd.read_csv(io.BytesIO(data), sep=sep, engine="python",
                             encoding=encoding, dtype=str, keep_default_na=False)
            break
        except UnicodeDecodeError as err:
            last_error = err
        except Exception as err:  # pandas melempar banyak jenis galat untuk file rusak
            raise CsvReadError(str(err)) from err
    else:
        raise CsvReadError(str(last_error))
    if df.empty or len(df.columns) == 0:
        raise EmptyCsvError("tidak ada baris data")
    df.columns = [str(c).strip() for c in df.columns]
    return df


def find_text_column(df: pd.DataFrame) -> str | None:
    """Hanya nama yang persis cocok yang diterima; kolom seperti
    "Sembunyikan masukan dari laporan" tidak boleh terpilih."""
    for wanted in TEXT_COLUMN_NAMES:
        for col in df.columns:
            if _norm(col) == wanted:
                return col
    return None


def find_context_columns(df: pd.DataFrame) -> dict[str, str | None]:
    found = {}
    for key, aliases in CONTEXT_COLUMNS.items():
        found[key] = next((c for a in aliases for c in df.columns if _norm(c) == a), None)
    return found


def aslab_codes(names: pd.Series) -> dict[str, str]:
    """Kode berurutan menurut abjad nama, jadi sama setiap kali file yang sama diunggah."""
    unique = sorted({n.strip() for n in names if str(n).strip()}, key=str.casefold)
    width = max(2, len(str(len(unique))))
    return {name: f"Aslab-{i:0{width}d}" for i, name in enumerate(unique, 1)}


def mask_names(text: str, masker: NameMasker | None) -> str:
    return masker(text) if masker else text


def proportions_by(results: pd.DataFrame, column: str) -> pd.DataFrame:
    """Jumlah dan persen setiap label per nilai kolom, urut dari persen Negatif terbesar."""
    counts = (results.groupby([column, "label"]).size()
              .unstack(fill_value=0).reindex(columns=LABELS, fill_value=0))
    total = counts.sum(axis=1)
    long = counts.stack().rename("jumlah").reset_index()
    long["total"] = long[column].map(total)
    long["persen"] = long["jumlah"] / long["total"]
    neg_share = (counts["Negatif"] / total).rename("persen_negatif")
    long = long.merge(neg_share, left_on=column, right_index=True)
    return long.sort_values(["persen_negatif", column], ascending=[False, True])
