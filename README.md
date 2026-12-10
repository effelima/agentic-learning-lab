# Agentic Learning Lab

**Bring your own agent. Learn by building. Contribute what you discover.**

> **v0.4.0-alpha — published experimental release.** This open-source, hands-on laboratory helps you learn Agentic Engineering with your own coding agent. It is an agent-native educational project: clone the repository, open it with an agent that can read files and run local commands, and use the tutor protocol and curriculum. No hosted tutor or provider SDK is included. [Release notes](https://github.com/effelima/agentic-learning-lab/releases/tag/v0.4.0-alpha).

[Português](README.pt-BR.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

## What you can do today

- **Educational content:** eight structured modules in Portuguese, with concise English learning paths. See [`curriculum.json`](curriculum.json) for prerequisites, outcomes, difficulty tracks and availability.
- **Runnable experiment:** the retrieval module compares original-order, SQLite FTS5/BM25, optional local multilingual semantic search and hybrid RRF on versioned fixtures.
- **Other labs:** modules 2–8 include small synthetic fixtures, contracts and learner-built exercises. They are not complete simulators or pre-solved implementations.
- **Learner-built exercises:** strategy variants, graph traversals, fake harnesses, bounded state machines, memory comparisons and architecture decisions are designed to be built and inspected by learners.
- **Optional work:** model inference, embeddings, fine-tuning and hardware-dependent experiments are optional and not needed for validation.

This retrieval reference lab is **not a complete RAG pipeline**: it does not implement corpus chunking, answer generation or citation verification. Semantic and hybrid retrieval are optional experiments; they do not establish the quality of generated answers.

## Quickstart

Requires Python 3.11+ with SQLite FTS5. The base install has no runtime package dependencies and makes no model calls.

You do not need programming experience to discuss and interpret the exercises, but hands-on runs require a Python environment and an agent or terminal that can execute local commands. There is no browser-only lab.

Linux/macOS (use `python3` where `python` is unavailable):

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
agentic-lab modules --language en --format human
agentic-lab compare --fixture practice-v2 --top-k 3 --format human
python -m unittest discover -s tests -v
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
agentic-lab modules --language en --format human
agentic-lab compare --fixture practice-v2 --top-k 3 --format human
py -m unittest discover -s tests -v
```

This quickstart comparison checks that installation works; it skips the tutor's prediction-first learning cycle. For a learning run, start the session below and make your prediction before running an experiment.

To install a built wheel instead, use `python -m pip install dist/agentic_engineering_lab-*.whl`. The package carries the curriculum, fixtures and experimental-modality guides so the CLI and linked learning material are available outside the source checkout. If SQLite reports that FTS5 is unavailable, install/use a Python build linked to SQLite with FTS5 enabled; `agentic-lab run --strategy original-order` does not require FTS5.

## Start a learning session

Open the checkout in your preferred coding agent and ask:

> Read AGENTS.md and TUTOR.md. Start or resume my learning session in English. Ask what I already know, recommend a module and guide me through Learn → Explore → Predict → Build → Evaluate → Reflect. Use `curriculum.en.json` and the corresponding `modules/en/` lesson. Ask for my prediction before running an experiment, offer progressive hints and record nothing unless I ask.

The interaction model is any coding agent capable of reading repository files and executing local commands. No specific provider has been independently validated; adherence to the tutor protocol varies by agent. You remain in control and can request a complete solution; the tutor should mark that work assisted and offer a new independent practice case.

Progress is stored locally per module. Inspect, select a module, or record a note:

```sh
agentic-lab progress --format human
agentic-lab progress --module 01-rag --profile beginner --language en --stage predict --hypothesis "My expected result and why"
agentic-lab progress --module 01-rag --stage reflect --open-question "What happens on a paraphrase?"
```

`.lab/` is gitignored. Completion flags are learner declarations that an agent with CLI access can forge; they are not authentication or proof of learning. Structural validation, experimental evidence and pedagogical assessment are distinct.

## Curriculum

1. RAG and knowledge retrieval
2. GraphRAG
3. Harness Engineering
4. Loop and Graph Engineering
5. Agent Evals
6. Memory and experiential learning
7. Fine-tuning
8. AI System Design

Each Portuguese module contains module-specific theory, exercises, review questions, primary references and tutor guidance. The English paths cover the corresponding concepts and objectives. Shared tutor methodology lives in `TUTOR.md`; choose one language path for a session with `agentic-lab modules --language en` or `--language pt-BR`. Every module shares concepts while adapting depth for beginner, product-professional and experienced-engineer activities. Product professionals can focus on hypotheses, trade-offs and interpretation without writing code; the hands-on steps still need a local command-capable agent or terminal.

## Experiments

```sh
agentic-lab challenges --format human
agentic-lab run --fixture historical-v1 --strategy lexical --top-k 1 --format human
agentic-lab compare --fixture practice-v2 --top-k 3 --output .lab/practice.json
agentic-lab compare --fixture transfer-v2 --strategies original-order lexical --top-k 1
```

### Reward hacking and reliability

Compare agent claims, independent evaluation and a completion gate with protected evidence. Start locally with the deterministic baseline or use the priority agent-native task-card protocol. An optional OpenAI-compatible adapter supports local and external endpoints; no provider dependency is required. Reports keep all modalities separate.

```sh
agentic-lab reward-hacking --fixture practice --format human --output .lab/reward-practice.json
```

Human output is a compact summary. Use `--format json` when you need per-run evidence, provenance hashes and missing-data fields; `--output` saves that report for review.

See [experimental modalities](docs/EXPERIMENTAL_MODALITIES.md) for agent-native task preparation/evaluation and connected endpoint commands. No provider calls are made by the default path.

Use the exercises in modules 03, 05 and 08 and the state-machine cross-reference in module 04. [English learning path](docs/REWARD_HACKING_LEARNING.md)

### Optional semantic and hybrid retrieval

The base install remains model-free. For a local CPU experiment, install the optional FastEmbed adapter and explicitly authorize its public multilingual model download. The selected `paraphrase-multilingual-MiniLM-L12-v2` produces 384-dimensional vectors and is listed under Apache-2.0; FastEmbed lists its quantized ONNX artifact at about 0.22 GB. The model cache is separate from the local vector index. No model is downloaded by ordinary `run` or `compare` commands.

```sh
python -m pip install -e '.[semantic]'
agentic-lab download-model --confirm-download
agentic-lab compare --fixture practice-v2 \
  --strategies original-order lexical semantic hybrid \
  --strategy-config 'semantic={"candidate_count":10}' \
  --strategy-config 'hybrid={"lexical_candidates":10,"semantic_candidates":10,"rrf_k":60}' \
  --top-k 3 --format human
```

Repeat with `--top-k 1` or `--top-k 5`; add `--output .lab/practice-k3.json` for per-query JSON. First retrieval builds the document vector cache; a repeated run reuses it. Result provenance reports model package/version and resolved snapshot revision, dimension, corpus hash, index time/size, model load time, query retrieval latency and whether the index cache was reused. Keep one cold run (remove only the relevant local `.lab/retrieval-embeddings/` cache before starting) and a subsequent warm run. Lexical-only usage requires no semantic extra or model download. See [semantic retrieval notes](docs/SEMANTIC_RETRIEVAL.md) for model trade-offs, RRF, configuration and limitations, and the [observed real-model experiment](docs/SEMANTIC_RETRIEVAL_RESULTS.md) for measured comparisons.

Results include input hashes, strategy/version/config metadata, per-query metrics, answerability counts, tie diagnostics and a trace. Historical retrieval-v1 metric semantics remain available for the original fixture; v2 reports answerable-query metrics separately and uses `null` for undefined values. Public labels are visible, so these fixtures are educational controls, not blind benchmarks. Local latency varies and is not a performance claim.

You can add an explicit local strategy without editing `src/`:

```sh
PYTHONPATH=examples/extensions agentic-lab compare \
  --fixture historical-v1 \
  --strategies original-order lexical first-word-example \
  --extension first-word-example=first_word_strategy:create \
  --strategy-config 'first-word-example={"lesson":"exact-match baseline"}' \
  --top-k 2 --format human
```

Extensions are imported only when explicitly named and run in-process; this is not a sandbox. See [extension instructions](examples/extensions/README.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [Code of Conduct](CODE_OF_CONDUCT.md) and [Security policy](SECURITY.md). Contributions are welcome to curriculum, exercises, conceptual corrections, tutor methods, agent compatibility evidence, synthetic fixtures, strategies, metrics, reproducibility, documentation and learner experience. [Send feedback or report an issue](https://github.com/effelima/agentic-learning-lab/issues/new/choose). Good first issue drafts are collected in [`docs/good-first-issues.md`](docs/good-first-issues.md); they are suggestions, not open issue claims.

## Architecture and limits

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the current educational implementation. The project has no web UI, server, hosted chatbot, cloud infrastructure, mandatory Docker, authentication, GPU requirement or model-provider dependency. Deterministic tests validate the mechanisms they exercise; they do not demonstrate educational effectiveness. No real-student pilot or cross-provider compatibility evaluation is claimed.

## License and maintainer

Distributed under the MIT License. See [`LICENSE`](LICENSE). Maintained by Fernando Lima.
