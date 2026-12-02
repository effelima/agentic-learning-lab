# Explicit strategy extension

The example is intentionally small and weak: it returns documents containing the query's first exact token. It does not implement semantic search. Its purpose is to show that a learner can register an external strategy without editing `src/`.

From the repository root, with the project installed:

```sh
PYTHONPATH=examples/extensions agentic-lab compare \
  --fixture historical-v1 \
  --strategies original-order lexical first-word-example \
  --extension first-word-example=first_word_strategy:create \
  --strategy-config 'first-word-example={"lesson":"exact-match baseline"}' \
  --top-k 2 --format human
```

The factory is imported only because the user explicitly names `module:factory`. The extension runs in the same Python process and is not sandboxed. Never load untrusted code, datasets, or contribution files as extensions.
