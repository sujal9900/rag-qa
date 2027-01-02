# Research-paper question answering (hybrid RAG)

Ask questions about five research papers on invariance in neural networks.
Answers come only from the papers, and every citation opens the passage behind
it. When the papers don't contain the answer, the system says so.

![A question on the left with its cited answer, and the matching passage from the paper highlighted on the right](docs/screenshot.png)

**How it works:** PDFs are split into page-tagged chunks. Keyword search (BM25)
and meaning search (embeddings) are merged with Reciprocal Rank Fusion, and the
best 8 chunks go to a local LLM. The code then checks the citations and numbers
in the answer. FastAPI serves it all to a plain HTML and JavaScript page.

**Your own PDFs:** the "Your documents" tab answers questions about PDFs you add.
They are kept apart from the five papers, so the results below don't change.

**Main results:** the right page is in the top 8 chunks for 46 of 48 questions,
and all 5 trap questions are refused. Answers are reliable for facts but weaker
for explanations asked in everyday words. Details are below.

## Status

- [x] Stage 0: project setup
- [x] Stage 1: test set (53 questions, 5 of them traps)
- [x] Stage 2: read PDFs and split into chunks (189 chunks, 48/48 answers preserved)
- [x] Stage 3: keyword search (BM25) baseline
- [x] Stage 4: meaning search (embeddings)
- [x] Stage 5: hybrid search (chosen: hybrid, top 8 chunks)
- [x] Stage 6: reranker (tested, not used)
- [x] Stage 7: answers with citations (local 4B model)
- [x] Stage 8: API (FastAPI)
- [x] Stage 9: web interface
- [x] Extra: upload your own PDFs (not scans; English works best)

## Search results

Share of the 48 answerable test questions where a correct page (right paper and
right page) is among the top 4 or top 8 chunks. Time measured on a laptop CPU.

| Retrieval setup | Hit rate @ 4 | Hit rate @ 8 | Time per question |
|---|---|---|---|
| Keyword only (BM25) | 83.3% (40/48) | 91.7% (44/48) | under 1 ms |
| Meaning only (bge-small-en-v1.5) | 83.3% (40/48) | 89.6% (43/48) | 11 ms |
| **Hybrid (RRF)** | **87.5% (42/48)** | **95.8% (46/48)** | **12 ms** |
| Hybrid + reranker (ms-marco-MiniLM-L6-v2) | 85.4% (41/48) | 91.7% (44/48) | 628 ms |

### What I learned

- Keyword and meaning search miss different questions, so combining them helps.
- The reranker was about 50 times slower and no more accurate on these papers,
  so it is not used.
- Letting the LLM rewrite questions into technical terms before searching did
  not help: the right page was in the top 8 for 50 of 54 questions, against 51
  without it. The small model often added methods nobody asked about. The
  experiment is in `eval/evaluate_rewrite.py`; it is not used.
- Passing 8 chunks instead of 4 helped more than any change of search method.

### Limits

- The test set is small: one question is worth about 2 percentage points, so
  small differences between methods are not reliable.
- Settings were chosen on the same questions used to report the scores.
- A hit means a correct page was found, not that every part of the answer was.

## Answer results

Model: `qwen3.5:4b`, running locally with Ollama on a laptop with 6 GB of VRAM.
It is shown the top 8 chunks from hybrid search.

| Automatic check | Result |
|---|---|
| Trap questions refused | 5/5 |
| Real questions answered | 45/48 |
| Answers citing a correct page | 44/45 |
| Key facts all present (24 questions with clear facts) | 19/24 |
| Citations to excerpts that don't exist | 0 |
| Average time per question | 2.3 s |

Each answer was also read and compared with the papers (AI-assisted grading):

| Grade | Real questions |
|---|---|
| Fully correct | 38/48 (79%) |
| Main point right, but with a false detail | 4 |
| Wrong | 3 |
| Refused although the papers have the answer | 3 |

How made-up answers are limited:

- The model cites excerpt numbers; the code looks up the real paper and page.
- The code warns about any number in an answer that is not in the cited text.
  In this test it raised 4 warnings, and 3 of them were real mistakes.

Known weaknesses: picking the wrong table when a page holds several, and
questions whose answer is in an equation. The prompt was improved once using
these same questions, so the scores may be slightly optimistic.

### Fair test: new questions, run once

The scores above come from questions used while building the system. These 8
were written afterwards and run once, with nothing changed for them.

| Type | Result |
|---|---|
| Numbers from tables | 2/2 correct |
| Trap questions | 2/2 refused |
| Everyday wording, explanations | 0/3 fully correct (1 right with a false detail, 1 vague, 1 refused) |
| Comparing two papers | 0/1 fully correct (incomplete) |

So the system is reliable for looking up facts, but weak at explanations asked
in everyday words. The 79% above is too optimistic for that kind of question.

## Your own documents

The scores above are for the five papers only. Uploaded documents use the same
search and the same checks, but their accuracy has not been measured.

- Up to 30 MB and 300 pages per PDF. Scanned pages can't be read.
- Only the extracted text is stored, in `uploads/`, which Git ignores.
- With the default local LLM, nothing leaves your computer. With a cloud LLM,
  the excerpts used for each answer are sent to that provider.

## Papers used

PDFs are not included in this repository. Download them and place them in
`data/` with these names:

| File name | Paper |
|---|---|
| `ghs_shift_invariant_cnn.pdf` | Singh, Bosilj, Cielniak - Accurate Shift Invariant CNNs Using Gaussian-Hermite Moments (arXiv 2603.17098) |
| `php_polar_harmonic_pooling.pdf` | Singh, Cielniak - Permutation-Invariant Polar Harmonic Pooling for Point-based Neural Networks |
| `aps_truly_shift_invariant_cnn.pdf` | Chaman, Dokmanic - Truly Shift-Invariant Convolutional Neural Networks (CVPR 2021) |
| `bow_pooling_point_clouds.pdf` | Zhang, Sun, Lian - BoW Pooling: A Plug-and-Play Unit for Feature Aggregation of Point Clouds (AAAI 2021) |
| `ii_guaranteed_invariances.pdf` | Rath, Condurache - Deep Neural Networks with Efficient Guaranteed Invariances (AISTATS 2023) |

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/check_setup.py
python eval/check_golden_set.py
python src/ingest.py
python eval/evaluate.py
```

To get written answers, install [Ollama](https://ollama.com/download), then:

```bash
ollama pull qwen3.5:4b
ollama create rag-qwen -f Modelfile
python src/answer.py "What is the main limitation of GHS?"
python eval/evaluate_answers.py
```

To use the web page, start the server and open http://127.0.0.1:8000
(API test page: http://127.0.0.1:8000/docs):

```bash
python -m uvicorn api:app --app-dir src
```

To run the API tests (no models or LLM needed):

```bash
python -m pytest
```

To use a different LLM, copy `.env.example` to `.env` and edit it.
