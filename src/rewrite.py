"""Query rewriting: turn everyday wording into the words a paper would use.

Try it:  python src/rewrite.py "Why does the program forget old things when it learns new ones?"
"""

import sys

from openai import APIConnectionError, NotFoundError, OpenAI

from answer import API_KEY, BASE_URL, MODEL, REASONING, explain_error
from hybrid_search import CANDIDATES, merge_rankings
from keyword_search import load_chunks

# The examples come from unrelated topics on purpose. Using test questions here would be cheating.
PROMPT = """You help search a small collection of research papers:
{papers}

Rewrite the question below the way a research paper would describe the same thing. \
Use the technical terms an expert would use, and include likely synonyms. \
Keep every name, number and dataset from the question. Do not answer the question.
Reply with one line of at most 40 words and nothing else.

Examples:
Question: Why does the program forget old things when it learns new ones?
Rewrite: catastrophic forgetting in continual learning, interference, loss of previously learned tasks, weight overwriting

Question: How do they stop the model from just memorising the examples?
Rewrite: overfitting prevention, regularization, dropout, weight decay, early stopping, generalization

Question: {question}
Rewrite:"""


class Rewriter:
    def __init__(self, chunks: list[dict]):
        names = sorted({c["source"] for c in chunks})
        # "bow_pooling_point_clouds.pdf" -> "- bow pooling point clouds"
        self.papers = "\n".join("- " + n.removesuffix(".pdf").replace("_", " ") for n in names)
        self.llm = OpenAI(base_url=BASE_URL, api_key=API_KEY, timeout=300)

    def rewrite(self, question: str) -> str:
        response = self.llm.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": PROMPT.format(papers=self.papers, question=question)}],
            temperature=0,
            max_tokens=200,
            reasoning_effort=REASONING,
        )
        text = " ".join((response.choices[0].message.content or "").split())
        return text or question  # if the LLM returns nothing, fall back to the original


def search_many(searchers: list, questions: list[str], top_k: int) -> list[dict]:
    """Search every version of the question with every method, then merge all the rankings."""
    rankings = [s.search(q, top_k=CANDIDATES) for q in questions for s in searchers]
    return merge_rankings(rankings)[:top_k]


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python src/rewrite.py "your question"')
        return
    try:
        print(Rewriter(load_chunks()).rewrite(" ".join(sys.argv[1:])))
    except (APIConnectionError, NotFoundError) as error:
        print(explain_error(error))


if __name__ == "__main__":
    main()
