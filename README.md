# Research-paper question answering (hybrid RAG)

Ask questions about a set of research papers on invariance and equivariance
in neural networks. Answers come only from the papers, with page citations,
and the system says so when the papers don't contain the answer.

## Status

- [x] Stage 0: project setup
- [x] Stage 1: test set (53 questions, 5 of them traps)
- [x] Stage 2: read PDFs and split into chunks (189 chunks, 48/48 answers preserved)
- [x] Stage 3: keyword search (BM25) baseline
- [x] Stage 4: meaning search (embeddings)
- [x] Stage 5: hybrid search (chosen: hybrid, top 8 chunks)
- [x] Stage 6: reranker (tested, not used)
- [ ] Stage 7: answers with citations
- [ ] Stage 8: API (FastAPI)
- [ ] Stage 9: web interface

## Results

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
- Passing 8 chunks instead of 4 helped more than any change of search method.

### Limits

- The test set is small: one question is worth about 2 percentage points, so
  small differences between methods are not reliable.
- Settings were chosen on the same questions used to report the scores.
- A hit means a correct page was found, not that every part of the answer was.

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
