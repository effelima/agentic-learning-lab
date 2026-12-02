"""Human- and agent-friendly local command line."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .progress import load, save
from .retrieval import STRATEGY_FACTORIES
from .runner import DATA, compare, export, run

PROGRESS = Path(".lab/progress.json")


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="agentic-lab")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("modules", help="list guided curriculum modules")
    commands.add_parser("challenges", help="list runnable challenges")
    experiment = commands.add_parser("run", help="execute retrieval experiment")
    experiment.add_argument("--strategy", choices=tuple(STRATEGY_FACTORIES), default="lexical")
    experiment.add_argument("--top-k", type=int, default=3)
    experiment.add_argument("--queries", type=Path, help="JSONL query fixture (defaults to datasets/rag-queries.jsonl)")
    experiment.add_argument("--dataset", type=Path, help="JSONL document fixture (defaults to datasets/rag.jsonl)")
    experiment.add_argument("--output", type=Path)
    comparison = commands.add_parser("compare", help="compare both strategies on identical queries")
    comparison.add_argument("--top-k", type=int, default=3)
    comparison.add_argument("--strategies", nargs="+", choices=tuple(STRATEGY_FACTORIES), default=["original-order", "lexical"])
    comparison.add_argument("--queries", type=Path, help="JSONL query fixture")
    comparison.add_argument("--dataset", type=Path, help="JSONL document fixture")
    comparison.add_argument("--output", type=Path)
    progress = commands.add_parser("progress", help="inspect or update local learner progress")
    progress.add_argument("--module")
    progress.add_argument("--stage")
    progress.add_argument("--next-step")
    progress.add_argument("--hypothesis")
    progress.add_argument("--demonstrated-knowledge")
    progress.add_argument("--attempt")
    progress.add_argument("--reflection")
    progress.add_argument("--result")
    progress.add_argument("--run-ref")
    progress.add_argument("--completed", action="store_true")
    progress.add_argument("--confirm-completion", action="store_true")
    progress.add_argument("--path", type=Path, default=PROGRESS)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "modules":
            print(json.dumps(json.loads((DATA.parent / "curriculum.json").read_text()), ensure_ascii=False, indent=2))
        elif args.command == "challenges":
            print(json.dumps([json.loads((DATA.parent / "challenges/retrieval-basics.json").read_text(encoding="utf-8"))], indent=2))
        elif args.command == "run":
            result = run(args.strategy, args.top_k, args.dataset or DATA / "rag.jsonl", args.queries or DATA / "rag-queries.jsonl")
            export(result, args.output) if args.output else None
            print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        elif args.command == "compare":
            result = compare(args.top_k, args.dataset or DATA / "rag.jsonl", args.queries or DATA / "rag-queries.jsonl", tuple(args.strategies))
            export(result, args.output) if args.output else None
            print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        elif args.command == "progress":
            progress = load(args.path)
            for name in ("module", "stage", "next_step"):
                value = getattr(args, name)
                if value is not None:
                    setattr(progress, name, value)
            for arg, field in (("hypothesis", "hypotheses"), ("demonstrated_knowledge", "demonstrated_knowledge"), ("attempt", "attempts"), ("reflection", "reflections"), ("result", "results"), ("run_ref", "run_refs")):
                value = getattr(args, arg)
                if value:
                    getattr(progress, field).append(value)
            if args.completed:
                progress.completion_status = "completed"
            if args.confirm_completion:
                progress.learner_confirmed = True
            if any((args.module, args.stage, args.next_step, args.hypothesis, args.demonstrated_knowledge, args.attempt, args.reflection, args.result, args.run_ref, args.completed, args.confirm_completion)):
                save(progress, args.path)
            print(json.dumps(asdict(progress), ensure_ascii=False, indent=2))
        return 0
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
