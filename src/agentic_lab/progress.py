"""Versioned, module-specific progress stored privately on the learner's device."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from .core import LearningProgress, PROGRESS_SCHEMA_VERSION
from .resources import path as resource_path

V1_SCHEMA = "1.0"


@dataclass
class ProgressBook:
    schema_version: str = PROGRESS_SCHEMA_VERSION
    current_module: str | None = None
    modules: dict[str, LearningProgress] = field(default_factory=dict)
    legacy_unassigned: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ProgressBook:
        if not isinstance(data, dict) or data.get("schema_version") != PROGRESS_SCHEMA_VERSION:
            raise ValueError("unsupported progress book schema")
        unknown = set(data) - set(cls.__dataclass_fields__)
        if unknown:
            raise ValueError(f"unknown progress fields: {', '.join(sorted(unknown))}")
        raw_modules = data.get("modules")
        legacy = data.get("legacy_unassigned")
        if not isinstance(raw_modules, dict) or not isinstance(legacy, list):
            raise ValueError("modules must be an object and legacy_unassigned must be a list")
        modules: dict[str, LearningProgress] = {}
        for module_id, raw in raw_modules.items():
            if not isinstance(module_id, str) or module_id not in module_ids():
                raise ValueError(f"unknown module in progress file: {module_id!r}")
            progress = LearningProgress.from_dict(raw)
            if progress.module != module_id:
                raise ValueError(f"progress module key does not match record: {module_id}")
            modules[module_id] = progress
        current = data.get("current_module")
        if current is not None and (not isinstance(current, str) or current not in modules):
            raise ValueError("current_module must refer to a saved module record")
        if any(not isinstance(item, dict) or item.get("status") != "needs_review"
               or not isinstance(item.get("record"), dict) for item in legacy):
            raise ValueError("legacy_unassigned entries must contain a needs_review status and record object")
        return cls(PROGRESS_SCHEMA_VERSION, current, modules, legacy)


def module_ids() -> set[str]:
    manifest = json.loads(resource_path("curriculum.json").read_text(encoding="utf-8"))
    return {item["id"] for item in manifest["modules"]}


def resolve_progress_path(explicit: Path | None = None, cwd: Path | None = None) -> Path:
    if explicit is not None:
        return explicit.expanduser().resolve()
    current = (cwd or Path.cwd()).resolve()
    for directory in (current, *current.parents):
        if (directory / "curriculum.json").is_file() and (directory / "src/agentic_lab").is_dir():
            return directory / ".lab/progress.json"
        if (directory / ".git").exists() and (directory / "curriculum.json").is_file():
            return directory / ".lab/progress.json"
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    return base / "agentic-engineering-lab/progress.json"


def load(path: Path) -> ProgressBook:
    if not path.exists():
        return ProgressBook()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot safely read progress file {path}; original file was preserved: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"progress file {path} is not a JSON object; original file was preserved")
    if data.get("schema_version") == V1_SCHEMA and "module" in data:
        # v1 did not record provenance per module; keep its evidence quarantined.
        return ProgressBook(legacy_unassigned=[{"status": "needs_review", "record": data}])
    try:
        return ProgressBook.from_dict(data)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid progress file {path}; original file was preserved: {exc}") from exc


def select_module(book: ProgressBook, module: str) -> LearningProgress:
    if module not in module_ids():
        raise ValueError(f"unknown module {module!r}; choose one of: {', '.join(sorted(module_ids()))}")
    if module not in book.modules:
        book.modules[module] = LearningProgress(module=module)
    book.current_module = module
    return book.modules[module]


def accept_legacy(book: ProgressBook, module: str, index: int = 0) -> LearningProgress:
    if not 0 <= index < len(book.legacy_unassigned):
        raise ValueError("there is no legacy record at that index")
    if module not in module_ids():
        raise ValueError(f"unknown module {module!r}; choose one of: {', '.join(sorted(module_ids()))}")
    if module in book.modules:
        raise ValueError(f"module {module!r} already has progress; refusing to overwrite it during legacy migration")
    legacy = book.legacy_unassigned[index]["record"]
    preserved = LearningProgress.from_dict({
        **{key: value for key, value in legacy.items() if key in LearningProgress.__dataclass_fields__},
        "schema_version": PROGRESS_SCHEMA_VERSION,
        "module": module,
        "completion_status": "in_progress",
        "learner_confirmed": False,
        "assistance_status": "unknown",
    })
    # Commit the migration only after the record has been fully validated.
    book.modules[module] = preserved
    book.legacy_unassigned.pop(index)
    book.current_module = module
    return preserved


def _write_atomic(path: Path, content: bytes, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if (path.parent.name == ".lab" or path.parent.name == "agentic-engineering-lab") and os.name != "nt":
        os.chmod(path.parent, 0o700)
    with NamedTemporaryFile("wb", dir=path.parent, delete=False) as temporary:
        temporary.write(content)
        temp_path = Path(temporary.name)
    if os.name != "nt":
        os.chmod(temp_path, mode)
    temp_path.replace(path)


def _backup_legacy(path: Path) -> None:
    backup = path.with_name(path.name + ".v1.bak")
    content = path.read_bytes()
    if backup.exists():
        if backup.read_bytes() != content:
            raise ValueError(f"legacy backup already exists with different contents: {backup}")
        return
    _write_atomic(backup, content, 0o600)


def save(book: ProgressBook, path: Path) -> None:
    book = ProgressBook.from_dict(asdict(book))
    if path.exists():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"refusing to replace unreadable progress file {path}: {exc}") from exc
        if not isinstance(existing, dict) or existing.get("schema_version") not in {V1_SCHEMA, PROGRESS_SCHEMA_VERSION}:
            raise ValueError(f"refusing to replace unsupported progress file {path}")
        if existing.get("schema_version") == V1_SCHEMA:
            _backup_legacy(path)
    content = (json.dumps(asdict(book), ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    _write_atomic(path, content, 0o600)


def add_note(values: list[str], value: str) -> None:
    if value not in values:
        values.append(value)
