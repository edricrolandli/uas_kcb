"""Pembersihan teks komentar sebelum diklasifikasikan.

Langkahnya: huruf kecil, nama dan panggilan aslab diganti token [aslab],
huruf berulang dipendekkan, slang dinormalisasi, dan emoji diubah menjadi teks.
Stemming dan penghapusan stopword tidak dilakukan.
"""


def clean_text(text: str, aslab_names: list[str]) -> str:
    """Membersihkan satu komentar."""
    raise NotImplementedError
