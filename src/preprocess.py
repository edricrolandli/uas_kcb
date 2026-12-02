"""Pembersihan teks komentar sebelum diklasifikasikan.

Langkahnya: huruf berulang dipendekkan, nama dan panggilan aslab diganti token [aslab],
huruf kecil, kata ulang berangka ("cepat2") ditulis penuh, slang dinormalisasi, lalu emoji
diubah menjadi teks. Stemming dan penghapusan stopword tidak dilakukan karena kata seperti
"tidak" dan "kurang" menentukan sentimen.

Fungsi yang sama dipakai saat training dan di aplikasi, jadi perubahan di sini perlu
diikuti dengan training ulang.
"""

import re
from difflib import SequenceMatcher
from functools import lru_cache

import emoji

from src.slang_dict import SLANG

_ELONGATED = re.compile(r"([^\W\d_])\1{2,}")
_REDUP_DIGIT = re.compile(r"(?<![\w\[])([^\W\d_]{2,})2(?!\w)")
_REDUP_QUOTE = re.compile(r'(?<![\w\["])([^\W\d_]{2,})"(?=[\s.,!?;:)]|$)')
_WORD = re.compile(r"(?<![\w\[])([^\W\d_]+)(?![\w\]])")
_EMOJI_NAME = re.compile(r"<emoji:([^>]+)>")
_SPACES = re.compile(r"\s+")

HONORIFICS = (r"(?:bang|bg|bng|abang|kak|ka|kk|kaka|kakak|mas|mba|mbak|bro|ko|koh|ci|cik)")
_AFTER_HONORIFIC = re.compile(rf"(?<!\w)({HONORIFICS})(\s+)([A-Za-z]+)(?!\w)", flags=re.I)


class NameMasker:
    """Menyamarkan nama aslab yang ditulis praktikan di dalam komentar.

    Dua lapis: (1) nama lengkap dan setiap bagian nama (minimal 3 huruf) di kolom Aslab;
    (2) kata setelah sapaan (bang, kak, dan sejenisnya) yang mirip bagian nama, untuk
    menangkap panggilan seperti singkatan nama. Panggilan yang tidak mirip nama sama
    sekali masih bisa lolos.
    """

    def __init__(self, names: list[str]):
        parts = set()
        for name in names:
            name = name.strip()
            if not name or re.fullmatch(r"aslab-\d+", name, flags=re.I):
                continue
            parts.add(name)
            parts.update(p for p in re.split(r"\s+", name) if len(p) >= 3 and p.isalpha())
        self.parts = {p.lower() for p in parts if " " not in p}
        alternation = "|".join(re.escape(p) for p in sorted(parts, key=len, reverse=True))
        self.pattern = (re.compile(rf"(?<!\w)(?:{alternation})(?!\w)", flags=re.I)
                        if parts else None)

    def _like_name(self, word: str) -> bool:
        w = re.sub(r"(\w)\1+$", r"\1", word.lower())  # huruf akhir berulang: "edd" -> "ed"
        if len(w) < 2:
            return False
        # Rasio 0,8 menangkap salah ketik satu huruf pada nama panjang ("endric" -> "edric").
        return any(p.startswith(w) or (len(w) >= 3 and w in p)
                   or (len(w) >= 4 and p[:3] == w[:3] and abs(len(w) - len(p)) <= 1)
                   or (len(w) >= 5 and len(p) >= 5
                       and SequenceMatcher(None, w, p).ratio() >= 0.8)
                   for p in self.parts)

    def __call__(self, text: str) -> str:
        if self.pattern is None:
            return text
        text = self.pattern.sub("[aslab]", text)
        return _AFTER_HONORIFIC.sub(
            lambda m: m.group(1) + m.group(2) + ("[aslab]" if self._like_name(m.group(3))
                                                 else m.group(3)), text)


@lru_cache(maxsize=8)
def _masker(names: tuple[str, ...]) -> NameMasker:
    return NameMasker(list(names))


def _expand_quote_redup(text: str) -> str:
    """'tanya"' -> 'tanya tanya', kecuali tanda kutip itu menutup kutipan yang sudah dibuka."""
    out, last, scan, quote_open = [], 0, 0, False
    for m in _REDUP_QUOTE.finditer(text):
        quote_open ^= text.count('"', scan, m.start()) % 2 == 1
        scan = m.end()
        if quote_open:
            quote_open = False
            continue
        out.append(text[last:m.start()])
        out.append(f"{m.group(1)} {m.group(1)}")
        last = m.end()
    out.append(text[last:])
    return "".join(out)


def _emoji_to_text(text: str) -> str:
    text = emoji.demojize(text, language="id", delimiters=(" <emoji:", "> "))
    return _EMOJI_NAME.sub(lambda m: m.group(1).replace("_", " "), text)


def clean_text(text: str, aslab_names: list[str]) -> str:
    """Membersihkan satu komentar. Teks kosong atau bukan string menjadi ''."""
    if not isinstance(text, str):
        return ""
    text = _ELONGATED.sub(r"\1", text)
    text = _masker(tuple(aslab_names))(text)
    text = text.lower()
    text = _REDUP_DIGIT.sub(r"\1 \1", text)
    text = _expand_quote_redup(text)
    text = _WORD.sub(lambda m: SLANG.get(m.group(1), m.group(1)), text)
    text = _emoji_to_text(text)
    return _SPACES.sub(" ", text).strip()
