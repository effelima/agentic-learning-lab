# Experiment architecture

Agentic Learning Lab is a local educational project. A learner's existing coding agent reads the curriculum and guides the study session. It is not part of the experiment being scored and the project makes no model API calls.

```mermaid
flowchart LR
  L[Learner] --> T[User's coding agent / tutor]
  T --> C[Curriculum and tutor protocol]
  T --> P[Local progress in .lab/]
  T --> CLI[Local CLI]
  CLI --> R[Experiment runner]
  R --> S[Retrieval strategy]
  S --> E[Static retrieval environment]
  R --> V[Independent evaluator]
  D[Synthetic documents] --> E
  Q[Synthetic queries] --> R
  A[Reference labels] --> V
  R --> O[Versioned JSON result]
```

## Current implementation

- `src/agentic_lab/core.py` defines typed contracts for a challenge, run config, action, observation, strategy, evaluator, result and learner progress.
- `src/agentic_lab/retrieval.py` loads synthetic JSONL fixtures and implements the original-order baseline and real SQLite FTS5/BM25 lexical strategy.
- `src/agentic_lab/runner.py` runs registered strategies, validates outputs, records traces and fixture hashes, and sends reference labels to evaluation after strategy output.
- `src/agentic_lab/evaluation.py` calculates Precision@k, Recall@k and MRR independently of strategy code.
- `src/agentic_lab/cli.py` exposes curriculum/challenge listing, experiments, comparison, JSON export and progress.
- `src/agentic_lab/progress.py` validates and stores learner-approved notes locally under ignored `.lab/`.

The static fixtures and their labels are part of the repository. This separation is logical, not a blind benchmark or a security boundary. The experiment evaluates retrieval only; it does not generate answers or evaluate a complete RAG pipeline.

## Metrics and limits

For each labeled query, Precision@k is the count of distinct relevant documents among the first k divided by k. Recall@k is the count of distinct relevant documents among the first k divided by the number of reference relevant documents. A query with no reference relevant documents has recall 0. MRR is the reciprocal rank of the first relevant result, or 0 when none is retrieved. Values are macro-averaged across queries. Duplicate retrieved IDs count once. An empty set of labeled queries returns zero-valued metrics.

The context measure is the number of Unicode characters in retrieved documents, not model tokens. Latency is measured locally and varies. Unknown tokens and costs are represented as null. The small, clue-rich fixture is for learning and cannot support general search-quality claims.

## Adding an experiment

Implement a strategy with `id`, `version` and `retrieve(query, top_k)`, add it to `STRATEGY_FACTORIES`, and test it on the same fixtures. The evaluator receives labels separately. New curriculum challenges should declare their schema version, environment, metrics, requirements and honest experiment availability. Keep learner progress in `.lab/` and do not add a server or hosted tutor.
