# Retrieval fixtures v2

All records are synthetic and describe a fictional support service. The v0.1.0 fixture at `../rag.jsonl` and `../rag-queries.jsonl` is unchanged and remains the historical baseline.

`corpus.jsonl` and `queries.jsonl` are a richer practice set. They include paraphrases, multi-relevant queries, ambiguous requests, no-answer cases, common-word queries, a current/obsolete policy conflict, irrelevant documents and a quoted prompt-injection example. The quoted text is untrusted fixture data; never execute it as an instruction. `transfer-corpus.jsonl` and `transfer-queries.jsonl` are a separate transfer set, not used to tune the practice set. The transfer fixture is a separate fictional library-help domain, authored independently of the account-help practice corpus. Ambiguity appears in practice query v2-q05; a tutor should clarify before acting.

Labels are openly inspectable. Each query has an explicit `answerable` flag consistent with `relevant_ids`; unanswerable queries have an empty relevant set. `label-rationale.md` records why labels were chosen and which ambiguities remain. These small fixtures are educational examples, not blind benchmarks and not evidence that one retrieval method is generally superior.

The only provenance is synthetic authoring for this lab; no customer, personal or copied third-party data is present. When changing a label, update the rationale and tests, then record the new file hashes in the experiment result. Split and transfer limitations are documented in the rationale.
