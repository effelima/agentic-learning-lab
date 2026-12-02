# Memory and experiential learning — learning path

## Mechanisms

Episodic memory records a situated experience (task, state, action, outcome and context); semantic memory consolidates broader patterns. Retrieval selects records by relevance and validity, but similarity does not imply applicability. Consolidation must summarize without removing critical exceptions; forgetting or expiry reduces stale use but can erase exceptions. Runtime experiential learning changes context or selection policy without changing model weights; fine-tuning changes parameters. To test transfer, split training experiences from novel tasks by concept/family, include a no-memory baseline, and measure negative transfer, false citations and retrieval cost.

## Worked example

An experience “caching helped repeated catalog-X queries” has scope and date. For a novel query in service Y, memory should retrieve it as a hypothesis, not a rule. The tutor asks for an independent test and measures whether the suggestion helps or harms against a no-memory baseline.

## Trade-offs and limits

Episodic memory retains detail and provenance but grows; semantic memory reduces volume but may erase context; recent-window memory is simple but limited; vector retrieval can surface spurious associations. Privacy, expiry and correction/deletion belong in the design.

## Common misconceptions

1. “The agent learned because it remembered”: text retrieval does not demonstrate capability change or transfer.
2. “Semantic memory is always true”: it is lossy consolidation and can inherit errors.
3. “More memory is better”: staleness, conflict and distraction can cause negative transfer.
4. “Test experience can enter memory”: that contaminates generalization evaluation.

## Review questions

What distinguishes an episodic record from a semantic rule?
How can transfer be shown without reusing test data?
Which expiry policy preserves critical exceptions?
How can negative transfer be detected?

## Practice and transfer

Beginner: classify records as episode or rule and identify missing context. Product: choose expiry and assess impact of incorrect memory. Engineer: compare empty-memory and retrieval baselines on a family-held-out split; record citations, success and negative transfer. Transfer: create a novel task contradicting an old experience and test update/abstention.

## Assessment criteria

Assess provenance, split separation, no-memory baseline, temporal validity, conflict, negative transfer, forgetting policy and distinction from parameter updates.

## Primary references

Primary sources: Park et al., Generative Agents, §§4–5 (memory stream, retrieval, reflection), https://arxiv.org/abs/2304.03442 ; Packer et al., MemGPT, §§3–4, https://arxiv.org/abs/2310.08560 ; Sutton & Barto, Reinforcement Learning, §1.1, http://incompleteideas.net/book/RLbook2020.pdf

## Progressive hints

1. Record task, action, outcome and scope for one experience.
2. Keep held-out tasks out of memory and consolidation.
3. Compare against a no-memory baseline and look for negative transfer and expiry.
