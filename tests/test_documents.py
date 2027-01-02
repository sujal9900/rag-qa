"""Tests for uploaded documents. They use real PDFs made on the spot and a fake embedding model."""

import sys

import numpy as np
import pymupdf
import pytest
from fastapi.testclient import TestClient

sys.path.append("src")
from api import app, get_library, get_system
from documents import DocumentLibrary

LEASE = "The monthly rent is 1250 euros and the notice period is three months."
RECIPE = "Bake the bread at 230 degrees for forty minutes."


class FakeModel:
    """A tiny stand-in: [does it mention rent?, does it mention bread?, always 1]."""

    def encode(self, texts, normalize_embeddings=True):
        if isinstance(texts, str):
            return self.encode([texts])[0]
        return np.array([["rent" in t, "bread" in t, 1] for t in texts], dtype=float)


class EchoSystem:
    """Instead of asking an LLM, refuses and remembers what the search found."""

    def ask(self, question, search=None, about=None):
        from answer import Answer
        self.found = search.search(question, top_k=1) if search else None
        return Answer("NOT_IN_PAPERS", True, [], [], [], [])


def make_pdf(*pages, password=None):
    pdf = pymupdf.open()
    for text in pages:
        pdf.new_page().insert_text((50, 72), text)
    if password:
        return pdf.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw=password, owner_pw=password)
    return pdf.tobytes()


@pytest.fixture
def client(tmp_path):
    library, system = DocumentLibrary(FakeModel(), tmp_path), EchoSystem()
    app.dependency_overrides[get_library] = lambda: library
    app.dependency_overrides[get_system] = lambda: system
    test_client = TestClient(app)
    test_client.folder, test_client.system = tmp_path, system
    yield test_client
    app.dependency_overrides.clear()


def upload(client, name, data):
    return client.post("/documents", files={"file": (name, data, "application/pdf")})


def test_upload_search_and_delete(client):
    assert upload(client, "recipe.pdf", make_pdf(RECIPE)).status_code == 201
    lease = upload(client, "lease.pdf", make_pdf("Cover", LEASE)).json()
    assert (lease["name"], lease["pages"]) == ("lease.pdf", 2)
    assert [d["name"] for d in client.get("/documents").json()] == ["lease.pdf", "recipe.pdf"]

    client.post("/ask", json={"question": "How much is the rent?", "collection": "documents"})
    found = client.system.found[0]
    assert (found["source"], found["page"]) == ("lease.pdf", 2)

    assert client.delete(f"/documents/{lease['id']}").status_code == 204
    assert [d["name"] for d in client.get("/documents").json()] == ["recipe.pdf"]
    assert not list(client.folder.glob(lease["id"] + "*"))
    assert client.delete(f"/documents/{lease['id']}").status_code == 404


def test_documents_survive_a_restart(client):
    upload(client, "lease.pdf", make_pdf(LEASE))
    reopened = DocumentLibrary(FakeModel(), client.folder)
    assert reopened.search.search("rent")[0]["source"] == "lease.pdf"


@pytest.mark.parametrize("data, message", [
    (b"just some text", "not a PDF"),
    (b"%PDF-1.7 broken", "damaged"),
    (make_pdf(""), "scan"),
    (make_pdf(LEASE, password="secret"), "password"),
])
def test_unreadable_files_are_explained(client, data, message):
    response = upload(client, "file.pdf", data)
    assert response.status_code == 400
    assert message in response.json()["detail"]
    assert client.get("/documents").json() == []


def test_same_name_twice_is_rejected(client):
    upload(client, "lease.pdf", make_pdf(LEASE))
    assert "already have" in upload(client, "lease.pdf", make_pdf(LEASE)).json()["detail"]


def test_file_name_cannot_escape_the_folder(client):
    assert upload(client, "../../evil.pdf", make_pdf(LEASE)).json()["name"] == "evil.pdf"
    assert sorted(p.suffix for p in client.folder.glob("[!.]*")) == [".json", ".npy"]
    assert not (client.folder.parent / "evil.pdf").exists()


def test_asking_without_documents_explains_what_to_do(client):
    response = client.post("/ask", json={"question": "How much is the rent?", "collection": "documents"})
    assert response.status_code == 409
    assert "Add a PDF" in response.json()["detail"]
