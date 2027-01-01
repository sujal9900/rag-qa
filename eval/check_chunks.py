"""Stage 2 check: after cleaning and chunking, is each answer still
findable? For every question, look for its evidence phrase in the
chunks from the right paper and page.

If a phrase is missing here, no search method can ever find it,
so this is the ceiling for everything we build next.

Run from the project folder:  python eval/check_chunks.py
"""

import json
from pathlib import Path

CHUNKS = Path("index/chunks.jsonl")
GOLDEN_SET = Path("eval/golden_set.json")


def normalise(text: str) -> str:
    return "".join(text.lower().replace("^", "").split())


def main() -> None:
    chunks = [json.loads(line) for line in CHUNKS.open(encoding="utf-8")]
    questions = json.loads(GOLDEN_SET.read_text(encoding="utf-8"))

    answerable = [q for q in questions if q["type"] != "trap"]
    missing = []
    for q in answerable:
        phrase = normalise(q["evidence"])
        hit = any(
            c["source"] in q["sources"]
            and c["page"] in q["sources"][c["source"]]
            and phrase in normalise(c["text"])
            for c in chunks
        )
        if not hit:
            missing.append(q)

    for q in missing:
        print(f"LOST {q['id']}: '{q['evidence']}' is not in any chunk from {q['sources']}")
    found = len(answerable) - len(missing)
    print(f"\nAnswer still present after chunking: {found}/{len(answerable)} questions")


if __name__ == "__main__":
    main()
