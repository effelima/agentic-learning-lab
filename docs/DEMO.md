# Terminal demo

The commands below run the synthetic retrieval fixture. They do not represent a human learning session.

```sh
agentic-lab modules
agentic-lab compare --top-k 1 --output .lab/comparison.json
python -c 'import json; d=json.load(open(".lab/comparison.json")); [print(r["strategy"]["id"], "P@1", r["metrics"]["precision@1"], "R@1", r["metrics"]["recall@1"], "MRR", r["metrics"]["mrr"], "context chars", r["metrics"]["context_characters"]) for r in d["runs"]]'
```

On the included four-query fixture at `top_k=1`, a verified run produced:

```text
original-order P@1 0.25 R@1 0.25 MRR 0.25 context chars 424.0
lexical-fts5 P@1 1.0 R@1 1.0 MRR 1.0 context chars 383.0
```

The lexical fixture intentionally contains direct word clues. This is a software/demo result, not a general benchmark claim. Exact run IDs and local latency vary. For a learning session, make a prediction before running, inspect the returned documents, discuss a limitation and record only your own notes with `agentic-lab progress`.
