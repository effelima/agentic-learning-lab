# RAG and knowledge retrieval

## Outcomes and prerequisites

By the end, you should compare lexical, vector and hybrid ranking; explain what each retrieval metric measures; identify a semantic false positive; and recommend a strategy from evidence and constraints. Prerequisites: basic Python, lists/dictionaries and familiarity with text search. If BM25 or vectors are new, begin with the examples below.

## Mechanisms

RAG separates retrieving passages from generating an answer. A retriever accepts a query and ranks documents; a generator may then use those documents. A missing relevant candidate is different from an answer fabricated despite correct evidence. This implementation runs retrieval and evaluation only; it does not generate answers.

**Lexical search.** SQLite FTS5 tokenizes and indexes text. The existing strategy creates an OR query from question tokens and uses BM25 to rank documents containing at least one matching term. BM25 combines term contributions, reduces the influence of common terms and partially normalizes for document length. Its score is useful for ranking, not a calibrated probability. The tokenizer and OR query affect accents, punctuation, frequent words and identifiers.

**Embeddings and vector search.** A neural encoder maps text to a sequence of numbers (a vector). During training, related texts are brought closer in a shared space; inference applies learned weights without changing the model. This lab's encoder is multilingual, so Portuguese and English queries and documents can be compared without language prefixes. A vector is neither an explanation nor a relevance label. The implementation calculates cosine similarity: `dot(q, d) / (norm(q) * norm(d))`. Cosine compares direction and ignores magnitude; a high value means proximity according to that encoder, not factual truth.

**Indexing and chunking.** The lab encodes each fixture document and stores vectors locally. The cache key includes model, library version, dimension and the ordered corpus content; changing these invalidates the index. Real corpora are usually split into chunks before indexing. Tiny chunks separate evidence from context; large chunks mix topics, increase tokens and may obscure matches. Changing chunking requires new labels because the evaluated unit changed.

**Fusion.** Hybrid retrieval combines positions, not incompatible BM25 and cosine scores. For each document, Reciprocal Rank Fusion (RRF) sums `weight / (c + position)` across rankings; the default `c=60` smooths position differences. A document ranked well in both lists gains support. A document absent from a list gets no contribution from it. Weights and candidate counts are configurable. RRF does not know relevance; it can promote two correlated lists and cannot recover a document excluded by candidate limits.

**Reranking.** A cross-encoder reads a query and candidate together and recalculates compatibility. It may reorder candidates, but cannot recover a document excluded earlier; it requires additional inference. It is outside this lab.

## Worked example

Consider “How do I cancel a purchase?” and documents: (A) “To close the order, choose Cancel”; (B) “Purchases over $500 require approval”; (C) “Order 8F21: cancellation confirmed.” Lexical search may find C through “cancellation,” but not necessarily A if tokenization or wording differs. An encoder may bring “cancel” and “close” together; it may also rank B highly because it shares “purchase.” An identifier such as `8F21` favors lexical matching. Record IDs, labels and positions before interpreting them.

Existing metrics are computed over document labels: Precision@k divides relevant results in top-k by k; Recall@k divides them by the total labeled relevant items; MRR uses the first relevant rank. They evaluate retrieval, not generated-answer correctness, completeness or faithfulness. For an unanswerable query, recall and MRR are undefined and remain `null`; separately inspect whether retrieval returned anything and whether the system should abstain.

## Trade-offs and limits

| Method | Possible advantage | Cost and limit |
| --- | --- | --- |
| Original order | Simple control for detecting fixture-order effects | Does not inspect text |
| Lexical/BM25 | Names, codes, rare terms and explicit matches | Paraphrases with no shared tokens may disappear |
| Semantic | Paraphrases and equivalent vocabulary | Thematic false positives; model, memory, index and latency overhead |
| Hybrid/RRF | Complementary lexical and vector signals | More components and configuration; RRF cannot repair poor lists |

Larger `top-k` often increases coverage and also irrelevant candidates. The multilingual MiniLM used by the FastEmbed adapter has 384 dimensions and an Apache-2.0 license; FastEmbed's catalog lists its quantized ONNX artifact at about 0.22 GB. FastEmbed uses ONNX Runtime and runs on CPU. This reduces dependencies compared with Sentence Transformers + PyTorch; it does not mean zero memory use. First use requires an explicit download and local storage. Results, speed and quality depend on hardware, model, corpus and query; there is no universal winner.

## Common misconceptions

1. **“High cosine means the document answers the question.”** Cosine compares vectors in a learned space; same-topic, contradictory or obsolete documents may be close. Inspect the passage and label.
2. **“Semantic search replaces BM25.”** Codes, rare names, versions and numbers can be decisive lexical signals. Compare query classes, not only averages.
3. **“RRF averages the scores.”** RRF sums rank-based contributions. The original score scales are not used; a result outside the candidate limit cannot be recovered by fusion.
4. **“Retrieval recall measures RAG answer quality.”** Recall measures coverage of labeled documents; it does not assess generation, evidence use, citations or correct abstention.
5. **“More top-k documents always help.”** More context can recover evidence and also add noise, context length and downstream cost.

## Assessment criteria

Before comparing, fix dataset and hashes, `k`, relevant IDs, model and configuration. State a falsifiable hypothesis and acceptable cost. Inspect per-query results, P@k, R@k, MRR, abstention, retrieval latency, indexing time and index size. Separate cold runs (no cached vectors) from warm runs. Investigate counterexamples and handle no-answer data separately. Do not tune on the transfer fixture and then present it as an independent test.

