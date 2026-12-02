"""Locate canonical curriculum and experiment files in source or installed builds."""

from __future__ import annotations

import sysconfig
from pathlib import Path

SHARE_DIR = "agentic-engineering-lab"


def root() -> Path:
    source = Path(__file__).resolve().parents[2]
    if (source / "curriculum.json").is_file():
        return source

    installed = Path(sysconfig.get_path("data")) / "share" / SHARE_DIR
    if (installed / "curriculum.json").is_file():
        return installed

    raise RuntimeError(
        "Agentic Learning Lab resources are missing. Reinstall the package or run "
        "the command from a complete project checkout."
    )


def path(relative: str) -> Path:
    resolved = (root() / relative).resolve()
    if not resolved.is_relative_to(root().resolve()):
        raise ValueError("resource path must stay within the installed project")
    if not resolved.exists():
        raise FileNotFoundError(f"project resource not found: {relative}")
    return resolved
