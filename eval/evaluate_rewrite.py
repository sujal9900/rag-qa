"""Does query rewriting improve search? Compares three ways of searching:

  Original   the question as typed (what we use now)
  Rewritten  only the LLM's version
  Both       both versions, merged

Run from the project folder:  python eval/evaluate_rewrite.py
"""

import json
import sys
import time
from pathlib import Path

sys.path.append("src")
from evaluate import GOLDEN_SET, is_correct, normalise
from keyword_search import KeywordSearch, load_chunks
from meaning_search import MeaningSearch
from rewrite import APIConnectionError, NotFoundError, Rewriter, explain_error, search_many

FAIR_TEST = Path("eval/fair_test.json")
OUT_FILE = Path("index/rewrite_results.json")
TOP_K = 8


def first_rank(results: list[dict], question: dict) -> int | None:
    return next((i for i, c in enumerate(results, 1) if is_correct(c, question)), None)


def evidence_shown(results: list[dict], question: dict) -> bool:
    """Stricter than the right page: is the key phrase itself in the top chunks?"""
    phrase = normalise(question["evidence"])
    return any(is_correct(c, question) and phrase in normalise(c["text"]) for c in results[:TOP_K])


def main() -> None:
    questions = []
    for file in (GOLDEN_SET, FAIR_TEST):
        questions += json.loads(file.read_text(encoding="utf-8"))
    questions = [q for q in questions if q["type"] != "trap"]

    chunks = load_chunks()
    searchers = [KeywordSearch(chunks), MeaningSearch(chunks)]
    rewriter = Rewriter(chunks)

    rows = []
    seconds = 0
    for number, q in enumerate(questions, start=1):
        start = time.perf_counter()
        try:
            rewritten = rewriter.rewrite(q["question"])
        except (APIConnectionError, NotFoundError) as error:
            print(explain_error(error))
            return
        seconds += time.perf_counter() - start
        versions = {
            "Original": [q["question"]],
            "Rewritten": [rewritten],
            "Both": [q["question"], rewritten],
        }
        row = {"id": q["id"], "type": q["type"], "question": q["question"], "rewritten": rewritten}
        for name, texts in versions.items():
            results = search_many(searchers, texts, top_k=20)
            row[name] = {"rank": first_rank(results, q), "evidence": evidence_shown(results, q)}
        rows.append(row)
        print(f"{number:2}/{len(questions)} {q['id']:10} {rewritten[:90]}")

    OUT_FILE.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")

    everyday = [r for r in rows if r["type"] == "paraphrase"]
    other = [r for r in rows if r["type"] != "paraphrase"]
    names = ["Original", "Rewritten", "Both"]
    print(f"\n{'':34}" + "".join(f"{n:>12}" for n in names))
    for label, group in (("All questions", rows), ("  Everyday wording", everyday), ("  Other questions", other)):
        pages = [sum((r[n]["rank"] or 99) <= TOP_K for r in group) for n in names]
        texts = [sum(r[n]["evidence"] for r in group) for n in names]
        print(f"{label + ': right page @ 8':34}" + "".join(f"{f'{x}/{len(group)}':>12}" for x in pages))
        print(f"{label + ': key phrase @ 8':34}" + "".join(f"{f'{x}/{len(group)}':>12}" for x in texts))
    print(f"\nRewriting adds {seconds / len(rows):.1f}s per question")

    print("\nFirst correct page, original -> both (only where it changed):")
    for r in rows:
        before, after = r["Original"]["rank"], r["Both"]["rank"]
        if before != after:
            print(f"  {r['id']:10} {before or '>20'} -> {after or '>20'}")
    print(f"\nAll rewritten questions saved to {OUT_FILE}")


if __name__ == "__main__":
    main()
