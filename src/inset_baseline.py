"""Baseline klasifikasi sentimen dengan kamus InSet, tanpa pelatihan.

Skor di atas 0 menjadi Positif, di bawah 0 menjadi Negatif, dan sama dengan 0 menjadi Netral.
"""


def predict_inset(texts: list[str]) -> list[dict]:
    """Mengembalikan satu dict untuk setiap teks, dengan format yang sama seperti src.predict.predict:

    {"label": "Negatif", "confidence": 0.87,
     "probs": {"Positif": 0.05, "Netral": 0.08, "Negatif": 0.87}}
    """
    raise NotImplementedError
