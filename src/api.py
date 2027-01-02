"""Stages 8 and 9: the web API, and the web page that uses it.

Start it from the project folder:  python -m uvicorn api:app --app-dir src
Then open the web page:            http://127.0.0.1:8000
Test page for the API:             http://127.0.0.1:8000/docs
"""

import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from openai import APIConnectionError, APIStatusError
from pydantic import BaseModel, Field

from answer import MODEL, Answer, QASystem, explain_error, read_citations

WEB_PAGE = Path(__file__).parent.parent / "web" / "index.html"
REFUSAL_MESSAGE = "The papers don't contain the answer to that question."


# ---------- What goes in and what comes out ----------

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500, examples=["What is the main limitation of GHS?"])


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


# ---------- Start-up ----------

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Loading the models takes seconds, so do it once here and not for every question.
    app.state.system = QASystem()
    yield


app = FastAPI(title="Research paper question answering", lifespan=lifespan)


def get_system(request: Request) -> QASystem:
    return request.app.state.system


# ---------- Endpoints ----------

@app.get("/", include_in_schema=False)
def web_page() -> FileResponse:
    return FileResponse(WEB_PAGE)


@app.get("/health")
def health() -> dict:
    """Is the server running, and which LLM does it use?"""
    return {"status": "ok", "model": MODEL}


@app.post("/ask")
def ask(body: Question, system: QASystem = Depends(get_system)) -> Reply:
    """Answer a question using only the indexed papers."""
    start = time.perf_counter()
    try:
        answer = system.ask(body.question)
    except APIConnectionError as error:
        raise HTTPException(status_code=503, detail=explain_error(error))
    except APIStatusError as error:
        raise HTTPException(status_code=502, detail=f"The LLM returned an error ({error.status_code}).")
    return make_reply(answer, time.perf_counter() - start)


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
