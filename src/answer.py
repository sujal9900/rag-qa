"""Stage 7: answer a question from the papers, with page citations.

Try it:  python src/answer.py "How much smaller does PHP make the network?"
"""

import os
import re
import sys
from dataclasses import dataclass

from dotenv import load_dotenv
from openai import APIConnectionError, NotFoundError, OpenAI

from hybrid_search import HybridSearch
from keyword_search import KeywordSearch, load_chunks
from meaning_search import MeaningSearch

load_dotenv()  # reads .env if there is one
BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.getenv("LLM_MODEL", "rag-qwen")
API_KEY = os.getenv("LLM_API_KEY", "ollama")  # Ollama ignores it, but the library wants one
REASONING = os.getenv("LLM_REASONING", "none")  # "none" = answer directly, without thinking first

TOP_K = 8
REFUSAL = "NOT_IN_PAPERS"

PAPERS = ("research papers", "paper")  # how the prompt describes the five papers
DOCUMENTS = ("documents", "document")  # ...and documents that the user uploaded


def system_prompt(about: tuple[str, str]) -> str:
    many, one = about
    return f"""You answer questions about {many} using ONLY the numbered excerpts you are given.

Rules:
1. After every fact, cite the excerpt it came from, like [S2] or [S1][S5]. \
Every sentence needs a citation. Other bracketed numbers, like [58], are the {one}s' own references: never copy them.
2. Each excerpt says which {one} it is from. If the question is about one {one} or method, \
do not answer with facts that belong to a different one.
3. Before using a number from a table, check that it belongs to the right dataset, model and method. \
Copy numbers exactly. "^" marks a superscript, so 0.2^3 means 0.2 cubed.
4. If the question has several parts, answer every part.
5. If the excerpts do not contain the answer, reply with exactly {REFUSAL} and nothing else. \
Do not explain why. Do not guess, do not use outside knowledge, and do not spell out \
an abbreviation unless the excerpts do.

Keep the answer short: one to four sentences."""


SYSTEM_PROMPT = system_prompt(PAPERS)


@dataclass
class Answer:
    text: str
    refused: bool
    cited: list[dict]        # the chunks the answer cites
    bad_citations: list[int] # cited numbers that don't exist, e.g. [12] when there are 8 excerpts
    chunks: list[dict]       # everything the LLM was shown
    unsupported_numbers: list[str]  # numbers in the answer that no cited chunk contains


def build_prompt(question: str, chunks: list[dict], one: str = "paper") -> str:
    excerpts = [
        f"[S{number}] ({one}: {c['source']}, page {c['page']})\n{c['text']}"
        for number, c in enumerate(chunks, start=1)
    ]
    return "Excerpts:\n\n" + "\n\n".join(excerpts) + f"\n\nQuestion: {question}"


CITATION = r"\[(S\d+(?:\s*,\s*S?\d+)*)\]"


def read_numbers(text: str) -> set[str]:
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)  # 43,752 -> 43752
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def find_unsupported_numbers(answer: str, question: str, cited: list[dict]) -> list[str]:
    """A cheap check that needs no LLM: is every number really in the cited text?"""
    evidence = read_numbers(question + " " + " ".join(c["text"] for c in cited))
    return sorted(read_numbers(re.sub(CITATION, "", answer)) - evidence)


def read_citations(text: str) -> list[int]:
    """'... 77.92% [S2], [S1, S5]' -> [2, 1, 5]"""
    numbers = []
    for group in re.findall(CITATION, text):
        for n in re.findall(r"\d+", group):
            if int(n) not in numbers:
                numbers.append(int(n))
    return numbers


class QASystem:
    def __init__(self):
        chunks = load_chunks()
        meaning = MeaningSearch(chunks)
        self.embedding_model = meaning.model  # shared with documents.py, so it is loaded only once
        self.search = HybridSearch([KeywordSearch(chunks), meaning])
        self.llm = OpenAI(base_url=BASE_URL, api_key=API_KEY, timeout=300)

    def ask(self, question: str, search=None, about: tuple[str, str] = PAPERS) -> Answer:
        """Searches the five papers, unless another search is given."""
        chunks = (search or self.search).search(question, top_k=TOP_K)
        response = self.llm.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt(about)},
                {"role": "user", "content": build_prompt(question, chunks, about[1])},
            ],
            temperature=0,  # as repeatable as possible, which makes testing fair
            max_tokens=1500,
            reasoning_effort=REASONING,
        )
        text = (response.choices[0].message.content or "").strip()
        numbers = read_citations(text)
        cited = [chunks[n - 1] for n in numbers if 1 <= n <= len(chunks)]
        return Answer(
            text=text,
            refused=REFUSAL in text,
            cited=cited,
            bad_citations=[n for n in numbers if not 1 <= n <= len(chunks)],
            chunks=chunks,
            unsupported_numbers=find_unsupported_numbers(text, question, cited),
        )


def explain_error(error: Exception) -> str:
    if isinstance(error, NotFoundError):
        return f"The model '{MODEL}' was not found. For Ollama, run: ollama create rag-qwen -f Modelfile"
    return f"Could not reach the LLM at {BASE_URL}. Is Ollama running?"


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python src/answer.py "your question"')
        return
    try:
        answer = QASystem().ask(" ".join(sys.argv[1:]))
    except (APIConnectionError, NotFoundError) as error:
        print(explain_error(error))
        return

    if answer.refused:
        print("\nThe papers don't contain the answer to that.")
        return
    print("\n" + answer.text + "\n\nSources:")
    for number in read_citations(answer.text):
        if number in answer.bad_citations:
            print(f"  [S{number}] WARNING: this excerpt does not exist")
        else:
            chunk = answer.chunks[number - 1]
            print(f"  [S{number}] {chunk['source']}, page {chunk['page']}")
    if answer.unsupported_numbers:
        print("  CHECK: not found in the cited text: " + ", ".join(answer.unsupported_numbers))


if __name__ == "__main__":
    main()
