# Experiment architecture

Agentic Learning Lab is a local educational project. The learner’s own coding agent reads the curriculum and supports study; it is not a hosted component, and the project makes no model API calls.

```mermaid
flowchart LR
  L[Learner] --> T[User's coding agent / tutor]
  T --> C[Curriculum and tutor protocol]
  T --> P[Local per-module progress]
  T --> CLI[Local CLI]
  CLI --> R[Experiment runner]
  R --> S[Explicit strategy]
  S --> E[Local experiment environment]
  R --> V[Independent evaluator]
  D[Synthetic documents] --> E
  Q[Synthetic queries] --> R
  A[Reference labels] --> V
  R --> O[Versioned result]
```

## Current implementation

- `curriculum.json` and `curriculum.en.json` provide the Portuguese and English module manifests. The English guide is concise and outcome-aligned, not reviewed line by line as a translation.
- `modules/` provides Portuguese learning material for eight modules; `modules/en/` provides English learning paths.
- `challenges/` contains small synthetic fixtures. Only retrieval has a runnable reference experiment; modules 2–8 are learner-built fixture scaffolds, not finished simulators.
- `datasets/rag.jsonl` and `datasets/rag-queries.jsonl` preserve the original v1 retrieval fixture. `datasets/v2/` adds labeled practice and transfer data.
- `src/agentic_lab/core.py` defines versioned contracts. `retrieval.py`, `evaluation.py` and `runner.py` implement the static retrieval lab and evaluation. Optional `semantic.py` separates the FastEmbed adapter, local vector cache, cosine retrieval and RRF fusion; `strategies.py` registers those strategies without changing the experiment contract.
- `strategies.py` permits explicit `module:factory` extension loading; imported extension code runs in-process and is not sandboxed.
- `progress.py` stores independent versioned module records locally and quarantines old state that lacks reliable module provenance.
- `resources.py` and `setup.py` install the canonical manifests, curriculum and fixtures with the Python package.

The runner passes corpus and queries to strategies; reference labels are read after outputs for evaluation. This is logical separation, not a blind benchmark or security boundary. The retrieval lab is not a complete RAG pipeline and does not generate answers. Semantic retrieval uses an optional CPU ONNX model; ordinary commands load it from local cache only. `agentic-lab download-model --confirm-download` is the explicit model-fetch action. Semantic index cache files are local, corpus/model/config keyed and gitignored.

## Metric semantics

Retrieval-v1 preserves the historical Precision@k, Recall@k and MRR formulas. Retrieval-v2 declares query answerability, averages over answerable queries, keeps unanswerable metrics undefined (`null`), and reports abstention diagnostics separately. Empty query sets and inconsistent labels are rejected. Lexical tie order is deterministic by ascending document ID; tie diagnostics report groups at the top-k boundary. See `metrics-and-fixtures.md`.

## Limits

There is no hosted inference, answer generation, cross-encoder reranking, hosted tutor, web UI, server, cloud runtime, graph database, required GPU or universal simulator. Model download and inference are optional; the vector model has not been evaluated on real users, and deterministic tests do not establish embedding quality. Public fixtures have visible labels and cannot be treated as blind benchmarks. Automated checks validate code and fixture contracts, not learning effectiveness or cross-provider tutor adherence.
