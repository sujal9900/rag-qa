"""Scores a search method against the test set.

Run from the project folder:  python eval/evaluate.py
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append("src")  # lets this file import the modules in src/
from keyword_search import KeywordSearch, load_chunks

GOLDEN_SET = Path("eval/golden_set.json")
TOP_K = 4


def is_correct(chunk: dict, question: dict) -> bool:
    """Right paper AND right page."""
    return chunk["page"] in question["sources"].get(chunk["source"], [])


def normalise(text: str) -> str:
    return "".join(text.lower().replace("^", "").split())


def all_parts_found(results: list[dict], question: dict) -> bool:
    """For questions with several parts: is the evidence for EVERY part there?"""
    text = [normalise(c["text"]) for c in results if is_correct(c, question)]
    return all(any(normalise(part) in t for t in text) for part in question["parts"])


def evaluate(searcher, questions: list[dict]) -> dict:
    hits, reciprocal_ranks = [], []
    by_type = defaultdict(list)
    missed = []
    all_papers = []  # only for questions that need several papers
    all_parts = []   # only for questions that ask several things at once

    for q in questions:
        results = searcher.search(q["question"], top_k=TOP_K)
        # Position (1, 2, 3...) of the first correct chunk, or None.
        rank = next((i for i, c in enumerate(results, 1) if is_correct(c, q)), None)
        hits.append(rank is not None)
        reciprocal_ranks.append(1 / rank if rank else 0)
        by_type[q["type"]].append(rank is not None)
        if q["type"] == "multi_document":
            found = {c["source"] for c in results if is_correct(c, q)}
            all_papers.append(found == set(q["sources"]))
        if "parts" in q:
            all_parts.append(all_parts_found(results, q))
        if rank is None:
            missed.append((q, results))

    return {
        "hit_rate": sum(hits) / len(hits),
        "mrr": sum(reciprocal_ranks) / len(reciprocal_ranks),
        "n_hits": sum(hits),
        "n": len(hits),
        "by_type": by_type,
        "all_papers": all_papers,
        "all_parts": all_parts,
        "missed": missed,
    }


def report(name: str, result: dict) -> None:
    print(f"=== {name} ===")
    print(f"Hit rate @ {TOP_K}: {result['hit_rate']:.1%}  ({result['n_hits']}/{result['n']})")
    print(f"MRR @ {TOP_K}:      {result['mrr']:.3f}\n")
    for qtype, values in sorted(result["by_type"].items()):
        print(f"  {qtype:20} {sum(values)}/{len(values)}")
    both = result["all_papers"]
    print(f"\nMulti-paper questions where EVERY paper was found: {sum(both)}/{len(both)}")
    parts = result["all_parts"]
    print(f"Multi-part questions where EVERY part was found:   {sum(parts)}/{len(parts)}")
    if result["missed"]:
        print("\nMissed questions:")
    for q, results in result["missed"]:
        print(f"\n  {q['id']}: {q['question']}")
        print(f"    wanted: {q['sources']}")
        print("    got:    " + ", ".join(f"{c['source'][:3]} p{c['page']}" for c in results))


def main() -> None:
    questions = json.loads(GOLDEN_SET.read_text(encoding="utf-8"))
    # Traps have no correct page, so they are tested later, at the answering stage.
    questions = [q for q in questions if q["type"] != "trap"]
    report("Keyword search (BM25)", evaluate(KeywordSearch(load_chunks()), questions))


if __name__ == "__main__":
    main()
