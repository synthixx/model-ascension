"""Command-line interface for Model Ascension's optional local toolkit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .capabilities import RuntimeCapabilities, inspect_capabilities
from .evaluate import compare, load_results, summarize
from .experiment import prepare_experiment, verify_experiment
from .memory import add_memory, search_memory
from .planner import build_plan, profile_task
from .prompt_quality import check_prompt
from .retrieval import rank_context


def _json(data) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(prog="ascension", description="Local-first tools for the Model Ascension agent skill.")
    sub = parser.add_subparsers(dest="command", required=True)

    plan = sub.add_parser("plan", help="Profile a task and print an adaptive plan.")
    plan.add_argument("task")

    prompt_check = sub.add_parser("prompt-check", help="Run a transparent heuristic readiness lint on a prompt.")
    prompt_check.add_argument("prompt")

    runtime = sub.add_parser("inspect-runtime", help="Validate and explain a provider-neutral runtime capability JSON file.")
    runtime.add_argument("manifest", type=Path)

    mem_add = sub.add_parser("memory-add", help="Append a project memory record.")
    mem_add.add_argument("text")
    mem_add.add_argument("--tag", action="append", default=[])
    mem_add.add_argument("--path", type=Path)

    mem_search = sub.add_parser("memory-search", help="Search project-local memory.")
    mem_search.add_argument("query")
    mem_search.add_argument("--limit", type=int, default=5)
    mem_search.add_argument("--path", type=Path)

    rank = sub.add_parser("rank-context", help="Rank a JSON array of {id,text} documents for a query.")
    rank.add_argument("query")
    rank.add_argument("documents", type=Path)
    rank.add_argument("--limit", type=int, default=5)

    experiment = sub.add_parser("prepare-experiment", help="Create paired baseline and Ascension task packs.")
    experiment.add_argument("--suite", type=Path, required=True)
    experiment.add_argument("--output", type=Path, required=True)
    experiment.add_argument("--trials", type=int, default=1)
    experiment.add_argument("--seed", type=int, default=2027)
    experiment.add_argument("--force", action="store_true")

    verify = sub.add_parser("verify-experiment", help="Verify paired task packs and manifest integrity.")
    verify.add_argument("directory", type=Path)

    evaluate = sub.add_parser("evaluate", help="Summarize benchmark outcomes from JSONL.")
    evaluate.add_argument("results", type=Path)

    compare_cmd = sub.add_parser("compare", help="Compare baseline and Ascension JSONL outcomes.")
    compare_cmd.add_argument("baseline", type=Path)
    compare_cmd.add_argument("ascension", type=Path)

    args = parser.parse_args()
    if args.command == "prompt-check":
        _json(check_prompt(args.prompt).to_dict())
    elif args.command == "plan":
        _json(build_plan(profile_task(args.task)))
    elif args.command == "inspect-runtime":
        try:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
            _json(inspect_capabilities(RuntimeCapabilities.from_dict(manifest)))
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            parser.error(str(exc))
    elif args.command == "memory-add":
        _json(add_memory(args.text, args.path, args.tag))
    elif args.command == "memory-search":
        _json(search_memory(args.query, args.path, args.limit))
    elif args.command == "rank-context":
        docs = json.loads(args.documents.read_text(encoding="utf-8"))
        if not isinstance(docs, list):
            parser.error("documents file must contain a JSON array")
        _json(rank_context(args.query, docs, args.limit))
    elif args.command == "prepare-experiment":
        try:
            _json(prepare_experiment(args.suite, args.output, trials=args.trials, seed=args.seed, force=args.force))
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
    elif args.command == "verify-experiment":
        try:
            _json(verify_experiment(args.directory))
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
    elif args.command == "evaluate":
        _json(summarize(load_results(args.results)))
    elif args.command == "compare":
        _json(compare(load_results(args.baseline), load_results(args.ascension)))


if __name__ == "__main__":
    main()
