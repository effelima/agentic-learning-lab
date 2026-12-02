# Datasets

# Datasets

Use dados sintéticos ou autorizados. Documente origem, versão, rótulos, divisão de treino/teste, limitações e licença quando aplicável.

`rag.jsonl` (documents) and `rag-queries.jsonl` (queries and reference relevant IDs) are version 1.0 synthetic public fixtures. The runner records SHA-256 hashes of both files. Preserve stable IDs when editing; update expected tests and record the changed fixture hashes in experiment artifacts. Labels are passed only to the evaluator after strategies return. Because repository users can inspect them, these fixtures are not blind or secure benchmark data. The corpus is intentionally tiny for teaching and cannot support broad quality claims.
