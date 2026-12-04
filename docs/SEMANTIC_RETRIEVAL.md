# Optional semantic and hybrid retrieval

The basic installation remains lexical-only and has no model download. Semantic and hybrid strategies use a real local encoder through FastEmbed, CPU ONNX Runtime and cosine similarity. Their document index is local under `.lab/retrieval-embeddings/`; model files live in FastEmbed's user cache. The project makes no API calls.

## Model choice

The initial candidate is `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` through the FastEmbed ONNX export. Its model card declares support for 50 languages and Apache-2.0 licensing. FastEmbed's supported-model catalog lists 384 dimensions and an approximately 0.22 GB quantized ONNX artifact. Portuguese and English are both in the upstream model's supported language list. FastEmbed uses ONNX Runtime and supports CPU execution without installing PyTorch.

The project does not bundle FastEmbed source or model weights. The optional FastEmbed `0.8.0` dependency is Apache-2.0; the selected Qdrant ONNX export is also Apache-2.0. The measured run used model snapshot `faf4aa4225822f3bc6376869cb1164e8e3feedd0`; see the [model card at that immutable revision](https://huggingface.co/Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q/tree/faf4aa4225822f3bc6376869cb1164e8e3feedd0). The repository's own content remains under the MIT license.

Alternatives considered in the FastEmbed catalog:

| Candidate | Catalog size | Dimensions | Language fit | License | Decision |
| --- | ---: | ---: | --- | --- | --- |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 0.22 GB | 384 | Multilingual, includes Portuguese and English | Apache-2.0 | Selected as a compact, single-model bilingual starting point |
| `sentence-transformers/paraphrase-multilingual-mpnet-base-v2` | 1.00 GB | 768 | Multilingual | Apache-2.0 | Larger artifact and vectors; no evidence yet that its extra size helps these fixtures |
| `intfloat/multilingual-e5-large` | 2.24 GB | 1024 | Multilingual | MIT | Much larger model and index; disproportionate for the small local lab |
| `BAAI/bge-small-en-v1.5` | 0.067 GB | 384 | English | MIT | Smaller, but does not meet the Portuguese/English requirement |

The size values are FastEmbed catalog estimates, not measurements on this machine. Model quality is not established for this project yet. Model weights are not bundled or committed. First use is an explicit action:

```sh
python -m pip install -e '.[semantic]'
agentic-lab download-model --confirm-download
```

FastEmbed is pinned as an optional dependency to `0.8.0`. The CLI's model download command requires `--confirm-download`; ordinary retrieval never allows an implicit download. Without the package or cached model, semantic/hybrid use returns an actionable error and lexical strategies remain available.

## Strategies and configuration

Compare the same fixture, query labels and final `top-k`:

```sh
agentic-lab compare --fixture practice-v2 \
  --strategies original-order lexical semantic hybrid \
  --strategy-config 'semantic={"candidate_count":10}' \
  --strategy-config 'hybrid={"lexical_candidates":10,"semantic_candidates":10,"rrf_k":60,"lexical_weight":1.0,"semantic_weight":1.0}' \
  --top-k 3 --format human
```

Repeat at other final cutoffs, for example:

```sh
for k in 1 3 5; do
  agentic-lab compare --fixture practice-v2 \
    --strategies original-order lexical semantic hybrid \
    --strategy-config 'semantic={"candidate_count":10}' \
    --strategy-config 'hybrid={"lexical_candidates":10,"semantic_candidates":10,"rrf_k":60}' \
    --top-k "$k" --output ".lab/practice-k${k}.json"
done
```

Use `--fixture historical-v1`, `practice-v2` or `transfer-v2` for the included sets. `historical-v1` remains unchanged. Existing evaluator semantics and metric names are preserved. Per-query output records retrieved IDs/scores and metrics; run provenance includes corpus/query hashes, model identifier and package version, resolved Hugging Face snapshot revision when exposed by FastEmbed, embedding dimension and configuration, model load time, document-index time and size, query retrieval latency, and whether the document vector cache was hit. Undefined metrics remain `null`.

To measure a cold index, remove only `.lab/retrieval-embeddings/` for the workspace before the run; the next run with the same model/config/corpus is warm. The first cold run includes document embedding time as indexing time; query embedding is included in retrieval latency. Model loading time is reported separately. Do not compare latency across different hardware as a model-quality claim.

The cache key uses the model ID, pinned FastEmbed package version, resolved model snapshot revision (or the pinned package registry fallback), vector dimension, encoder threading configuration and ordered document IDs/text. It is stored as local JSON, written atomically with restrictive permissions where supported, and excluded by `.gitignore`. Changing any key component yields a new cache file. A cache hit skips document encoding, not query encoding.

## RRF

Hybrid search asks lexical and semantic retrieval for independent candidate lists. For a document at one-based rank `r` in list `i`, it adds `weight_i / (c + r)` to the fused score. The default smoothing constant is `c=60`; equal weights are `1.0`. The fused list is sorted by descending score, then document ID ascending for deterministic ties. The configured `lexical_candidates` and `semantic_candidates` bound the input lists; the CLI `--top-k` bounds the final output.

RRF combines rank evidence without treating BM25 scores and cosine values as commensurate. It can help when the two rankings complement each other, but it cannot restore a relevant document omitted from both candidate lists. It can also amplify correlated errors. Candidate counts, weights and `c` are experimental parameters, not universal defaults. No cross-encoder reranker is included.

## Interpreting the experiment

Run the same comparison over all three included datasets and at multiple `top-k` values. Inspect answerable and unanswerable queries separately, then look at individual cases: exact identifiers, paraphrases/synonyms, semantically close irrelevant documents, current/obsolete contradictions, stopwords, ties and no-answer cases. Evaluate both lexical wins and vector/hybrid losses. Fixtures are small and their labels are visible; they are teaching controls, not blind benchmarks. Precision@k, Recall@k and MRR evaluate retrieval labels, not generated answer correctness, grounding or faithfulness. No answer generator is implemented here.

The first real-model comparison, including per-query observations, cold/warm timings, cache sizes and resolved model provenance, is recorded in [Semantic Retrieval Results](SEMANTIC_RETRIEVAL_RESULTS.md). It is a small local experiment, not a general quality claim.

## Validation status

The mathematical, ranking, cache-contract and fusion tests use deterministic vectors and do not validate model quality. A real-model integration run was executed after the explicit local model download; its exact package, model revision and measured results are in [Semantic Retrieval Results](SEMANTIC_RETRIEVAL_RESULTS.md). Portuguese and English inference and an offline cached-model run were confirmed. Do not treat this small fixture run as a general model-quality or human-learning evaluation.

## Primary references

- FastEmbed supported models (model size, dimension and license catalog): https://qdrant.github.io/fastembed/examples/Supported_Models/
- FastEmbed 0.8.0 source and Apache-2.0 license: https://github.com/qdrant/fastembed/tree/v0.8.0
- FastEmbed `TextEmbedding` API, including CPU provider and `local_files_only`: https://github.com/qdrant/fastembed/blob/main/fastembed/text/text_embedding.py
- FastEmbed installation and ONNX Runtime description: https://qdrant.github.io/fastembed/
- Sentence Transformers multilingual models and supported languages: https://sbert.net/docs/sentence_transformer/pretrained_models.html
- Selected model card and license: https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
- Robertson & Zaragoza, “The Probabilistic Relevance Framework: BM25 and Beyond”: https://doi.org/10.1561/1500000019
- Cormack, Clarke & Buettcher, “Reciprocal rank fusion outperforms Condorcet and individual rank learning methods”: https://doi.org/10.1145/1571941.1572114
