# Reproducible terminal walkthrough

The transcript below is actual deterministic CLI output from the v0.2.0-alpha source snapshot on Python 3.12.3 and SQLite FTS5. It is a software demonstration, not a learner session, tutor evaluation or evidence of educational effectiveness. No learner progress is created.

```console
$ agentic-lab modules --format human
01-rag               RAG e recuperação de conhecimento — runnable_reference_lab
02-graphrag          GraphRAG — runnable_synthetic_fixture
03-harness           Harness Engineering — runnable_synthetic_fixture
04-loop-and-graph    Loop e Graph Engineering — runnable_synthetic_fixture
05-evaluations       Agent Evals — runnable_synthetic_fixture
06-agent-learning    Memória e aprendizado experiencial — runnable_synthetic_fixture
07-fine-tuning       Fine-tuning — runnable_synthetic_fixture
08-system-design     AI System Design — runnable_synthetic_fixture

$ agentic-lab challenges --format human
02-graphrag-lab v1.0.0 [guided_fixture_scaffold] — Graph path provenance
03-harness-lab v1.0.0 [guided_fixture_scaffold] — Enforce tool budgets and idempotency under injected failures
04-loop-and-graph-lab v1.0.0 [guided_fixture_scaffold] — Exercise bounded state transitions and evidence-based stopping
05-evaluations-lab v1.0.0 [guided_fixture_scaffold] — Judge explicit synthetic outcome cases
06-agent-learning-lab v1.0.0 [guided_fixture_scaffold] — Compare experience retrieval on held-out synthetic tasks
07-fine-tuning-lab v1.0.0 [guided_fixture_scaffold] — Identify a deliberate train-test leakage case
08-system-design-lab v1.0.0 [guided_fixture_scaffold] — Design a constrained local evidence system
retrieval-basics v1.0 [runnable_reference_lab] — Compare original-order and lexical retrieval on the same synthetic queries.

$ agentic-lab compare --fixture practice-v2 --top-k 3 --format human
strategy                  P@k      R@k      MRR  answerable  unanswerable
original-order        0.166667 0.194444 0.222222           6             3
lexical               0.277778 0.472222 0.722222           6             3
```

All practice labels are public and hand-authored. These values illustrate how the declared fixture exercises the strategies; they are not a blind benchmark or general performance claim. See [metric and fixture notes](metrics-and-fixtures.md).
