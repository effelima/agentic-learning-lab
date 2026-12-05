"""Versioned contracts for local experiments and learning progress."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Protocol

SCHEMA_VERSION = "1.0"
PROGRESS_SCHEMA_VERSION = "2.0"


@dataclass(frozen=True)
class Document:
    id: str
    text: str


@dataclass(frozen=True)
class Query:
    id: str
    query: str


@dataclass(frozen=True)
class Retrieval:
    document_id: str
    score: float | None = None


@dataclass(frozen=True)
class Action:
    query_id: str
    query: str
    top_k: int


@dataclass(frozen=True)
class Observation:
    query_id: str
    query: str
    documents: tuple[Document, ...]
    retrievals: tuple[Retrieval, ...] = ()


@dataclass(frozen=True)
class ChallengeSpec:
    id: str
    version: str
    module: str
    objective: str
    environment_id: str
    environment_version: str
    evaluator_id: str
    evaluator_version: str
    metrics: list[str]
    limits: dict[str, Any]
    schema_version: str = SCHEMA_VERSION
    availability: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ChallengeSpec:
        if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("challenge manifest has unsupported schema")
        unknown = set(data) - {"schema_version", "id", "version", "module", "objective", "environment", "evaluator", "metrics", "limits", "availability"}
        if unknown:
            raise ValueError(f"unknown challenge fields: {', '.join(sorted(unknown))}")
        try:
            environment, evaluator = data["environment"], data["evaluator"]
            if not all(isinstance(value, str) and value for value in (data["id"], data["version"], data["module"], data["objective"], environment["id"], environment["version"], evaluator["id"], evaluator["version"])):
                raise ValueError("challenge identifiers and versions must be non-empty strings")
            metrics, limits = data["metrics"], data["limits"]
            if not isinstance(metrics, list) or not metrics or any(not isinstance(item, str) for item in metrics) or not isinstance(limits, dict):
                raise ValueError("challenge metrics must be strings and limits must be an object")
            availability = data.get("availability")
            if "availability" in data and (not isinstance(availability, str) or not availability):
                raise ValueError("challenge availability must be a non-empty string")
            return cls(data["id"], data["version"], data["module"], data["objective"],
                       environment["id"], environment["version"], evaluator["id"], evaluator["version"],
                       metrics, limits, data["schema_version"], availability)
        except (KeyError, TypeError) as exc:
            raise ValueError(f"invalid challenge manifest: {exc}") from exc


@dataclass(frozen=True)
class RunConfig:
    challenge_id: str
    challenge_version: str
    strategy_id: str
    strategy_version: str
    top_k: int
    dataset_hash: str
    seed: int | None = None
    limits: dict[str, int | float | None] = field(default_factory=dict)
    environment_config: dict[str, Any] = field(default_factory=dict)
    strategy_config: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.top_k, int) or isinstance(self.top_k, bool) or self.top_k < 1:
            raise ValueError("top_k must be a positive integer")
        if not all((self.challenge_id, self.challenge_version, self.strategy_id, self.strategy_version, self.dataset_hash)):
            raise ValueError("run identifiers, versions and dataset hash must not be empty")
        if self.seed is not None and (not isinstance(self.seed, int) or isinstance(self.seed, bool)):
            raise ValueError("seed must be an integer or null")


class Environment(Protocol):
    def reset(self, config: RunConfig) -> None: ...
    def step(self, action: Action) -> Observation: ...
    def close(self) -> None: ...


class Strategy(Protocol):
    id: str
    version: str
    config: dict[str, Any]
    capabilities: list[str]

    def retrieve(self, query: str, top_k: int) -> list[Retrieval]: ...


class Evaluator(Protocol):
    id: str
    version: str

    def evaluate(self, outputs: dict[str, list[str]], labels: dict[str, list[str]], top_k: int) -> dict[str, Any]: ...


@dataclass
class RunResult:
    schema_version: str
    run_id: str
    challenge: dict[str, str]
    environment: dict[str, str]
    dataset_hash: str
    strategy: dict[str, Any]
    config: dict[str, Any]
    status: str
    retrieved: dict[str, list[dict[str, Any]]]
    metrics: dict[str, Any]
    trace: list[dict[str, Any]]
    diagnostics: dict[str, Any]
    timing_ms: float
    resources: dict[str, float | int | None]
    errors: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class LearningProgress:
    schema_version: str = PROGRESS_SCHEMA_VERSION
    module: str = ""
    stage: str = "learn"
    learner_profile: str | None = None
    language: str | None = None
    assistance_status: str = "independent"
    demonstrated_knowledge: list[str] = field(default_factory=list)
    hypotheses: list[str] = field(default_factory=list)
    exercises: list[str] = field(default_factory=list)
    attempts: list[str] = field(default_factory=list)
    run_refs: list[str] = field(default_factory=list)
    results: list[str] = field(default_factory=list)
    reflections: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)
    next_step: str | None = None
    completion_status: str = "in_progress"
    learner_confirmed: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LearningProgress:
        if not isinstance(data, dict):
            raise ValueError("module progress must be a JSON object")
        unknown = set(data) - set(cls.__dataclass_fields__)
        if unknown:
            raise ValueError(f"unknown progress fields: {', '.join(sorted(unknown))}")
        progress = cls(**data)
        if progress.schema_version != PROGRESS_SCHEMA_VERSION:
            raise ValueError(f"unsupported progress schema: {progress.schema_version!r}")
        if not isinstance(progress.module, str) or not progress.module:
            raise ValueError("module progress requires a module ID")
        if progress.stage not in {"learn", "explore", "predict", "build", "evaluate", "reflect"}:
            raise ValueError(f"invalid learning stage: {progress.stage!r}")
        if progress.completion_status not in {"in_progress", "completed"}:
            raise ValueError(f"invalid completion status: {progress.completion_status!r}")
        if progress.assistance_status not in {"independent", "assisted", "mixed", "unknown"}:
            raise ValueError("assistance_status must be independent, assisted, mixed or unknown")
        for name in ("learner_profile", "language", "next_step"):
            value = getattr(progress, name)
            if value is not None and not isinstance(value, str):
                raise ValueError(f"{name} must be a string or null")
        fields = ("demonstrated_knowledge", "hypotheses", "exercises", "attempts", "run_refs", "results", "reflections", "open_questions")
        for name in fields:
            value = getattr(progress, name)
            if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                raise ValueError(f"{name} must be a list of strings")
            setattr(progress, name, list(dict.fromkeys(value)))
        if not isinstance(progress.learner_confirmed, bool):
            raise ValueError("learner_confirmed must be boolean")
        if progress.completion_status == "completed":
            if not all((progress.demonstrated_knowledge, progress.hypotheses,
                        progress.run_refs or progress.results, progress.reflections)):
                raise ValueError("completion requires learner explanation, prediction, run or alternative evidence, and reflection")
            if not progress.learner_confirmed:
                raise ValueError("completion requires learner confirmation")
        return progress
