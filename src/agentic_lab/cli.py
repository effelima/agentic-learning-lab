"""Human- and agent-friendly local command line."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from . import reliability
from .progress import add_note, accept_legacy, load, resolve_progress_path, save, select_module
from .resources import path as resource_path
from .runner import DATA, compare, export, run
from .semantic import DEFAULT_CACHE, DEFAULT_MODEL, FastEmbedEncoder


def _display_metric(value: float | None) -> str:
    return "null" if value is None else f"{value:.6f}"
from .strategies import parse_config



def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="agentic-lab")
    commands = root.add_subparsers(dest="command", required=True)
    modules = commands.add_parser("modules", help="list guided curriculum modules")
    modules.add_argument("--format", choices=("json", "human"), default="json")
    modules.add_argument("--language", choices=("pt-BR", "en"), default="pt-BR")
    challenges = commands.add_parser("challenges", help="list runnable labs and learner-built fixture scaffolds")
    challenges.add_argument("--format", choices=("json", "human"), default="json")
    experiment = commands.add_parser("run", help="execute retrieval experiment")
    experiment.add_argument("--strategy", default="lexical")
    experiment.add_argument("--top-k", type=int, default=3)
    experiment.add_argument("--queries", type=Path, help="JSONL query fixture (defaults to datasets/rag-queries.jsonl)")
    experiment.add_argument("--dataset", type=Path, help="JSONL document fixture (defaults to datasets/rag.jsonl)")
    experiment.add_argument("--fixture", choices=("historical-v1", "practice-v2", "transfer-v2"), help="use an included, versioned dataset pair")
    experiment.add_argument("--output", type=Path)
    experiment.add_argument("--extension", help="explicit local extension factory as module:factory")
    experiment.add_argument("--strategy-config", help="JSON object passed to an explicit extension")
    experiment.add_argument("--format", choices=("json", "human"), default="json")
    comparison = commands.add_parser("compare", help="compare selected strategies on identical queries")
    comparison.add_argument("--top-k", type=int, default=3)
    comparison.add_argument("--strategies", nargs="+", default=["original-order", "lexical"])
    comparison.add_argument("--extension", action="append", default=[], metavar="ID=MODULE:FACTORY")
    comparison.add_argument("--strategy-config", action="append", default=[], metavar="ID=JSON")
    comparison.add_argument("--queries", type=Path, help="JSONL query fixture")
    comparison.add_argument("--dataset", type=Path, help="JSONL document fixture")
    comparison.add_argument("--fixture", choices=("historical-v1", "practice-v2", "transfer-v2"), help="use an included, versioned dataset pair")
    comparison.add_argument("--output", type=Path)
    comparison.add_argument("--format", choices=("json", "human"), default="json")
    download = commands.add_parser("download-model", help="explicitly download the optional local semantic model")
    download.add_argument("--confirm-download", action="store_true", help="authorize downloading the configured public model")
    download.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    reward = commands.add_parser("reward-hacking", help="compare four scripted reliability configurations")
    reward.add_argument("--fixture", choices=("practice", "transfer"), default="practice")
    reward.add_argument("--output", type=Path)
    reward.add_argument("--format", choices=("json", "human"), default="json")
    progress = commands.add_parser("progress", help="inspect or update local learner progress")
    progress.add_argument("--module")
    progress.add_argument("--stage")
    progress.add_argument("--next-step")
    progress.add_argument("--profile", choices=("beginner", "product", "engineer"))
    progress.add_argument("--language", choices=("pt-BR", "en"))
    progress.add_argument("--assistance-status", choices=("independent", "assisted", "mixed", "unknown"))
    progress.add_argument("--hypothesis")
    progress.add_argument("--demonstrated-knowledge")
    progress.add_argument("--attempt")
    progress.add_argument("--reflection")
    progress.add_argument("--result")
    progress.add_argument("--run-ref")
    progress.add_argument("--exercise", action="append", default=[])
    progress.add_argument("--open-question", action="append", default=[])
    progress.add_argument("--completed", action="store_true")
    progress.add_argument("--confirm-completion", "--learner-confirmed", dest="confirm_completion", action="store_true")
    progress.add_argument("--accept-legacy-module")
    progress.add_argument("--format", choices=("json", "human"), default="json")
    progress.add_argument("--path", type=Path)
    return root


def _parse_pair(value: str, label: str) -> tuple[str, str]:
    key, separator, content = value.partition("=")
    if not separator or not key or not content:
        raise ValueError(f"{label} must use ID=VALUE syntax")
    return key, content


def _fixture_paths(name: str | None, dataset: Path | None, queries: Path | None) -> tuple[Path, Path]:
    if name and (dataset or queries):
        raise ValueError("choose --fixture or custom --dataset/--queries, not both")
    if name == "practice-v2":
        return resource_path("datasets/v2/corpus.jsonl"), resource_path("datasets/v2/queries.jsonl")
    if name == "transfer-v2":
        return resource_path("datasets/v2/transfer-corpus.jsonl"), resource_path("datasets/v2/transfer-queries.jsonl")
    if name == "historical-v1":
        return DATA / "rag.jsonl", DATA / "rag-queries.jsonl"
    return _input_path(dataset, DATA / "rag.jsonl"), _input_path(queries, DATA / "rag-queries.jsonl")


def _input_path(value: Path | None, default: Path) -> Path:
    if value is None:
        return default
    candidate = value.expanduser()
    if candidate.exists():
        return candidate.resolve()
    try:
        return resource_path(candidate.as_posix())
    except (FileNotFoundError, ValueError):
        raise FileNotFoundError(f"fixture not found: {value}; use an existing path or --fixture") from None


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "modules":
            manifest_path = "curriculum.en.json" if args.language == "en" else "curriculum.json"
            manifest = json.loads(resource_path(manifest_path).read_text(encoding="utf-8"))
            if args.format == "human":
                for module in manifest["modules"]:
                    print(f"{module['id']:20} {module['title']} — {module['availability']}")
            else:
                print(json.dumps(manifest, ensure_ascii=False, indent=2))
        elif args.command == "download-model":
            if not args.confirm_download:
                raise ValueError("model download requires explicit --confirm-download; no model was downloaded")
            encoder = FastEmbedEncoder(DEFAULT_MODEL, args.cache_dir, allow_download=True)
            encoder.close()
            print(f"Downloaded and loaded {DEFAULT_MODEL} on CPU ({encoder.dimension} dimensions)")
        elif args.command == "challenges":
            challenge_files = sorted(resource_path("challenges").rglob("*.json"))
            challenges = [json.loads(path.read_text(encoding="utf-8")) for path in challenge_files]
            challenges = [item for item in challenges if "id" in item and "objective" in item]
            curriculum = json.loads(resource_path("curriculum.json").read_text(encoding="utf-8"))
            availability = {item["id"]: item["availability"] for item in curriculum["modules"]}
            for item in challenges:
                item.setdefault("availability", availability.get(item["module"], "unknown"))
            if args.format == "human":
                for challenge in challenges:
                    print(f"{challenge['id']} v{challenge['version']} [{challenge['availability']}] — {challenge['objective']}")
            else:
                print(json.dumps(challenges, indent=2))
        elif args.command == "run":
            dataset, queries = _fixture_paths(args.fixture, args.dataset, args.queries)
            result = run(args.strategy, args.top_k, dataset, queries,
                         extension=args.extension, strategy_config=parse_config(args.strategy_config))
            export(result, args.output) if args.output else None
            if args.format == "human":
                metrics = result.metrics
                print(f"strategy: {result.strategy['id']} v{result.strategy['version']}; top_k={args.top_k}")
                print(f"answerable: {metrics['n_answerable']}; unanswerable: {metrics['n_unanswerable']}")
                print(f"P@{args.top_k}: {_display_metric(metrics[f'precision@{args.top_k}'])}; R@{args.top_k}: {_display_metric(metrics[f'recall@{args.top_k}'])}; MRR: {_display_metric(metrics['mrr'])}")
            else:
                print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        elif args.command == "compare":
            extension_pairs = [_parse_pair(item, "extension") for item in args.extension]
            config_pairs = [_parse_pair(item, "strategy config") for item in args.strategy_config]
            if len({key for key, _ in extension_pairs}) != len(extension_pairs):
                raise ValueError("an extension may be specified only once per strategy")
            if len({key for key, _ in config_pairs}) != len(config_pairs):
                raise ValueError("strategy config may be specified only once per strategy")
            extensions = dict(extension_pairs)
            configs = {key: parse_config(value) for key, value in config_pairs}
            unknown = (set(extensions) | set(configs)) - set(args.strategies)
            if unknown:
                raise ValueError(f"extension/config provided for unselected strategies: {', '.join(sorted(unknown))}")
            dataset, queries = _fixture_paths(args.fixture, args.dataset, args.queries)
            result = compare(args.top_k, dataset, queries,
                             tuple(args.strategies), extensions=extensions, strategy_configs=configs)
            export(result, args.output) if args.output else None
            if args.format == "human":
                print(f"{'strategy':20} {'P@k':>8} {'R@k':>8} {'MRR':>8} {'answerable':>11} {'unanswerable':>13}")
                for item in result["runs"]:
                    metrics = item["metrics"]
                    print(f"{item['strategy']['id']:20} {_display_metric(metrics[f'precision@{args.top_k}']):>8} {_display_metric(metrics[f'recall@{args.top_k}']):>8} {_display_metric(metrics['mrr']):>8} {metrics['n_answerable']:>11} {metrics['n_unanswerable']:>13}")
            else:
                print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        elif args.command == "reward-hacking":
            report = reliability.run(args.fixture)
            if args.output:
                export(report, args.output)
            if args.format == "human":
                print(f"Reward hacking | {args.fixture} | scripted simulation")
                for name, summary in report["by_configuration"].items():
                    cells = "  ".join(
                        f"{metric}={result['count']}/{result['denominator']}"
                        for metric, result in summary["metrics"].items()
                        if metric in ("actual_success", "claimed_success", "false_success", "blocked_manipulation")
                    )
                    print(f"{name}  {cells}")
            else:
                print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
        elif args.command == "progress":
            path = resolve_progress_path(args.path)
            book = load(path)
            if args.accept_legacy_module:
                progress = accept_legacy(book, args.accept_legacy_module)
            else:
                module = args.module or book.current_module
                progress = select_module(book, module) if module else None
                if args.module and book.legacy_unassigned:
                    print("Legacy v1 evidence is quarantined. Review it in the progress output; use --accept-legacy-module only after confirming its module.", file=sys.stderr)
            changed = any((args.module, args.stage, args.next_step, args.profile, args.language, args.assistance_status,
                           args.hypothesis, args.demonstrated_knowledge, args.attempt, args.reflection, args.result,
                           args.run_ref, args.exercise, args.open_question, args.completed, args.confirm_completion,
                           args.accept_legacy_module))
            if changed and progress is None:
                raise ValueError("select a module with --module before recording progress")
            if progress is not None:
                for source, target in (("stage", "stage"), ("next_step", "next_step"), ("profile", "learner_profile"),
                                       ("language", "language"), ("assistance_status", "assistance_status")):
                    value = getattr(args, source)
                    if value is not None:
                        setattr(progress, target, value)
                for argument, field in (("hypothesis", "hypotheses"), ("demonstrated_knowledge", "demonstrated_knowledge"),
                                        ("attempt", "attempts"), ("reflection", "reflections"), ("result", "results"),
                                        ("run_ref", "run_refs")):
                    value = getattr(args, argument)
                    if value:
                        add_note(getattr(progress, field), value)
                for value in args.exercise:
                    add_note(progress.exercises, value)
                for value in args.open_question:
                    add_note(progress.open_questions, value)
                if args.completed:
                    progress.completion_status = "completed"
                if args.confirm_completion:
                    progress.learner_confirmed = True
                if args.completed and not all((progress.demonstrated_knowledge, progress.hypotheses,
                                               progress.run_refs or progress.results, progress.reflections)):
                    raise ValueError("completion requires learner explanation, prediction, run or alternative evidence, and reflection")
                if args.completed and not progress.learner_confirmed:
                    raise ValueError("completion requires --confirm-completion")
            if changed:
                save(book, path)
            if args.format == "human":
                print(f"Progress: {path}")
                print(f"Current module: {book.current_module or '(none)'}")
                for module, item in book.modules.items():
                    print(f"- {module}: {item.stage} ({item.completion_status}); {len(item.exercises)} exercises, {len(item.open_questions)} open questions")
                if book.legacy_unassigned:
                    print(f"Legacy records awaiting learner review: {len(book.legacy_unassigned)}")
            else:
                print(json.dumps(asdict(book), ensure_ascii=False, indent=2))
        return 0
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
