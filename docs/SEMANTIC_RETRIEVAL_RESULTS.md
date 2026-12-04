# Semantic and hybrid retrieval — observed experiment results

These are local retrieval-only measurements recorded for the `v0.3.0-alpha` source release with the selected model revision below. Reproduction commands appear at the end. They are not a blind benchmark, a generated-answer evaluation, a cross-provider test, or evidence of human learning effectiveness. Fixtures and labels were not changed or used to retune strategy parameters.

## Reproduction and provenance

- Runtime: Python 3.12, Linux x86_64, FastEmbed `0.8.0`, ONNX Runtime `1.32.0`, `CPUExecutionProvider`.
- Model alias: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
- Resolved model source: `Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q`.
- Resolved snapshot revision: `faf4aa4225822f3bc6376869cb1164e8e3feedd0`.
- Embedding dimension: 384. Model export license: Apache-2.0. FastEmbed's catalog estimate is 0.22 GB; unique downloaded model and auxiliary files in this run occupied 252,141,480 bytes. No weights or caches are tracked by Git.
- FastEmbed 0.8.0 emits an upstream warning that this model now uses mean pooling rather than the earlier CLS pooling behavior. The package version and resolved model revision are recorded with each run; changing either invalidates the embedding cache.
- A Portuguese smoke check encoded “Como cancelar minha compra?” and “Quero desfazer o pedido que fiz.” into 384-dimensional vectors; cosine was 0.542106. An English pair (“How do I cancel my purchase?” / “I want to undo the order I placed.”) also produced two 384-dimensional vectors; cosine was 0.422811. These confirm real multilingual inference and vector shape only; the values are not relevance scores or quality thresholds.

