"""Memilih cara klasifikasi yang tersedia dan menjalankannya per batch.

Urutannya: model IndoBERTweet (src.predict), lalu kamus InSet (src.inset_baseline)
selama fungsi predict belum diisi.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from functools import lru_cache

from src import inset_baseline, predict, preprocess

BATCH_SIZE = 32


class ModelUnavailable(Exception):
    """Fungsi prediksi sudah ada, tetapi model atau kamusnya gagal dimuat."""

    def __init__(self, method: str, detail: str):
        super().__init__(f"{method}: {detail}")
        self.method = method


@lru_cache(maxsize=1)
def _inset_lexicon() -> dict[str, int]:
    return inset_baseline.load_lexicon(inset_baseline.ensure_lexicon())


def predict_inset(texts: list[str]) -> list[dict]:
    """InSet tidak punya probabilitas, jadi confidence dan probs bernilai None.

    Sebagai gantinya ada skor (jumlah bobot) dan daftar kata yang cocok beserta bobotnya.
    """
    lexicon = _inset_lexicon()
    out = []
    for text in texts:
        terms = inset_baseline.match_terms(text, lexicon)
        score = sum(weight for _, weight in terms)
        out.append({"label": inset_baseline.score_to_label(score), "confidence": None,
                    "probs": None, "score": score, "terms": terms})
    return out


@dataclass(frozen=True)
class Classifier:
    method: str  # "model" atau "inset"
    predict: Callable[[list[str]], list[dict]]


def load_classifier() -> Classifier:
    candidates = [
        ("model", lambda texts: predict.predict(texts)),
        ("inset", predict_inset),
    ]
    for method, fn in candidates:
        try:
            fn(["tes"])
        except NotImplementedError:
            continue
        except Exception as err:
            raise ModelUnavailable(method, repr(err)) from err
        return Classifier(method, fn)
    raise ModelUnavailable("model", "belum ada fungsi prediksi yang terisi")


def prepare(texts: list[str], aslab_names: list[str]) -> list[str]:
    """Preprocessing yang sama dengan saat training."""
    return [preprocess.clean_text(t, aslab_names) for t in texts]


def classify_in_batches(clf: Classifier, texts: list[str],
                        aslab_names: list[str]) -> Iterator[tuple[int, list[dict]]]:
    """Menghasilkan (jumlah selesai, hasil batch) supaya halaman bisa menggerakkan progress bar."""
    cleaned = prepare(texts, aslab_names)
    done = 0
    for start in range(0, len(cleaned), BATCH_SIZE):
        batch = cleaned[start:start + BATCH_SIZE]
        out = clf.predict(batch)
        done += len(batch)
        yield done, out
