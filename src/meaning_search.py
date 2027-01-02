"""Stage 4: meaning search with embeddings.

Try it:  python src/meaning_search.py "Why does moving a picture change the prediction?"
The first run downloads the model and embeds every chunk. Later runs are quick.
"""

import hashlib
import sys
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from keyword_search import load_chunks

MODEL_NAME = "BAAI/bge-small-en-v1.5"
CACHE_FILE = Path("index/embeddings.npz")

# This model was trained with this sentence in front of questions (not in front of chunks).
QUESTION_PREFIX = "Represent this sentence for searching relevant passages: "


def fingerprint(texts: list[str]) -> str:
    """A short code that changes whenever the chunks or the model change."""
    return hashlib.sha256("\n".join([MODEL_NAME, *texts]).encode("utf-8")).hexdigest()


class MeaningSearch:
    def __init__(self, chunks: list[dict], model=None, vectors: np.ndarray | None = None):
        """Pass model and vectors when you already have them (documents.py does)."""
        self.chunks = chunks
        self.model = model or SentenceTransformer(MODEL_NAME)
        self.vectors = vectors if vectors is not None else self._load_or_build([c["text"] for c in chunks])

    def _load_or_build(self, texts: list[str]) -> np.ndarray:
        """Use the saved vectors if they still match the chunks, otherwise make new ones."""
        code = fingerprint(texts)
        if CACHE_FILE.exists():
            with np.load(CACHE_FILE) as saved:
                if str(saved["fingerprint"]) == code:
                    return saved["vectors"]

        # The model ignores everything after its token limit, so count affected chunks.
        limit = self.model.max_seq_length
        lengths = [len(ids) for ids in self.model.tokenizer(texts, verbose=False)["input_ids"]]
        too_long = sum(n > limit for n in lengths)
        print(f"Embedding {len(texts)} chunks ({too_long} are over the {limit}-token limit)...")

        vectors = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=True)
        np.savez(CACHE_FILE, vectors=vectors, fingerprint=code)
        return vectors

    def search(self, question: str, top_k: int = 4) -> list[dict]:
        """Return the top_k best chunks, best first, each with a 'score'."""
        question_vector = self.model.encode(QUESTION_PREFIX + question, normalize_embeddings=True)
        # One similarity per chunk. All vectors have length 1, so this is cosine similarity.
        scores = self.vectors @ question_vector
        best = np.argsort(-scores)[:top_k]
        return [{**self.chunks[i], "score": float(scores[i])} for i in best]


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python src/meaning_search.py "your question"')
        return
    question = " ".join(sys.argv[1:])
    for rank, hit in enumerate(MeaningSearch(load_chunks()).search(question), start=1):
        print(f"{rank}. [{hit['source']}, page {hit['page']}]  score {hit['score']:.3f}")
        print(f"   {hit['text'][:200]}...\n")


if __name__ == "__main__":
    main()
