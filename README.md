# Agentic Learning Lab

**Bring your own agent. Learn by building. Contribute what you discover.**

Learn Agentic Engineering with your own coding agent. An open-source, hands-on laboratory for building, experimenting and evaluating agentic systems.

> **Alpha:** this project is experimental. The curriculum spans eight topics, but only the retrieval module currently includes a runnable reference experiment. Other modules are guided exercises, conceptual paths, or optional model/hardware-dependent work.

## How it works

Clone the repository, open it in a coding agent that can read files and run local commands, and use that agent as your tutor. The agent guides you through Learn → Explore → Predict → Build → Evaluate → Reflect. There is no hosted tutor or additional model API in this project. Actual adherence to the tutor protocol varies by agent and has not been independently tested across providers.

The code keeps teaching separate from experiments: the tutor helps the learner, a strategy performs retrieval, and an independent evaluator compares results with synthetic reference labels. The public fixture labels are inspectable, so they are not blind benchmarks or a security boundary.

## Quickstart

Requirements: Python 3.11 or later and SQLite compiled with FTS5 enabled. The lab has no runtime Python dependencies. A network connection may be needed for the initial package installation; after setup, the basic experiments run locally without model downloads or credentials.

```sh
git clone https://github.com/effelima/agentic-learning-lab.git
cd agentic-learning-lab
python -m venv .venv
. .venv/bin/activate                 # Windows: .venv\Scripts\activate
python -m pip install -e .
python -m unittest discover -s tests -v
agentic-lab modules
agentic-lab compare --top-k 1 --output .lab/comparison.json
```

Run either strategy or compare them on the same fixture:

```sh
agentic-lab run --strategy original-order --top-k 1
agentic-lab run --strategy lexical --top-k 1
agentic-lab compare --strategies original-order lexical --top-k 1
```

The JSON artifact records fixture hashes, configuration, retrieved IDs and scores, Precision@k, Recall@k, MRR, context characters, measured latency, trace, and unknown resource values as `null`. Run IDs and latency vary; deterministic results and quality metrics should match for the same code, fixtures and configuration.

## Start learning

Open the repository root in your coding agent and send:

> Read AGENTS.md, TUTOR.md, and ROADMAP.md. Start or resume my Agentic Learning Lab session. If `.lab/progress.json` exists, summarize it without inventing anything; otherwise ask a short diagnostic and recommend a module. Guide me one step at a time through Learn, Explore, Predict, Build, Evaluate, and Reflect. Ask me to predict and try before giving a complete solution. Use the local CLI for experiments and distinguish experiment evidence from evidence of my understanding.

If your agent does not automatically read repository instructions, explicitly ask it to read those files. The existing module lessons are in Portuguese; technical onboarding and contributor documentation are in English. Learners can ask their tutor to guide them in another language.

Progress is stored locally in the ignored `.lab/progress.json` file. It is not uploaded. A new tutor session can read the file and continue from the recorded module, stage, learner notes, experiment references and next step. Module completion requires the learner's explanation, prediction, experiment evidence, reflection and confirmation.

## Curriculum and experiment availability

| Module | Topic | Availability |
| --- | --- | --- |
| 1 | [RAG and knowledge retrieval](modules/01-rag/THEORY.md) | Runnable reference retrieval lab; not a complete RAG generation pipeline |
| 2 | [GraphRAG](modules/02-graphrag/THEORY.md) | Guided, learner-built graph retrieval exercise |
| 3 | [Harness Engineering](modules/03-harness/THEORY.md) | Guided, learner-built deterministic harness exercise |
| 4 | [Loop and Graph Engineering](modules/04-loop-and-graph/THEORY.md) | Guided, learner-built state-machine exercise |
| 5 | [Agent Evals](modules/05-evaluations/THEORY.md) | Guided, learner-built evaluation cases |
| 6 | [Memory and experiential learning](modules/06-agent-learning/THEORY.md) | Conceptual path with deterministic alternatives |
| 7 | [Fine-tuning](modules/07-fine-tuning/THEORY.md) | Conceptual path; training is optional and may require extra hardware/packages |
| 8 | [AI System Design](modules/08-system-design/THEORY.md) | Guided design exercise; can be completed on paper |

See [ROADMAP.md](ROADMAP.md) and [curriculum.json](curriculum.json) for objectives, prerequisites, examples, exercises, references, progressive hints, assessment criteria and requirements. Content availability does not imply that an experiment is already implemented.

## The runnable retrieval lab

The first lab uses a small synthetic corpus, an original-order baseline and real lexical search using SQLite FTS5/BM25. Compare `original-order` and `lexical`, vary `--top-k`, and inspect the actual retrieved documents and metrics. Lexical matching is not semantic search. The lab evaluates retrieval, not generated answers or end-to-end RAG quality.

The built-in fixture includes direct lexical clues. Results from this small teaching example do not support general claims about which retrieval method is better. Metric definitions and edge cases are in [the public architecture guide](docs/ARCHITECTURE.md); a terminal walkthrough is in [docs/DEMO.md](docs/DEMO.md).

## Contribute

Contributions are welcome in curriculum improvements, new exercises, conceptual corrections, tutor methodology, coding-agent compatibility reports, synthetic datasets, strategies, evaluation metrics, reproducibility and documentation. See [CONTRIBUTING.md](CONTRIBUTING.md), the [community roadmap](ROADMAP.md), and GitHub issue templates.

## Limitations

- This is an experimental educational project, not a hosted tutor or a full RAG product.
- Only the retrieval module has a runnable reference experiment; other module exercises are learner-built or conceptual.
- The fixture is tiny and its labels are visible to repository users.
- No human learning pilot or cross-agent compatibility study is claimed.
- Coding-agent instruction following varies; the protocol cannot enforce provider behavior.
- Fine-tuning or model-based exercises are optional and may require external packages, hardware or separately approved resources.

## License and maintainer

Released under the MIT License in [LICENSE](LICENSE). Maintained by [Fernando](https://github.com/effelima).