The upstream [Qdrant model card at the resolved revision](https://huggingface.co/Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q/tree/faf4aa4225822f3bc6376869cb1164e8e3feedd0) identifies Apache-2.0 and the quantized ONNX export. Its [model card README](https://huggingface.co/Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q/blob/faf4aa4225822f3bc6376869cb1164e8e3feedd0/README.md) documents it as a quantized port of the [Sentence Transformers multilingual model](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2). The model artifacts remain outside the repository.

Experiment parameters were fixed across all runs: semantic `candidate_count=10`; hybrid `lexical_candidates=10`, `semantic_candidates=10`, `rrf_k=60`, equal weights 1.0; final `top-k` was 1, 3 or 5. The same original-order, SQLite FTS5/BM25, semantic and hybrid strategies ran against each dataset at each cutoff. Three unanswerable practice queries are excluded from answerable Precision/Recall/MRR means by the existing evaluator semantics; abstention is reported separately.

## Precision@k / Recall@k / MRR

Each cell is `P@k / R@k / MRR`, averaged over answerable queries. Results are identical for cold and warm vector-index runs; only latency/indexing differs.

| Dataset | k | Original order | Lexical/BM25 | Semantic | Hybrid/RRF |
| --- | ---: | ---: | ---: | ---: | ---: |
| historical-v1 | 1 | 0.250 / 0.250 / 0.250 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| historical-v1 | 3 | 0.250 / 0.750 / 0.458 | 0.333 / 1.000 / 1.000 | 0.333 / 1.000 / 1.000 | 0.333 / 1.000 / 1.000 |
| historical-v1 | 5 | 0.200 / 1.000 / 0.508 | 0.200 / 1.000 / 1.000 | 0.200 / 1.000 / 1.000 | 0.200 / 1.000 / 1.000 |
| practice-v2 | 1 | 0.167 / 0.056 / 0.167 | 0.667 / 0.389 / 0.667 | 0.833 / 0.556 / 0.833 | 0.833 / 0.556 / 0.833 |
| practice-v2 | 3 | 0.167 / 0.194 / 0.222 | 0.278 / 0.472 / 0.722 | 0.500 / 0.861 / 0.917 | 0.500 / 0.889 / 0.917 |
| practice-v2 | 5 | 0.200 / 0.528 / 0.289 | 0.233 / 0.639 / 0.722 | 0.333 / 0.944 / 0.917 | 0.300 / 0.889 / 0.917 |
| transfer-v2 | 1 | 0.250 / 0.250 / 0.250 | 0.500 / 0.500 / 0.500 | 0.500 / 0.500 / 0.500 | 0.500 / 0.500 / 0.500 |
| transfer-v2 | 3 | 0.250 / 0.750 / 0.458 | 0.167 / 0.500 / 0.500 | 0.333 / 1.000 / 0.750 | 0.333 / 1.000 / 0.667 |
| transfer-v2 | 5 | 0.200 / 1.000 / 0.521 | 0.150 / 0.750 / 0.563 | 0.200 / 1.000 / 0.750 | 0.200 / 1.000 / 0.667 |

The historical-v1 results match the preserved historical metric contract. No fixture, labels, or evaluator semantics were altered.

## Cold and warm runtime observations

“Cold” means the model had already been downloaded and was loaded from the local model cache, but that strategy's document-vector index file was removed before the run. “Warm” repeats the same command with the document index present. Model loading remains necessary for each process and is measured separately. Retrieval latency below is the sum of strategy retrieval calls over the fixture's queries. Index size is the serialized document-vector cache file per strategy; semantic and hybrid used separate cache directories here so each could be measured cold independently.

| Dataset | k | Original retrieval cold/warm ms | Lexical retrieval cold/warm ms | Semantic retrieval cold/warm ms | Hybrid retrieval cold/warm ms | Indexing cold/warm ms (semantic; hybrid) | Index bytes per strategy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| historical-v1 | 1 | 0.008 / 0.007 | 0.248 / 0.245 | 47.0 / 57.3 | 47.8 / 50.7 | 81.8 / 1.3; 87.0 / 1.3 | 46,832 |
| historical-v1 | 3 | 0.013 / 0.013 | 0.253 / 0.252 | 57.7 / 53.7 | 49.2 / 51.7 | 86.0 / 1.3; 80.1 / 1.3 | 46,832 |
| historical-v1 | 5 | 0.016 / 0.019 | 0.247 / 0.258 | 47.6 / 58.3 | 61.4 / 53.5 | 86.7 / 1.3; 84.3 / 1.3 | 46,832 |
| practice-v2 | 1 | 0.014 / 0.013 | 0.369 / 0.378 | 115.8 / 123.5 | 130.2 / 125.0 | 329.9 / 2.6; 336.9 / 2.4 | 94,259 |
| practice-v2 | 3 | 0.024 / 0.053 | 0.383 / 0.375 | 123.0 / 119.5 | 136.2 / 117.6 | 320.7 / 2.5; 338.6 / 2.5 | 94,259 |
| practice-v2 | 5 | 0.041 / 0.030 | 0.407 / 0.399 | 116.3 / 118.1 | 131.1 / 118.0 | 326.9 / 2.6; 314.0 / 2.5 | 94,259 |
| transfer-v2 | 1 | 0.007 / 0.007 | 0.287 / 0.292 | 53.1 / 58.7 | 64.3 / 58.0 | 151.5 / 1.7; 143.9 / 1.7 | 62,691 |
| transfer-v2 | 3 | 0.013 / 0.013 | 0.314 / 0.306 | 57.0 / 53.8 | 57.2 / 63.2 | 153.5 / 1.7; 147.9 / 1.7 | 62,691 |
| transfer-v2 | 5 | 0.017 / 0.019 | 0.310 / 0.369 | 64.6 / 63.9 | 54.5 / 58.9 | 166.9 / 1.8; 159.1 / 1.7 | 62,691 |

Model load time, measured separately, was about 0.89–1.20 seconds per strategy initialization on this CPU host. Cold document encoding took about 82–339 ms; warm cache read and validation took about 1.3–2.6 ms. Retrieval-call latency did not reliably decrease on warm runs because query embeddings are recomputed and process/model loading is outside that retrieval timer. Small timings vary with host load and are not performance claims.

Both cold and warm comparisons ran with `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`; an additional smoke command blocked socket connections and still completed from the cached model. It produced practice-v2 P@3 0.500 with zero network socket attempts.

## Per-query wins and failures

The practice-v2 fixture contains nine queries total: six answerable and three unanswerable. The transfer fixture contains four queries. Some examples at k=3:

| Query | Relevant IDs | Original order | Lexical | Semantic | Hybrid | Observation |
| --- | --- | --- | --- | --- | --- | --- |
| practice-v2 `v2-q01` duplicate-looking account entries | r01, r02, r11 | r01, r02, r03 | r01, r03, r09 | r02, r07, r01 | r01, r03, r05 | Semantic recovers two relevant documents; hybrid's consensus ranking keeps only one in the top three. |
| practice-v2 `v2-q04` current refund timing | r08, r12 | r01, r02, r03 | r07, r10, r12 | r07, r08, r02 | r07, r08, r12 | Hybrid retrieves both relevant records, but all ranked the explicitly obsolete r07 first. High rank similarity did not resolve freshness. |
| practice-v2 `v2-q09` public support phone number | r09 | r01, r02, r03 | *(none)* | r09, r04, r02 | r09, r04, r02 | Semantic and hybrid recover the negative evidence despite different query vocabulary; lexical abstains. |
| transfer-v2 `transfer-01` extend a borrowed item's return date | l1 | l1, l2, l3 | l3, l7, l8 | l3, l1, l7 | l3, l7, l1 | Original order wins because l1 is first in this fixture; semantic confuses an extension with late return, and RRF pushes l1 to rank 3. |
| transfer-v2 `transfer-03` charge for returning a book late | l3 | l1, l2, l3 | l6, l2, l7 | l2, l3, l6 | l2, l6, l3 | Semantic ranks the relevant passage second; hybrid ranks it third after fusing two noisy lists; lexical misses it in its top three. |

On practice-v2, the lexical strategy returned no documents for two of three unanswerable queries (abstention rate 0.667); semantic and hybrid returned documents for all three (0.0 abstention rate). Original-order also returned documents for all three. These data show that semantic proximity alone does not provide abstention. The current evaluator reports this separately and does not count unanswerable results as relevant hits.

## Interpretation and limits

- Lexical search remains fast, simple and strong on explicit wording; it retrieved no result for the support-phone query because the query wording did not match the fixture's phrasing.
- Semantic retrieval improved answerable mean metrics on practice-v2 and the transfer fixture, but it ranked a late-fee document ahead of the relevant extension policy. This small sample does not establish general superiority.
- Hybrid matched semantic on some queries and improved practice-v2 Recall@3 by a small amount, but it did not dominate: it lost a relevant item relative to semantic at practice-v2 k=5 and ranked relevant transfer results below semantic on two inspected queries.
- The original-order control can appear strong when a relevant item happens to be early in a fixture; it is a control, not a query-aware strategy.
- None of these retrieval metrics evaluates a generated answer, citation faithfulness or whether an agent should act. No exact identifier query was labeled in these datasets, so no empirical identifier-retrieval conclusion is claimed.
- Datasets are small, synthetic, hand-labeled and public. Timing is machine-specific. No reranker, answer generator or abstention threshold is included.

## Reproducing the paired run

The selected model can remain in a local cache and the per-workspace embedding indexes remain gitignored:

```sh
python -m pip install -e '.[semantic]'
agentic-lab download-model --confirm-download --cache-dir .lab/models/fastembed
agentic-lab compare --fixture practice-v2 \
  --strategies original-order lexical semantic hybrid \
  --strategy-config 'semantic={"cache_dir":".lab/models/fastembed","vector_cache":".lab/semantic-study/indexes/practice-v2/semantic","candidate_count":10}' \
  --strategy-config 'hybrid={"cache_dir":".lab/models/fastembed","vector_cache":".lab/semantic-study/indexes/practice-v2/hybrid","lexical_candidates":10,"semantic_candidates":10,"rrf_k":60}' \
  --top-k 3 --format human
```

Set `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1` to enforce local-only validation. Remove only the configured semantic/hybrid vector-cache directories immediately before the cold run; repeat without removing them for the warm run. Repeat with `--fixture historical-v1` and `--fixture transfer-v2`, and `--top-k 1` and `--top-k 5`. The integration run stored JSON exports only in ignored `.lab/semantic-study/results/`.
