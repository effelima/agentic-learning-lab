# GraphRAG — learning path

## Mechanisms

A graph represents entities as nodes and typed relations as edges; each claim should retain source, passage and time interval. Construction includes extraction, entity normalization, alias resolution and validation: errors propagate across paths. Retrieval may find neighbors or answer a multi-hop query, but a path does not prove causality. Corpus-scale GraphRAG may also summarize communities; it is not synonymous with any graph traversal. Document search is strong when evidence appears in a passage; graphs help when a question composes structured relations. Costs include extraction, updates, entity resolution and path explainability.

## Worked example

Synthetic graph: “Team A adopted caching” (source s1, valid in March) and “caching reduced latency in service X” (s2, April). A multi-hop query connects team→cache→service. If s2 contradicts the relation in May, retrieval must honor validity and show both sources rather than merge claims.

## Trade-offs and limits

Trade-offs: graphs expose relations and paths, but construction is costly and extraction-prone; documents preserve wording and context but require evidence composition. Edge-level provenance supports audits; time handling without reliable intervals creates false freshness. Bounded traversal controls neighbor explosion.

## Common misconceptions

1. “A path proves causality”: edges and sequences encode declared relations; causality needs its own evidence design.
2. “Same-name entities are identical”: aliases and homonyms need contextual resolution and explicit confidence.
3. “GraphRAG is always better for global questions”: community summaries cost resources and may omit exceptions; compare on a fixed corpus and query.
4. “More hops mean more context”: they also increase noise and spurious combinations.

## Review questions

Which fields let you audit an edge back to its source?
How should two conflicting relations with different time periods be handled?
When is document retrieval the more appropriate baseline?
Which extraction error propagates most in your graph?

## Practice and transfer

Beginner: draw three nodes and four typed edges with sources. Product: compare multi-hop coverage with text retrieval and estimate update cost. Engineer: implement bounded traversal returning path and provenance; include a stale and a conflicting edge. Transfer: model a new dependency network and explain why the path does not establish causality.

## Assessment criteria

Assess typing, provenance, entity resolution, temporal handling, hop bound, document baseline comparison, and distinction between association and causality.

## Primary references

Primary sources: Edge et al., From Local to Global: A Graph RAG Approach to Query-Focused Summarization, §§2–3, https://arxiv.org/abs/2404.16130 ; Hogan et al., Knowledge Graphs, §2, https://arxiv.org/abs/2003.02320

## Progressive hints

1. List nodes and typed edges before traversal.
2. Attach source_id and a validity interval to every edge used in the path.
3. Bound hops and compare path provenance with original document passages.
