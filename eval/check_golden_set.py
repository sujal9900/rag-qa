"""Checks the test set itself: does each 'evidence' phrase really
appear on at least one of the pages listed for that question?

Run from the project folder:  python eval/check_golden_set.py
"""

import json
import sys
from pathlib import Path

import pymupdf

DATA_DIR = Path("data")
GOLDEN_SET = Path("eval/golden_set.json")


def normalise(text: str) -> str:
    # PDFs break lines and words in odd places, so compare without spaces.
    return "".join(text.lower().split())


def main() -> None:
    test_file = Path(sys.argv[1]) if len(sys.argv) > 1 else GOLDEN_SET
    questions = json.loads(test_file.read_text(encoding="utf-8"))
    problems = 0

    for q in questions:
        if q["type"] == "trap":
            continue
        phrase = normalise(q["evidence"])
        found = False
        for filename, pages in q["sources"].items():
            with pymupdf.open(DATA_DIR / filename) as doc:
                for page_number in pages:  # 1-based, like a PDF viewer
                    if phrase in normalise(doc[page_number - 1].get_text()):
                        found = True
        if not found:
            problems += 1
            print(f"CHECK {q['id']}: '{q['evidence']}' not found on {q['sources']}")

    n_traps = sum(q["type"] == "trap" for q in questions)
    print(f"\n{len(questions)} questions ({n_traps} traps), {problems} problem(s).")


if __name__ == "__main__":
    main()