Assess: (a) falsifiable prediction; (b) correct calculation with denominator; (c) explanation of a ranking and a failure; (d) retrieval/generation distinction; (e) recommendation tied to requirements and cost; (f) documented limitation and counterexample.

### What the local comparison showed

On `practice-v2` at `k=3`, semantic and hybrid reached MRR 0.917, above lexical (0.722); hybrid retrieved slightly more labeled relevant items (Recall@3 0.889 vs. 0.861). This was not a universal win: on `transfer-v2`, semantic MRR was 0.750, hybrid 0.667 and lexical 0.500; on `historical-v1`, query-aware strategies tied on aggregate metrics. For the refund-policy query, every strategy ranked the obsolete document first. Similarity and rank fusion do not infer freshness or resolve contradictions.

For “extend the return date,” original order won because of the fixture's position; semantic confused an extension with a late return, and RRF moved the relevant item to rank three. For the support-phone query, semantic and hybrid found the negative-evidence record while lexical returned no documents. Yet semantic and hybrid returned candidates for all three unanswerable `practice-v2` queries: vector proximity is not an abstention rule. Full results for `k=1,3,5`, individual cases, latency and cold/warm caching are in [`docs/SEMANTIC_RETRIEVAL_RESULTS.md`](../../docs/SEMANTIC_RETRIEVAL_RESULTS.md).

The experiment used FastEmbed 0.8.0 and ONNX export revision `faf4aa4225822f3bc6376869cb1164e8e3feedd0`. FastEmbed noted a change to mean pooling; the library version and model revision are part of provenance because encoder changes alter vectors. Warm runs reduced document indexing from hundreds of milliseconds to roughly 1–3 ms on this host, but did not remove model loading or query inference. Do not generalize these timings to other hardware or corpora.

## Review questions

1. Which observable difference separates a retrieval failure from a generation failure?
2. How do tokenization, term frequency and document length affect BM25 ranking?
3. Calculate cosine similarity between `[1,0]` and `[1,1]`. Why is it not a probability?
4. Calculate Precision@2, Recall@2 and MRR for `[d2,d1]` with relevant IDs `{d1,d3}`. State each denominator.
5. How can RRF combine lexical rank 1 and semantic rank 3 with `c=60`? What happens to a document outside both candidate lists?
6. Give a case where lexical search should beat semantic search and explain the evidence to check.
7. Why does better retrieval recall not prove generated-answer quality?

## Practice and transfer

### Beginner

1. Hand-calculate cosine for `[1, 0]` against `[1, 0]`, `[0, 1]` and `[1, 1]`. Explain why the last value is not “50% relevant.”
2. Predict which strategy should find an exact order ID and which may find a paraphrase. Run the same fixture and `k` across original-order, lexical, semantic and hybrid.
3. Use progressive hints: first compare retrieved IDs; then inspect labels and rank; finally inspect the model/cache configuration. Do not inspect the answer key before writing a prediction.

### Product professional

Choose a search scenario (policy help, catalog lookup or support articles). Set a context budget, a latency budget, and the relative harm of missing evidence versus including irrelevant context. Compare metrics by query class and cold/warm costs. Recommend a strategy and name one case where your choice could fail.

### Experienced engineer

Vary `semantic_candidates`, `lexical_candidates`, `rrf_k`, weights and `top-k` one factor at a time. Investigate exact identifiers, stopwords, paraphrase, contradiction and semantic lookalikes. Extend the documented strategy contract or add a separately labeled fixture; state reproducibility limits. Do not turn the public fixtures into blind benchmark claims.

### Transfer challenge

Create a small, independently labeled domain and include at least: one paraphrase, one exact identifier, one semantically similar negative, one contradictory or obsolete passage, and one no-answer query. Record label rationale and a prediction before running any strategy. Compare at two `k` values and explain where your preferred method loses.

## Progressive hints

1. Keep the query, corpus, labels and `k` fixed.
2. Compare IDs and ranks before reading aggregate metrics.
3. Separate model loading, document indexing, query retrieval and generation; only the first three are represented here.

## Primary references

Primary sources: the technical references below support the mechanisms summarized in this lesson.

- SQLite FTS5, §4.3 “Tokenizers” and §5.1.1 “The bm25() function”: https://www.sqlite.org/fts5.html
- Robertson & Zaragoza, “The Probabilistic Relevance Framework: BM25 and Beyond,” §§2–3: https://doi.org/10.1561/1500000019
- Sentence Transformers, multilingual models and supported languages: https://sbert.net/docs/sentence_transformer/pretrained_models.html
- FastEmbed supported models (listed dimensions, license and size): https://qdrant.github.io/fastembed/examples/Supported_Models/
- FastEmbed `TextEmbedding` API and CPU/cache/local-files-only options: https://github.com/qdrant/fastembed/blob/main/fastembed/text/text_embedding.py
- Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” §§2–3: https://arxiv.org/abs/2005.11401
- Cormack, Clarke & Buettcher, “Reciprocal rank fusion outperforms Condorcet and individual rank learning methods”: https://doi.org/10.1145/1571941.1572114

This is the project's educational synthesis, not a human-expert review. Verify the source for the claim used in your experiment.
