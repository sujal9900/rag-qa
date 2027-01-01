# Research-paper question answering (hybrid RAG)

Ask questions about a set of research papers on invariance and equivariance
in neural networks. Answers come only from the papers, with page citations,
and the system says so when the papers don't contain the answer.

## Status

- [x] Stage 0: project setup
- [x] Stage 1: test set (53 questions, 5 of them traps)
- [x] Stage 2: read PDFs and split into chunks (189 chunks, 48/48 answers preserved)
- [x] Stage 3: keyword search (BM25) baseline
- [ ] Stage 4: meaning search (embeddings)
- [ ] Stage 5: hybrid search
- [ ] Stage 6: reranker
- [ ] Stage 7: answers with citations
- [ ] Stage 8: API (FastAPI)
- [ ] Stage 9: web interface

## Results

| Retrieval setup | Hit rate @ 4 | MRR @ 4 |
|---|---|---|
| Keyword only (BM25) | 83.3% (40/48) | 0.729 |
| Meaning only (embeddings) | - | - |
| Hybrid | - | - |
| Hybrid + reranker | - | - |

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
```
