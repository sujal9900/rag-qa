"""Scores a search method against the test set.

Run from the project folder:  python eval/evaluate.py
Add --details to see every missed question.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append("src")  # lets this file import the modules in src/
from hybrid_search import HybridSearch
from keyword_search import KeywordSearch, load_chunks
from meaning_search import MeaningSearch

GOLDEN_SET = Path("eval/golden_set.json")
TOP_K = 4
LOOK_DEEPER = 20  # for a missed question, check if the right page was at least in the top 20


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
        deep_results = searcher.search(q["question"], top_k=LOOK_DEEPER)
        results = deep_results[:TOP_K]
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
            deep_rank = next((i for i, c in enumerate(deep_results, 1) if is_correct(c, q)), None)
            missed.append((q, results, deep_rank))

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
    for q, results, deep_rank in result["missed"]:
        print(f"\n  {q['id']}: {q['question']}")
        print(f"    wanted: {q['sources']}")
        print("    got:    " + ", ".join(f"{c['source'][:3]} p{c['page']}" for c in results))
        print(f"    first correct page at rank: {deep_rank or f'not in top {LOOK_DEEPER}'}")


def compare(results: dict[str, dict]) -> None:
    """One table with a column per search method."""
    names = list(results)

    def row(label: str, values: list[str]) -> None:
        print(f"{label:22}" + "".join(f"{v:>16}" for v in values))

    row("", names)
    row(f"Hit rate @ {TOP_K}", [f"{r['hit_rate']:.1%}" for r in results.values()])
    row(f"MRR @ {TOP_K}", [f"{r['mrr']:.3f}" for r in results.values()])
    for qtype in sorted(results[names[0]]["by_type"]):
        cells = [r["by_type"][qtype] for r in results.values()]
        row("  " + qtype, [f"{sum(c)}/{len(c)}" for c in cells])

    print("\nQuestions at least one method missed, and who found them:")
    missed = {name: {q["id"] for q, *_ in r["missed"]} for name, r in results.items()}
    for question_id in sorted(set.union(*missed.values())):
        found_by = [name for name in names if question_id not in missed[name]]
        print(f"  {question_id:10} " + (", ".join(found_by) or "nobody"))


def main() -> None:
    questions = json.loads(GOLDEN_SET.read_text(encoding="utf-8"))
    # Traps have no correct page, so they are tested later, at the answering stage.
    questions = [q for q in questions if q["type"] != "trap"]
    chunks = load_chunks()

    keyword = KeywordSearch(chunks)
    meaning = MeaningSearch(chunks)
    searchers = {
        "Keyword": keyword,
        "Meaning": meaning,
        "Hybrid": HybridSearch([keyword, meaning]),
    }
    results = {name: evaluate(s, questions) for name, s in searchers.items()}

    if "--details" in sys.argv:
        for name, result in results.items():
            report(name, result)
            print()
    compare(results)


if __name__ == "__main__":
    main()
