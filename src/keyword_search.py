"""Stage 3: keyword search with BM25.

Try it:  python src/keyword_search.py "How slow is GHS compared with max pooling?"
"""

import json
import re
import sys
from pathlib import Path

from rank_bm25 import BM25Okapi

CHUNKS_FILE = Path("index/chunks.jsonl")

# Very common words that say nothing about the topic of a question.
STOPWORDS = set(
    "a an and are as at be by did do does for from how in is it its of on or "
    "that the this to was were what when where which who why with".split()
)


def load_chunks() -> list[dict]:
    with CHUNKS_FILE.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def tokenize(text: str) -> list[str]:
    """'How slow is GHS-based pooling?' -> ['slow', 'ghs', 'based', 'pooling']"""
    # Keep decimals such as 77.92 in one piece; otherwise take runs of letters/digits.
    words = re.findall(r"\d+\.\d+|\w+", text.lower())
    return [w for w in words if w not in STOPWORDS]


class KeywordSearch:
    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        self.bm25 = BM25Okapi([tokenize(c["text"]) for c in chunks])

    def search(self, question: str, top_k: int = 4) -> list[dict]:
        """Return the top_k best chunks, best first, each with a 'score'."""
        scores = self.bm25.get_scores(tokenize(question))
        best = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [{**self.chunks[i], "score": float(scores[i])} for i in best[:top_k]]


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python src/keyword_search.py "your question"')
        return
    question = " ".join(sys.argv[1:])
    print("Search words:", tokenize(question), "\n")
    for rank, hit in enumerate(KeywordSearch(load_chunks()).search(question), start=1):
        print(f"{rank}. [{hit['source']}, page {hit['page']}]  score {hit['score']:.2f}")
        print(f"   {hit['text'][:200]}...\n")


if __name__ == "__main__":
    main()
