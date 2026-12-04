"""Built-in strategies and explicit, opt-in local strategy extensions."""

from __future__ import annotations

import importlib
import json
from typing import Any

from .core import Document, Strategy
from .retrieval import STRATEGY_FACTORIES


def build_strategy(
    strategy_id: str,
    documents: list[Document],
    extension: str | None = None,
    config: dict[str, Any] | None = None,
) -> Strategy:
    if extension is None:
        if strategy_id in {"semantic", "hybrid"}:
            from .semantic import HybridSearch, SemanticSearch

            return (SemanticSearch if strategy_id == "semantic" else HybridSearch)(documents, config or {})
        if config:
            raise ValueError("this built-in strategy does not accept configuration")
        try:
            return STRATEGY_FACTORIES[strategy_id](documents)
        except KeyError as exc:
            raise ValueError(f"unknown strategy {strategy_id!r}; available built-ins: {', '.join(STRATEGY_FACTORIES)}") from exc
    module_name, separator, factory_name = extension.partition(":")
    if not separator or not module_name or not factory_name:
        raise ValueError("extension must use module:factory syntax")
    try:
        factory = getattr(importlib.import_module(module_name), factory_name)
    except (ImportError, AttributeError) as exc:
        raise ValueError(f"cannot load explicit strategy extension {extension!r}: {exc}") from exc
    if not callable(factory):
        raise ValueError("strategy extension factory must be callable")
    strategy = factory(documents, config or {})
    for field in ("id", "version", "config", "capabilities", "retrieve"):
        if not hasattr(strategy, field):
            raise ValueError(f"strategy extension is missing required metadata or method: {field}")
    if strategy.id != strategy_id:
        raise ValueError(f"extension ID {strategy.id!r} does not match requested ID {strategy_id!r}")
    if not isinstance(strategy.id, str) or not strategy.id or not isinstance(strategy.version, str) or not strategy.version:
        raise ValueError("strategy id and version must be non-empty strings")
    if not isinstance(strategy.config, dict) or not isinstance(strategy.capabilities, (list, tuple)):
        raise ValueError("strategy config must be an object and capabilities a list")
    return strategy


def parse_config(value: str | None) -> dict[str, Any]:
    if not value:
        return {}
    try:
        config = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(f"strategy config must be JSON: {exc}") from exc
    if not isinstance(config, dict):
        raise ValueError("strategy config must be a JSON object")
    return config
