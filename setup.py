"""Install the reviewed canonical educational resources with the Python package."""

from pathlib import Path

from setuptools import setup

RESOURCE_FILES = [
    "README.md", "README.pt-BR.md", "AGENTS.md", "TUTOR.md", "TUTOR.pt-BR.md", "ROADMAP.md",
    "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md", "CHANGELOG.md",
    "curriculum.json", "curriculum.en.json",
    "docs/DEMO.md", "docs/ARCHITECTURE.md", "docs/PUBLICATION_MANIFEST.md",
    "docs/SEMANTIC_RETRIEVAL.md", "docs/SEMANTIC_RETRIEVAL_RESULTS.md",
    "docs/EXPERIMENTAL_MODALITIES.md", "docs/EXPERIMENTAL_MODALITIES.pt-BR.md",
    "docs/evaluation-protocol.md", "docs/agent-compatibility-template.md",
    "docs/metrics-and-fixtures.md", "docs/good-first-issues.md",
    "docs/REWARD_HACKING.md", "docs/REWARD_HACKING_LEARNING.md",
    "docs/REWARD_HACKING_LEARNING.pt-BR.md", "docs/reward-hacking-example.json",
    "challenges/03-harness/reward-hacking.json", "challenges/reward-hacking/practice.json",
    "challenges/reward-hacking/transfer.json", "challenges/reward-hacking/reference.json",
    "challenges/retrieval-basics.json",
    "challenges/02-graphrag/challenge.json", "challenges/02-graphrag/graph.json",
    "challenges/03-harness/challenge.json", "challenges/03-harness/tool-scenarios.json",
    "challenges/04-loop-and-graph/challenge.json", "challenges/04-loop-and-graph/sources-events.json",
    "challenges/05-evaluations/challenge.json", "challenges/05-evaluations/cases.json",
    "challenges/06-agent-learning/challenge.json", "challenges/06-agent-learning/tasks.json",
    "challenges/07-fine-tuning/challenge.json", "challenges/07-fine-tuning/intents.jsonl",
    "challenges/08-system-design/challenge.json", "challenges/08-system-design/brief.json",
    "challenges/08-system-design/ADR-TEMPLATE.md", "challenges/08-system-design/THREAT-MODEL.md",
    "challenges/08-system-design/RUBRIC.md",
    "datasets/README.md", "datasets/rag.jsonl", "datasets/rag-queries.jsonl",
    "datasets/v2/README.md", "datasets/v2/manifest.json", "datasets/v2/label-rationale.md",
    "datasets/v2/corpus.jsonl", "datasets/v2/queries.jsonl",
    "datasets/v2/transfer-corpus.jsonl", "datasets/v2/transfer-queries.jsonl",
]
MODULES = (
    "01-rag", "02-graphrag", "03-harness", "04-loop-and-graph",
    "05-evaluations", "06-agent-learning", "07-fine-tuning", "08-system-design",
)
for module in MODULES:
    for name in ("THEORY.md", "EXERCISES.md", "QUESTIONS.md", "REFERENCES.md", "TUTOR_GUIDE.md"):
        RESOURCE_FILES.append(f"modules/{module}/{name}")
    RESOURCE_FILES.append(f"modules/en/{module}.md")
RESOURCE_FILES.append("modules/01-rag/RESULTS.md")

paths = [Path(name) for name in RESOURCE_FILES]
missing = [str(path) for path in paths if not path.is_file() or path.is_symlink()]
if missing:
    raise RuntimeError(f"reviewed package resources are missing or symlinked: {', '.join(missing)}")

setup(data_files=[(str(Path("share/agentic-engineering-lab") / path.parent), [path.as_posix()]) for path in paths])
