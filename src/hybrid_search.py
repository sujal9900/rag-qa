"""Stage 5: hybrid search = keyword search + meaning search.

Try it:  python src/hybrid_search.py "How much smaller does the network get?"
"""

import sys

from keyword_search import KeywordSearch, load_chunks
from meaning_search import MeaningSearch

CANDIDATES = 20  # how many chunks to take from each method before merging
RRF_K = 60       # the usual value; larger = less difference between rank 1 and rank 10


def merge_rankings(rankings: list[list[dict]]) -> list[dict]:
    """Reciprocal Rank Fusion: each list gives a chunk 1 / (RRF_K + rank) points.

    Only positions are used, never the raw scores, because a BM25 score
    (like 14.2) and a cosine similarity (like 0.71) can't be compared.
    """
    points = {}
    chunk_by_id = {}
    for ranking in rankings:
        for rank, chunk in enumerate(ranking, start=1):
            points[chunk["id"]] = points.get(chunk["id"], 0) + 1 / (RRF_K + rank)
            chunk_by_id[chunk["id"]] = chunk
    best = sorted(points, key=points.get, reverse=True)
    return [{**chunk_by_id[i], "score": points[i]} for i in best]


class HybridSearch:
    def __init__(self, searchers: list):
        self.searchers = searchers

    def search(self, question: str, top_k: int = 4) -> list[dict]:
        rankings = [s.search(question, top_k=CANDIDATES) for s in self.searchers]
        return merge_rankings(rankings)[:top_k]


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python src/hybrid_search.py "your question"')
        return
    question = " ".join(sys.argv[1:])
    chunks = load_chunks()
    hybrid = HybridSearch([KeywordSearch(chunks), MeaningSearch(chunks)])
    for rank, hit in enumerate(hybrid.search(question), start=1):
        print(f"{rank}. [{hit['source']}, page {hit['page']}]  score {hit['score']:.4f}")
        print(f"   {hit['text'][:200]}...\n")


if __name__ == "__main__":
    main()
