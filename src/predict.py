"""Prediksi sentimen dengan model IndoBERTweet hasil fine-tuning."""


def predict(texts: list[str]) -> list[dict]:
    """Mengembalikan satu dict untuk setiap teks:

    {"label": "Negatif", "confidence": 0.87,
     "probs": {"Positif": 0.05, "Netral": 0.08, "Negatif": 0.87}}
    """
    raise NotImplementedError
