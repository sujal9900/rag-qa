"""Stage 2: turn the PDFs in data/ into clean, page-tagged chunks.

Run from the project folder:  python src/ingest.py
Output: index/chunks.jsonl (one chunk per line, open it in VS Code to inspect)
"""

import json
import re
import unicodedata
from pathlib import Path

import pymupdf

DATA_DIR = Path("data")
OUT_FILE = Path("index/chunks.jsonl")

CHUNK_WORDS = 220    # words per chunk (~300 tokens, well under embedding limits)
OVERLAP_WORDS = 40   # words repeated between neighbouring chunks
MIN_WORDS = 40       # a leftover piece shorter than this is merged into the previous chunk

# A line that is only one of these words starts or ends the reference list.
REFERENCES_HEADING = re.compile(r"^\s*(References|REFERENCES|Bibliography)\s*$")
APPENDIX_HEADING = re.compile(r"^\s*(Appendix|APPENDIX|Supplementary.*)\s*$")


# ---------- 1. Extract ----------

def page_text(page: pymupdf.Page) -> str:
    """Like page.get_text(), but writes superscripts as ^: 0.2³ -> 0.2^3.

    Plain get_text() gives "0.23", which looks like a normal (wrong) number.
    """
    lines = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):  # picture blocks have no lines
            text = ""
            normal_size = max((span["size"] for span in line["spans"]), default=0)
            was_superscript = False
            for span in line["spans"]:  # a span = a run of text in one style
                # PyMuPDF sometimes flags normal text, so also require a smaller font.
                is_superscript = (
                    span["flags"] & pymupdf.TEXT_FONT_SUPERSCRIPT
                    and span["size"] < 0.85 * normal_size
                )
                # Mark only the start of a superscript, so "-0.52" stays in one piece.
                if is_superscript and not was_superscript and text.strip():
                    text = text.rstrip() + "^"
                text += span["text"]
                was_superscript = is_superscript
            lines.append(text)
    return "\n".join(lines)


def extract_pages(pdf_path: Path) -> list[tuple[int, str]]:
    """Return (page_number, raw_text) for every page. Page numbers start at 1."""
    with pymupdf.open(pdf_path) as doc:
        return [(i, page_text(page)) for i, page in enumerate(doc, start=1)]


# ---------- 2. Clean ----------

def drop_references(pages: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Remove the reference list, but keep any appendix that comes after it."""
    kept = []
    in_references = False
    for page_number, text in pages:
        kept_lines = []
        for line in text.splitlines():
            if REFERENCES_HEADING.match(line):
                in_references = True
                continue
            if in_references and APPENDIX_HEADING.match(line):
                in_references = False
            if not in_references:
                kept_lines.append(line)
        kept.append((page_number, "\n".join(kept_lines)))
    return kept


def clean_text(text: str) -> str:
    # "ﬁ" (one character) -> "fi" (two). NFKC also fixes other odd look-alike characters.
    text = unicodedata.normalize("NFKC", text)
    # Re-join words split across lines: "con-\nstruct" -> "construct"
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    # Line breaks and runs of spaces become single spaces.
    return " ".join(text.split())


# ---------- 3. Chunk ----------

def chunk_words(words: list[str]) -> list[list[str]]:
    """Split a list of words into overlapping windows."""
    step = CHUNK_WORDS - OVERLAP_WORDS
    chunks = []
    for start in range(0, len(words), step):
        piece = words[start:start + CHUNK_WORDS]
        if chunks and len(piece) < MIN_WORDS:
            break  # this tail is already inside the previous chunk's overlap or too small to matter
        chunks.append(piece)
        if start + CHUNK_WORDS >= len(words):
            break
    return chunks


def pages_to_chunks(pages: list[tuple[int, str]], source: str, min_words: int = MIN_WORDS) -> list[dict]:
    chunks = []
    for page_number, raw in pages:
        words = clean_text(raw).split()
        if len(words) < min_words:
            continue  # empty or near-empty page (e.g. only a figure)
        for piece in chunk_words(words):
            chunks.append({
                "source": source,
                "page": page_number,
                "text": " ".join(piece),
            })
    return chunks


def build_chunks(pdf_path: Path) -> list[dict]:
    return pages_to_chunks(drop_references(extract_pages(pdf_path)), pdf_path.name)


# ---------- 4. Save ----------

def main() -> None:
    all_chunks = []
    for pdf_path in sorted(DATA_DIR.glob("*.pdf")):
        chunks = build_chunks(pdf_path)
        print(f"{pdf_path.name:40} {len(chunks):4} chunks")
        all_chunks.extend(chunks)

    for i, chunk in enumerate(all_chunks):
        chunk["id"] = i  # a stable number we can refer to later

    OUT_FILE.parent.mkdir(exist_ok=True)
    with OUT_FILE.open("w", encoding="utf-8") as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    avg = sum(len(c["text"].split()) for c in all_chunks) / len(all_chunks)
    print(f"\n{len(all_chunks)} chunks saved to {OUT_FILE} (average {avg:.0f} words)")


if __name__ == "__main__":
    main()
