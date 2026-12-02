# Contributing

Thanks for helping make agentic-systems education more useful and reproducible. Contributions are welcome in:

- Curriculum clarity, conceptual corrections, examples and translations.
- New exercises, progressive hints, review questions and assessment criteria.
- Tutor methodology and learning experience feedback.
- Coding-agent compatibility reports with the agent/version and observed behavior.
- Synthetic datasets and challenge cases.
- Experimental retrieval strategies, environments and evaluation metrics.
- Tests, packaging, reproducibility and documentation.

## Local validation

Use Python 3.11+ and SQLite with FTS5. From a fresh checkout:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
agentic-lab modules
agentic-lab challenges
agentic-lab compare --top-k 1
```

The basic lab has no runtime package dependencies, model calls, credentials or large model downloads. The initial editable install may need to fetch its build backend. Once installed, basic experiments run locally.

## Educational content

Use `curriculum.json` to understand each module's objectives, prerequisites, requirements, availability, example, exercise, hypothesis, references, hints, review questions, assessment and completion criteria. Label new material clearly as a runnable experiment, learner-built exercise, conceptual alternative or optional dependency. Do not imply that an experiment is runnable when it is only described.

Keep exercises open-ended so learners can reason and implement with their tutor. Do not commit personal learning records or present invented learner responses as evidence.

## Code and experiments

Before changing an experimental strategy, state the hypothesis, independent variable, controls, fixture and version, metrics and edge cases. Strategies must not receive evaluator labels. Add deterministic tests for invalid input, ties, empty results, duplicate IDs and metric semantics where relevant. A local mock validates infrastructure, not model quality.

Implement the `Strategy` protocol (`id`, `version`, `retrieve(query, top_k)`) and register a factory in `STRATEGY_FACTORIES` in `src/agentic_lab/retrieval.py`. Compare registered strategies on the same fixtures using `agentic-lab compare --strategies original-order lexical my-strategy --top-k 2`.

## Pull requests

Use the pull request template. Keep changes focused, describe validation actually performed, note educational impact and limitations, and do not include `.lab/`, private data, credentials, generated artifacts, or unreviewed third-party content.
