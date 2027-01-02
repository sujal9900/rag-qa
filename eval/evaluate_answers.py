"""Stage 7 test: ask the LLM every question and score its answers.

Run from the project folder:  python eval/evaluate_answers.py
Only the trap questions:      python eval/evaluate_answers.py trap
The fair test (new questions): python eval/evaluate_answers.py fair
Every answer is saved in index/ so you can read and grade it yourself.
"""

import json
import re
import sys
import time
from pathlib import Path

sys.path.append("src")
from answer import MODEL, APIConnectionError, NotFoundError, QASystem, explain_error
from evaluate import GOLDEN_SET, is_correct

KEY_FACTS = Path("eval/key_facts.json")
FAIR_TEST = Path("eval/fair_test.json")  # never used for tuning


def simplify(text: str) -> str:
    """So that '43,752', '0.2³' and 'CIFAR 10' match '43752', '0.2^3' and 'CIFAR-10'."""
    text = text.lower().replace("³", "^3")
    text = re.sub(r"[{}$\\*]", "", text)                 # LaTeX and bold marks
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)        # 43,752 -> 43752
    text = re.sub(r"[-\s]+", " ", text)                  # hyphens count as spaces
    text = re.sub(r"(?<=[a-z]) (?=\d)", "", text)        # cifar 10 -> cifar10
    return re.sub(r"(?<=\d) (?=%)", "", text)            # 11.2 % -> 11.2%


def has_fact(fact: str, answer: str) -> bool:
    # The fact must not be part of a longer number: "50" is not in "150" or "50.3".
    pattern = r"(?<![\d.])" + re.escape(simplify(fact)) + r"(?!\d|\.\d)"
    return re.search(pattern, simplify(answer)) is not None


def share(values: list[bool]) -> str:
    return f"{sum(values)}/{len(values)}" if values else "-"


def main() -> None:
    questions = json.loads(GOLDEN_SET.read_text(encoding="utf-8"))
    key_facts = json.loads(KEY_FACTS.read_text(encoding="utf-8"))
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    if only == "fair":
        questions = json.loads(FAIR_TEST.read_text(encoding="utf-8"))
    elif only:
        questions = [q for q in questions if q["type"] == only]

    system = QASystem()
    rows = []
    for number, q in enumerate(questions, start=1):
        start = time.perf_counter()
        try:
            answer = system.ask(q["question"])
        except (APIConnectionError, NotFoundError) as error:
            print(explain_error(error))
            return
        row = {
            "id": q["id"],
            "trap": q["type"] == "trap",
            "question": q["question"],
            "expected": q["answer"],
            "answer": answer.text,
            "refused": answer.refused,
            "cited": [f"{c['source']} p{c['page']}" for c in answer.cited],
            "cites_correct_page": any(is_correct(c, q) for c in answer.cited),
            "bad_citations": answer.bad_citations,
            "unsupported_numbers": answer.unsupported_numbers,
            "page_was_shown": any(is_correct(c, q) for c in answer.chunks),
            "missing_facts": [f for f in key_facts.get(q["id"], []) if not has_fact(f, answer.text)],
            "seconds": round(time.perf_counter() - start, 1),
        }
        rows.append(row)
        print(f"{number:2}/{len(questions)} {q['id']:10} {row['seconds']:6.1f}s  {answer.text[:80]!r}")

    safe_name = re.sub(r"[^A-Za-z0-9.-]", "_", MODEL) + (f"_{only}" if only else "")
    out_file = Path("index") / f"answers_{safe_name}.json"
    out_file.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")

    traps = [r for r in rows if r["trap"]]
    normal = [r for r in rows if not r["trap"]]
    answered = [r for r in normal if not r["refused"]]
    with_facts = [r for r in normal if r["id"] in key_facts]
    print(f"\n=== {MODEL} ===")
    print(f"Traps correctly refused:            {share([r['refused'] for r in traps])}")
    print(f"Real questions answered:            {share([not r['refused'] for r in normal])}")
    print(f"Answers citing a correct page:      {share([r['cites_correct_page'] for r in answered])}")
    print(f"All key numbers right (subset):     {share([not r['missing_facts'] for r in with_facts])}")
    print(f"Answers with made-up citations:     {sum(bool(r['bad_citations']) for r in rows)}")
    print(f"Answers without any citation:       {sum(not r['cited'] for r in answered)}")
    print(f"Answers with unsupported numbers:   {sum(bool(r['unsupported_numbers']) for r in answered)}")
    print(f"Average time per question:          {sum(r['seconds'] for r in rows) / len(rows):.1f}s")
    for r in with_facts:
        if r["missing_facts"]:
            print(f"  {r['id']:10} missing {r['missing_facts']}" + (" (refused)" if r["refused"] else ""))
    print(f"\nAll answers saved to {out_file}")


if __name__ == "__main__":
    main()
