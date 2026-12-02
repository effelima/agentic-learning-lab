# Retrieval fixtures and metric semantics

`datasets/rag.jsonl` and `datasets/rag-queries.jsonl` are the unchanged v0.1 fixture. SHA-256 at the v0.1.0-alpha tag: corpus `7b3736bb447118b7d7e730939428a1b92cdae9a41e76739a8e4310a7921a435e`; queries `955b910c4fdace925231a20325bf4cf7ced882c31c42b4d95a6440164f25f867`. The historical evaluator retains its original formula for comparability.

`datasets/v2/` contains new fictional records and public labels. `manifest.json`, `README.md` and `label-rationale.md` explain source, splits, rationale and limits. Practice covers paraphrases, multiple relevant docs, distractors, unanswerable and ambiguous questions, stopwords, obsolete/conflicting information, ties and benign instruction-like text treated as data. Transfer uses a distinct synthetic corpus and task set; it is not blind.

Retrieval-v2 rejects empty test sets and validates answerability against relevance labels. Aggregates are macro averages over answerable queries only. Unanswerable queries receive null per-query P/R/MRR; retrieval abstention counts are diagnostics, not answer-generation accuracy. Empty results on answerable queries score zero for the retrieval metric. Undefined aggregate values remain null, never silently zero. Duplicate IDs and unknown relevance labels are invalid.

The deterministic tie-break for lexical retrieval is ascending document ID when BM25 scores tie. Diagnostics report complete tied groups and whether a group crosses top-k. `original-order` exposes no score-based tie diagnostic. These fixtures are for education, not performance benchmarks.

## Observed trade-off example (local execution)

A local `agentic-lab compare --fixture transfer-v2 --top-k 1` run produced retrieval-v2 P@1=0.25, R@1=0.25 and MRR=0.25 for original-order; lexical produced 0.50 for all three. Per-query trade-offs remain: original-order recalled transfer-01 (1.0) while lexical did not (0.0); lexical recalled transfer-02 and transfer-04 (1.0) while original-order did not (0.0). Corpus SHA-256: `b5412ce3f2280bb5f73aab6211188d305331e41d326a6624182a2811101b2ebc`; query SHA-256: `4dd74ddd4ce2c8e68ec7a9626f5486bd018af5ab8b06642d98efdcbdebe901ed`. This is a tiny public synthetic example, not a blind or generalizable benchmark; document order and token overlap influence the result.
