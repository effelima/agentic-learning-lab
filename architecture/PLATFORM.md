# Educational implementation architecture

The current application is a local Python package and CLI. The learner’s own coding agent reads the curriculum and can invoke local commands; there is no hosted tutor, web server or provider integration.

## Components

- `curriculum.json` describes eight modules, language paths, prerequisites, outcomes, availability and difficulty tracks.
- `modules/` contains maintained Portuguese lessons and practice; `modules/en/` contains concise English learning paths.
- `challenges/` contains small public synthetic fixtures and challenge manifests. They are educational scaffolding, not a general simulation engine.
- `datasets/rag.jsonl` and `datasets/rag-queries.jsonl` are the unchanged historical v1 retrieval fixture. `datasets/v2/` contains labeled synthetic practice and transfer variants with provenance.
- `src/agentic_lab/core.py` defines versioned experiment and learner-progress contracts.
- `retrieval.py`, `evaluation.py` and `runner.py` implement a static retrieval environment, baseline and lexical strategy, independent metrics and result export.
- `strategies.py` provides explicit built-in and opt-in `module:factory` extension loading. Extensions execute in process and are not sandboxed.
- `progress.py` stores schema-v2 independent per-module learner state in a local ignored workspace or user data directory. Legacy v1 state is backed up and quarantined until the learner assigns its module.
- `resources.py` resolves canonical files from source or installed distribution. Packaging installs curriculum and fixtures under the platform data directory.

## Experiment flow

The runner passes query and corpus to retrieval strategies. Relevance labels are read by the evaluator after outputs are produced. This is logical separation, not a security boundary: labels are public, fixtures are visible, and code is not sandboxed. Result schema records hashes, versions, configuration, per-query diagnostics and undefined values explicitly.

Retrieval v1 retains the historical precision/recall/MRR formula. Retrieval v2 rejects empty query sets, declares answerability, reports answerable query metrics separately, records abstention diagnostics and uses null when no value is defined. Tie diagnostics are provided only by strategies that can inspect their scoring candidates.

## Supported and absent capabilities

Runnable reference: original-order control and SQLite FTS5 lexical retrieval. Modules 2–8 provide small fixtures and learner-built exercises, not complete engines. No vector embeddings, semantic/hybrid retrieval, answer generation, fine-tuning runtime, model judge, graph database, agent runtime, authentication, network service or cloud deployment is included. The basic tests require no model calls or large downloads.

## Privacy and limits

Progress and generated learner artifacts belong in ignored `.lab/`; exported outputs should be treated as learner-owned local data. Completion confirmation can be forged by an agent with CLI access. Structural checks do not establish evidence quality or learning. A deterministic fake validates its declared mechanics only.
