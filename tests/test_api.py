"""Tests for the API. They use a fake QA system, so they need no models and no Ollama.

Run from the project folder:  python -m pytest
"""

import sys

import httpx
import pytest
from fastapi.testclient import TestClient
from openai import APIConnectionError

sys.path.append("src")
from answer import Answer
from api import REFUSAL_MESSAGE, app, get_library, get_system

CHUNKS = [
    {"source": "a.pdf", "page": 3, "text": "The head has 666,408 parameters."},
    {"source": "b.pdf", "page": 7, "text": "Something else."},
]


class FakeSystem:
    """Returns (or raises) whatever the test gives it."""

    def __init__(self, result):
        self.result = result

    def ask(self, question, search=None, about=None):
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


def make_answer(text, refused=False, bad=(), unsupported=()):
    return Answer(text=text, refused=refused, cited=[], bad_citations=list(bad),
                  chunks=CHUNKS, unsupported_numbers=list(unsupported))


@pytest.fixture
def ask():
    """Use as ask(result_of_the_fake_system, question)."""
    def send(result, question="How many parameters?"):
        app.dependency_overrides[get_system] = lambda: FakeSystem(result)
        app.dependency_overrides[get_library] = lambda: None  # not used by these tests
        return TestClient(app).post("/ask", json={"question": question})

    yield send
    app.dependency_overrides.clear()


def test_answer_has_the_right_source(ask):
    reply = ask(make_answer("It has 666,408 parameters [S1].")).json()
    assert reply["refused"] is False
    assert [(s["number"], s["paper"], s["page"]) for s in reply["sources"]] == [(1, "a.pdf", 3)]
    assert reply["warnings"] == []


def test_refusal_becomes_a_clear_message(ask):
    reply = ask(make_answer("NOT_IN_PAPERS", refused=True)).json()
    assert reply["refused"] is True
    assert reply["answer"] == REFUSAL_MESSAGE
    assert reply["sources"] == []


def test_suspicious_answers_get_warnings(ask):
    reply = ask(make_answer("It has 666,400 [S1][S9].", bad=[9], unsupported=["666400"])).json()
    assert len(reply["sources"]) == 1
    assert any("9" in w for w in reply["warnings"])
    assert any("666400" in w for w in reply["warnings"])


def test_answer_without_citation_gets_a_warning(ask):
    assert "no valid citation" in ask(make_answer("It is big.")).json()["warnings"][0]


@pytest.mark.parametrize("question", ["", "hi", "x" * 501])
def test_bad_questions_are_rejected(ask, question):
    assert ask(make_answer("unused"), question).status_code == 422


def test_web_page_is_served():
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_llm_switched_off_gives_503(ask):
    error = APIConnectionError(request=httpx.Request("POST", "http://localhost"))
    response = ask(error)
    assert response.status_code == 503
    assert "Ollama" in response.json()["detail"]
