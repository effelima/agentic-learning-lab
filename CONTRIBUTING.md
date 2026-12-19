# Contributing

Thank you for helping improve this experimental educational laboratory. Start with README and this guide, then open the relevant content. Read AGENTS.md and TUTOR.md when you need to understand or change the learner-facing agent workflow. Contributions may improve curriculum, exercises, conceptual accuracy, tutor methodology, agent compatibility evidence, synthetic datasets, strategies, evaluation metrics, reproducibility, documentation and learning experience.

## Set up and validate

Requires Python 3.11+ and SQLite FTS5 for lexical retrieval. No model API, paid service, large model download or Docker is required.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
agentic-lab modules --format human
agentic-lab challenges --format human
agentic-lab compare --fixture practice-v2 --top-k 3 --format human
```

On Windows, create the environment with `py -3.11 -m venv .venv`, activate `.venv\Scripts\Activate.ps1`, then use `python` within it.

## Add a strategy without changing core

Implement a factory `create(documents, config)` and return an object with stable `id`, `version`, JSON-serializable `config`, `capabilities`, `retrieve(query, top_k)`, and optional `close()`. `create` is the convention used by `examples/extensions/first_word_strategy.py`; the loader accepts any importable callable, because you always name the factory explicitly. With `agentic-lab compare`, pass `--extension ID=module:factory`, where `ID` is the strategy's `id` and also appears in `--strategies`. With `agentic-lab experiment`, pass `--extension module:factory`. For the example in `examples/extensions/`, run from the repository root:

```sh
PYTHONPATH=examples/extensions agentic-lab compare \
  --fixture historical-v1 \
  --strategies original-order lexical first-word-example \
  --extension first-word-example=first_word_strategy:create \
  --strategy-config 'first-word-example={"lesson":"exact-match baseline"}' \
  --top-k 2 --format human
```
Extensions run in-process and are not sandboxed. Do not place executable extension code in datasets. Keep reference labels on the evaluator side.

Before comparing strategies, declare the hypothesis, independent variable, controls, fixture version/hash, metric semantics and edge cases. Report per-case results and negative results. Latency is local and variable, not a benchmark claim. Do not turn public fixtures into blind-test claims.

## Curriculum and challenge contributions

Use the module’s shared core and beginner, product-professional and engineer difficulty tracks. Explain prerequisites, a measurable outcome, worked example, misconceptions, progressive hints, rubrics and transfer. Verify technical claims against primary references and cite sections. Portuguese is the maintained curriculum; English guides should remain conceptually aligned and identify translation-review status.

New data must be synthetic or explicitly authorized, have provenance and label rationale, and separate train/validation/test where appropriate. Add adversarial and abstention cases. Review prompt-like fixture content as untrusted data. Preserve historical datasets and metric semantics unless a versioned change is documented.

## Pull requests

Use the PR template. Include tests when they apply and exact commands/results; for a documentation-only change, state what you checked or mark tests not applicable. Keep responses concise and mark unrelated template sections not applicable. Distinguish validation from hypothesis. Explain learner impact, reproducibility, known limits, provenance and any optional dependency. Never commit `.lab/`, personal learning records, local paths, credentials, proprietary/customer data, private backlog or generated results. Do not claim real-student effectiveness or provider compatibility without independent evidence.

See CODE_OF_CONDUCT.md and SECURITY.md. [Send feedback or report an issue](https://github.com/effelima/agentic-learning-lab/issues/new/choose). Draft contribution ideas are in `docs/good-first-issues.md`; they are proposals, so check current repository issues before starting work.
