"""Prediksi sentimen dengan model IndoBERTweet hasil fine-tuning.

Model dibaca dari models/indobertweet_final/ (tidak masuk repo; unduh isi folder Drive
03_model/indobertweet_final/). Lokasinya bisa diganti lewat variabel lingkungan KCB_MODEL_DIR.

Teks yang masuk harus sudah dibersihkan dengan src.preprocess.clean_text, sama seperti saat
training. Aplikasi melakukannya di src.classifier.prepare.

Dari terminal (di folder repo, teks belum dibersihkan):
    python -m src.predict "penjelasannya terlalu cepat bang"
"""

from __future__ import annotations

import json
import os
from pathlib import Path

MODEL_DIR = Path(os.environ.get(
    "KCB_MODEL_DIR", Path(__file__).resolve().parent.parent / "models" / "indobertweet_final"))
BATCH_SIZE = 32

_cache: dict = {}


def is_model_available(model_dir: str | Path | None = None) -> bool:
    folder = Path(model_dir) if model_dir else MODEL_DIR
    return (folder / "kcb_config.json").is_file() and (folder / "config.json").is_file()


def _load(model_dir: str | Path | None):
    folder = Path(model_dir) if model_dir else MODEL_DIR
    key = str(folder.resolve())
    if key in _cache:
        return _cache[key]
    if not is_model_available(folder):
        # NotImplementedError membuat aplikasi memakai InSet sampai model diunduh.
        raise NotImplementedError(f"Model belum ada di {folder}")

    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    config = json.loads((folder / "kcb_config.json").read_text(encoding="utf-8"))
    if config.get("smoke"):
        raise RuntimeError(f"{folder} berisi model uji alur (SMOKE), bukan model final.")
    if config.get("preprocess_source") != "src.preprocess":
        raise RuntimeError(f"Model dilatih dengan preprocessing '{config.get('preprocess_source')}', "
                           "bukan src.preprocess. Latih ulang dengan notebook 02.")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(folder)
    model = AutoModelForSequenceClassification.from_pretrained(folder).to(device).eval()
    _cache[key] = (tokenizer, model, config["labels"], config["max_len"], device)
    return _cache[key]


def predict(texts: list[str], model_dir: str | Path | None = None) -> list[dict]:
    """Mengembalikan satu dict untuk setiap teks:

    {"label": "Negatif", "confidence": 0.87,
     "probs": {"Positif": 0.05, "Netral": 0.08, "Negatif": 0.87}}
    """
    texts = [t if isinstance(t, str) else "" for t in texts]
    if not texts:
        return []
    tokenizer, model, labels, max_len, device = _load(model_dir)

    import torch

    results = []
    with torch.inference_mode():
        for start in range(0, len(texts), BATCH_SIZE):
            batch = tokenizer(texts[start:start + BATCH_SIZE], truncation=True, max_length=max_len,
                              padding=True, return_tensors="pt").to(device)
            for row in torch.softmax(model(**batch).logits, dim=-1).tolist():
                top = max(range(len(row)), key=row.__getitem__)
                results.append({"label": labels[top], "confidence": row[top],
                                "probs": dict(zip(labels, row))})
    return results


if __name__ == "__main__":
    import sys

    from src.preprocess import clean_text

    if len(sys.argv) < 2:
        sys.exit('Pemakaian: python -m src.predict "teks komentar"')
    for text, result in zip(sys.argv[1:], predict([clean_text(t, []) for t in sys.argv[1:]])):
        print(f"{result['label']} ({result['confidence']:.2f})  {text}")
