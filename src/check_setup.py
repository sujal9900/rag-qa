"""Stage 0 check: can Python read every paper in data/?

Run from the project folder:  python src/check_setup.py
"""

from pathlib import Path

import pymupdf  # the PDF lie
DATA_DIR = Path("data")


def main() -> None:
    pdf_paths = sorted(DATA_DIR.glob("*.pdf"))
    if not pdf_paths:
        print("No PDFs found in data/ - put the papers there first.")
        return

    total_pages = 0
    for path in pdf_paths:
        with pymupdf.open(path) as doc:
            first_page_text = doc[0].get_text()
            n_pages = len(doc)
        total_pages += n_pages
        # Show the first 60 characters so you can see the text came out.
        preview = " ".join(first_page_text.split())[:60]
        print(f"{path.name:40} {n_pages:3} pages | {preview}...")

    print(f"\n{len(pdf_paths)} papers, {total_pages} pages in total.")


if __name__ == "__main__":
    main()
