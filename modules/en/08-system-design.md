# AI system design — learning path

## Mechanisms

Design starts with measurable requirements and failure classes, not model choice. Decompose the flow into ingestion, retrieval, decision, tool, persistence and observability, with explicit trust boundaries. Reliability needs budgets, timeouts, fallbacks, idempotency and degraded behavior; security covers data, untrusted instructions, authorization and side effects. Operational metrics include p50/p95 latency, error rate, cost per task and quality by segment; none substitutes for another. An ADR records context, alternatives, decision and revisable consequences. A threat model identifies asset, actor, boundary and testable mitigation. Cost includes calls, tokens, index, storage, human review and failures.

## Worked example

A fictional system answers refund-policy questions. Requirements: cite a current source, abstain when evidence is missing, stay under a stated p95 target and never issue a refund without confirmation. Flow: authentication → versioned retrieval → cited answer → human confirmation → idempotent tool. Index failure should degrade to abstention, not invented policy.

## Trade-offs and limits

A larger model may improve quality but raise cost/latency; local retrieval improves control and updates but needs data and evaluation; human approval reduces irreversible effects while adding latency; caching saves cost and risks staleness. Choices depend on criticality and stated requirements.

## Common misconceptions

1. “The model is the architecture”: system quality includes data, harness, interface, operations and recovery.
2. “Fallback always keeps service available”: an unsafe fallback may violate requirements; abstention can be valid degradation.
3. “P95 replaces reliability”: tail latency says nothing about correctness, privacy or critical failures.
4. “A threat model is a generic checklist”: threats depend on concrete assets, actors, flows and boundaries.

## Review questions

Which requirement is automatically testable and which needs judgment?
Which failure leads to safe abstention?
Where are untrusted data and irreversible effects?
Which ADR consequence should be monitored after release?

## Practice and transfer

Beginner: draw the flow and mark trust boundaries. Product: prioritize conflicting requirements and define acceptance criteria. Engineer: write an ADR, threat model and failure-detection-recovery matrix; include per-scenario cost/latency. Transfer: redesign for offline mode and show which guarantees change.

## Assessment criteria

Assess measurable requirements, compared alternatives, trust boundaries, failures and degradation, observability, costs, trade-offs and validation plan.

## Primary references

Primary sources: NIST AI RMF 1.0, §§5–6 (Govern/Map/Measure/Manage), https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf ; NIST SP 800-218, SSDF practices, https://csrc.nist.gov/pubs/sp/800/218/final ; Google SRE Book, “Service Level Objectives”, https://sre.google/sre-book/service-level-objectives/

## Progressive hints

1. List measurable requirements and assets before choosing components.
2. For each failure, record detection, response and user consequence.
3. Connect trust boundary, metric, cost limit and validation evidence.

## Reward hacking and reliability

Draw the trust boundaries and justify your controls in an ADR. [Learning path](../../docs/REWARD_HACKING_LEARNING.md)
