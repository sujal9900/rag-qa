"""Your own documents: add, list, delete and search uploaded PDFs.

They are kept apart from the five papers, so uploading never changes the test results.
Only the extracted text is kept (in uploads/), not the PDF itself.
"""

import json
import threading
import uuid
from pathlib import Path

import numpy as np
import pymupdf

from hybrid_search import HybridSearch
from ingest import page_text, pages_to_chunks
from keyword_search import KeywordSearch
from meaning_search import MODEL_NAME, MeaningSearch

UPLOAD_DIR = Path("uploads")
MAX_PAGES = 300


class DocumentError(Exception):
    """A problem the user can fix. The message is shown on the page."""


def read_pdf(data: bytes) -> list[tuple[int, str]]:
    """Return (page_number, text) for every page, or explain what is wrong with the file."""
    if b"%PDF" not in data[:1024]:
        raise DocumentError("This file is not a PDF.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            if pdf.needs_pass:
                raise DocumentError("This PDF is password-protected. Remove the password, then add it again.")
            if len(pdf) > MAX_PAGES:
                raise DocumentError(f"This PDF has {len(pdf)} pages. The limit is {MAX_PAGES}.")
            pages = [(number, page_text(page)) for number, page in enumerate(pdf, start=1)]
    except (pymupdf.FileDataError, RuntimeError, ValueError):
        raise DocumentError("This PDF is damaged and could not be read.")
    if sum(char.isalnum() for _, text in pages for char in text) < 20:
        raise DocumentError("No text was found. This is probably a scan, and scans can't be read yet.")
    return pages


class DocumentLibrary:
    def __init__(self, model, folder: Path = UPLOAD_DIR):
        self.model = model
        self.folder = folder
        self.lock = threading.Lock()  # two uploads at the same moment must not mix
        self.folder.mkdir(parents=True, exist_ok=True)
        # Private documents must never be committed: this tells Git to ignore the whole folder.
        (self.folder / ".gitignore").write_text("*\n", encoding="utf-8")
        self.documents = [self._load(path) for path in sorted(self.folder.glob("*.json"))]
        self._rebuild_search()

    # ---------- Used by the API ----------

    def overview(self) -> list[dict]:
        """Newest first, without the chunks."""
        keys = ("id", "name", "pages", "pages_without_text")
        documents = sorted(self.documents, key=lambda d: d["added"], reverse=True)
        return [{key: d[key] for key in keys} for d in documents]

    def add(self, name: str, data: bytes) -> dict:
        name = Path(name.replace("\\", "/")).name[:120] or "document.pdf"
        pages = read_pdf(data)
        # Keep short pages and reference lists: in a slide deck or a form, they can be the content.
        chunks = pages_to_chunks(pages, source=name, min_words=1)
        vectors = self._embed(chunks)
        with self.lock:
            if any(d["name"] == name for d in self.documents):
                raise DocumentError(f"You already have a document called {name}. Remove it first to replace it.")
            document = {
                # A random id, never the user's file name, decides where it is stored.
                "id": uuid.uuid4().hex,
                "added": max((d["added"] for d in self.documents), default=0) + 1,
                "name": name,
                "pages": len(pages),
                "pages_without_text": sum(not text.strip() for _, text in pages),
                "model": MODEL_NAME,
                "chunks": chunks,
            }
            self._save(document, vectors)
            self.documents.append({**document, "vectors": vectors})
            self._rebuild_search()
        return self.overview()[0]

    def delete(self, document_id: str) -> bool:
        with self.lock:
            # Only ids we know are accepted, so this can never delete another file.
            if not any(d["id"] == document_id for d in self.documents):
                return False
            self.documents = [d for d in self.documents if d["id"] != document_id]
            self._rebuild_search()
            for suffix in (".json", ".npy"):
                (self.folder / (document_id + suffix)).unlink(missing_ok=True)
        return True

    # ---------- Inside ----------

    def _embed(self, chunks: list[dict]) -> np.ndarray:
        return self.model.encode([c["text"] for c in chunks], normalize_embeddings=True)

    def _save(self, document: dict, vectors: np.ndarray) -> None:
        np.save(self.folder / (document["id"] + ".npy"), vectors)
        path = self.folder / (document["id"] + ".json")
        path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")

    def _load(self, path: Path) -> dict:
        document = json.loads(path.read_text(encoding="utf-8"))
        vectors_path = path.with_suffix(".npy")
        if document["model"] == MODEL_NAME and vectors_path.exists():
            return {**document, "vectors": np.load(vectors_path)}
        vectors = self._embed(document["chunks"])  # the embedding model changed: make new vectors
        document["model"] = MODEL_NAME
        self._save(document, vectors)
        return {**document, "vectors": vectors}

    def _rebuild_search(self) -> None:
        """Build one hybrid search over all documents. self.search is None when there are none."""
        chunks = [chunk for d in self.documents for chunk in d["chunks"]]
        if not chunks:
            self.search = None
            return
        chunks = [{**chunk, "id": number} for number, chunk in enumerate(chunks)]
        vectors = np.vstack([d["vectors"] for d in self.documents])
        self.search = HybridSearch([KeywordSearch(chunks), MeaningSearch(chunks, self.model, vectors)])
