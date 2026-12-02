"""Private, validated learner progress stored under .lab/."""

from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .core import LearningProgress


def load(path: Path) -> LearningProgress:
    if not path.exists():
        return LearningProgress()
    try:
        return LearningProgress.from_dict(json.loads(path.read_text(encoding="utf-8")))
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(f"invalid progress file {path}: {exc}") from exc


def save(progress: LearningProgress, path: Path) -> None:
    progress = LearningProgress.from_dict(progress.__dict__)
    if progress.completion_status == "completed":
        evidence = (progress.demonstrated_knowledge, progress.hypotheses, progress.run_refs, progress.results, progress.reflections)
        if not all(evidence):
            raise ValueError("module completion requires learner explanation, prediction, run evidence and reflection")
        if not progress.learner_confirmed:
            raise ValueError("module completion requires learner confirmation")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.parent.name == ".lab":
        os.chmod(path.parent, 0o700)
    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as temporary:
        temporary.write(json.dumps(progress.__dict__, ensure_ascii=False, indent=2) + "\n")
        temp_path = Path(temporary.name)
    os.chmod(temp_path, 0o600)
    temp_path.replace(path)
