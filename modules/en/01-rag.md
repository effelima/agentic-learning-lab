# RAG and knowledge retrieval — learning path

## Mechanisms

In RAG, retrieval turns a query into candidate context; generation follows retrieval. Tokenization determines lexical overlap. This repository baseline uses SQLite FTS5: its tokenizer emits terms and BM25 ranks documents; it does not embed or generate answers. Embeddings represent text as vectors and can retrieve paraphrases, but proximity depends on the model and does not prove relevance. Chunking changes the unit, context and labels: small chunks lose context; large chunks dilute signals. A reranker reorders candidates but cannot recover documents absent from the candidate set. Precision@k is the relevant fraction in the top k, recall@k is coverage of relevant items, and MRR uses the first relevant rank. Retrieval evaluation does not measure generated-answer faithfulness; no-answer queries require separate abstention measures.

## Worked example

For “return deadline,” compare a document saying “returns within 14 days” with one repeating “deadline” about payment. FTS5 may favor overlap; a semantic encoder may favor paraphrase yet confuse the domain. Record retrieved IDs and relevance before inferring answer quality.

## Trade-offs and limits

Trade-offs: lexical search is local, inspectable and cheap but vocabulary-sensitive; vectors handle paraphrases better but require a model, index and calibration; hybrid search combines signals while adding weights and complexity; reranking can improve ordering under a latency budget. Hold k, corpus, query and labels fixed when comparing.

## Common misconceptions

1. “RAG is vector search”: RAG is a pipeline; retrieval can be lexical, vector or hybrid, while generation is a separate stage.
2. “High recall proves a good answer”: it measures recovery of labeled items, not synthesis or faithfulness.
3. “More chunks always help”: candidates and noise grow; so do cost and context.
4. “BM25 is relevance probability”: it is a ranking score, not a calibrated probability.

## Review questions

What observable difference separates retrieval failure from generation failure?
How can a tokenizer change a query with accents or stopwords?
Manually calculate precision@2, recall@2 and MRR for retrieved IDs [d2,d1] and labels {d1,d3}.
When should the system abstain, and which metric measures that decision?

## Practice and transfer

Beginner: run original-order and lexical on one fixture and count relevant IDs. Product: choose k under a context budget and explain false-positive cost. Engineer: implement a tokenizer variant, hold the dataset fixed and compare per query. Transfer: create a paraphrase and a no-answer query; declare labels and hypothesis before running.

## Assessment criteria

Assess: falsifiable prediction; correct calculation and explicit denominator; retrieval/generation distinction; per-query error interpretation; justified abstention; stated limits of the public fixture.

## Primary references

Primary sources: SQLite FTS5, §§4.3 Tokenizers and 5.1.1 bm25(): https://www.sqlite.org/fts5.html ; Lewis et al., Retrieval-Augmented Generation, §§2–3: https://arxiv.org/abs/2005.11401 ; Karpukhin et al., DPR, §2: https://arxiv.org/abs/2004.04906 ; Khattab & Zaharia, ColBERT, §3: https://arxiv.org/abs/2004.12832

## Progressive hints

1. Compare the same query and document IDs first.
2. Calculate the first relevant rank, then precision/recall at the same k.
3. Inspect tokenizer, candidates and per-query output before drawing conclusions about generation.
