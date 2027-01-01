"""Stage 6: a reranker reads the question and each candidate chunk TOGETHER.

Try it:  python src/rerank.py "How much smaller does the network get?"
"""

import sys

from sentence_transformers import CrossEncoder

from hybrid_search import HybridSearch
from keyword_search import KeywordSearch, load_chunks
from meaning_search import MeaningSearch

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L6-v2"
CANDIDATES = 20  # more = better chance the right chunk is included, but slower


class RerankedSearch:
    def __init__(self, first_stage):
        self.first_stage = first_stage  # any searcher with a .search() method
        self.model = CrossEncoder(MODEL_NAME)

    def search(self, question: str, top_k: int = 4) -> list[dict]:
        # Step 1: fast search finds 20 candidates.
        candidates = self.first_stage.search(question, top_k=CANDIDATES)
        # Step 2: the slow, careful model scores every (question, chunk) pair.
        pairs = [(question, c["text"]) for c in candidates]
        scores = self.model.predict(pairs, show_progress_bar=False)
        reranked = [{**c, "score": float(s)} for c, s in zip(candidates, scores)]
        reranked.sort(key=lambda c: c["score"], reverse=True)
        return reranked[:top_k]


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python src/rerank.py "your question"')
        return
    question = " ".join(sys.argv[1:])
    chunks = load_chunks()
    searcher = RerankedSearch(HybridSearch([KeywordSearch(chunks), MeaningSearch(chunks)]))
    for rank, hit in enumerate(searcher.search(question), start=1):
        print(f"{rank}. [{hit['source']}, page {hit['page']}]  score {hit['score']:.2f}")
        print(f"   {hit['text'][:200]}...\n")


if __name__ == "__main__":
    main()
