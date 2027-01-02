"""Stages 8 and 9: the web API, and the web page that uses it.

Start it from the project folder:  python -m uvicorn api:app --app-dir src
Then open the web page:            http://127.0.0.1:8000
Test page for the API:             http://127.0.0.1:8000/docs
"""

import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from openai import APIConnectionError, APIStatusError
from pydantic import BaseModel, Field

from answer import DOCUMENTS, MODEL, PAPERS, Answer, QASystem, explain_error, read_citations
from documents import DocumentError, DocumentLibrary

WEB_PAGE = Path(__file__).parent.parent / "web" / "index.html"
MAX_UPLOAD_MB = 30
REFUSAL_MESSAGE = "The papers don't contain the answer to that question."
REFUSAL_MESSAGE_DOCUMENTS = "Your documents don't contain the answer to that question."


# ---------- What goes in and what comes out ----------

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500, examples=["What is the main limitation of GHS?"])
    collection: Literal["papers", "documents"] = "papers"


class Source(BaseModel):
    number: int  # matches [S1], [S2]... in the answer
    paper: str
    page: int
    text: str    # the excerpt itself, so the reader can check the answer


class Reply(BaseModel):
    answer: str
    refused: bool
    sources: list[Source]
    warnings: list[str]
    seconds: float


class Document(BaseModel):
    id: str
    name: str
    pages: int
    pages_without_text: int  # probably scanned pages, which can't be searched


# ---------- Start-up ----------

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Loading the models takes seconds, so do it once here and not for every question.
    app.state.system = QASystem()
    app.state.library = DocumentLibrary(app.state.system.embedding_model)
    yield


app = FastAPI(title="Research paper question answering", lifespan=lifespan)


def get_system(request: Request) -> QASystem:
    return request.app.state.system


def get_library(request: Request) -> DocumentLibrary:
    return request.app.state.library


# ---------- Endpoints ----------

@app.get("/", include_in_schema=False)
def web_page() -> FileResponse:
    return FileResponse(WEB_PAGE)


@app.get("/health")
def health() -> dict:
    """Is the server running, and which LLM does it use?"""
    return {"status": "ok", "model": MODEL}


@app.post("/ask")
def ask(
    body: Question,
    system: QASystem = Depends(get_system),
    library: DocumentLibrary = Depends(get_library),
) -> Reply:
    """Answer a question using only the five papers, or only the uploaded documents."""
    use_documents = body.collection == "documents"
    search = library.search if use_documents else None
    if use_documents and search is None:
        raise HTTPException(status_code=409, detail="Add a PDF first, then ask about it.")
    start = time.perf_counter()
    try:
        answer = system.ask(body.question, search=search, about=DOCUMENTS if use_documents else PAPERS)
    except APIConnectionError as error:
        raise HTTPException(status_code=503, detail=explain_error(error))
    except APIStatusError as error:
        raise HTTPException(status_code=502, detail=f"The LLM returned an error ({error.status_code}).")
    reply = make_reply(answer, time.perf_counter() - start)
    if reply.refused and use_documents:
        reply.answer = REFUSAL_MESSAGE_DOCUMENTS
    return reply


@app.get("/documents")
def list_documents(library: DocumentLibrary = Depends(get_library)) -> list[Document]:
    """The uploaded documents, newest first."""
    return library.overview()


@app.post("/documents", status_code=201)
def add_document(file: UploadFile, library: DocumentLibrary = Depends(get_library)) -> Document:
    """Upload a PDF and make it searchable."""
    data = file.file.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"This file is too big. The limit is {MAX_UPLOAD_MB} MB.")
    try:
        return library.add(file.filename or "document.pdf", data)
    except DocumentError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: str, library: DocumentLibrary = Depends(get_library)) -> None:
    """Remove an uploaded document and everything stored about it."""
    if not library.delete(document_id):
        raise HTTPException(status_code=404, detail="That document was already removed.")


def make_reply(answer: Answer, seconds: float) -> Reply:
    seconds = round(seconds, 2)
    if answer.refused:
        return Reply(answer=REFUSAL_MESSAGE, refused=True, sources=[], warnings=[], seconds=seconds)

    sources = []
    for number in read_citations(answer.text):
        if number not in answer.bad_citations:
            chunk = answer.chunks[number - 1]
            sources.append(Source(number=number, paper=chunk["source"], page=chunk["page"], text=chunk["text"]))

    warnings = []
    if not sources:
        warnings.append("This answer has no valid citation, so it could not be checked.")
    if answer.bad_citations:
        warnings.append(f"The answer cites excerpts that do not exist: {answer.bad_citations}")
    if answer.unsupported_numbers:
        warnings.append("Not found in the cited text: " + ", ".join(answer.unsupported_numbers))

    return Reply(answer=answer.text, refused=False, sources=sources, warnings=warnings, seconds=seconds)
