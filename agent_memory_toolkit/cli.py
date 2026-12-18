"""Local JSONL scoring and paired analysis."""
import argparse
import json
from pathlib import Path

from .evaluation import compare, evaluate
from .records import read_cases


def main(argv=None):
    parser = argparse.ArgumentParser(prog="agent-memory", description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    score = subcommands.add_parser("score", help="score one run")
    score.add_argument("input", type=Path)
    paired = subcommands.add_parser("compare", help="compare matched runs")
    paired.add_argument("baseline", type=Path)
    paired.add_argument("candidate", type=Path)
    paired.add_argument("--resamples", type=int, default=2000)
    paired.add_argument("--seed", type=int, default=42)
    for command in (score, paired):
        command.add_argument("--output", type=Path)
        command.add_argument("--include-cases", action="store_true")
    args = parser.parse_args(argv)
    inputs = [args.input] if args.command == "score" else [args.baseline, args.candidate]
    try:
        if args.output is not None and any(args.output.resolve() == path.resolve() for path in inputs):
            raise ValueError("output must be separate from the input")
        if args.command == "score":
            result = evaluate(read_cases(args.input), include_cases=args.include_cases)
        else:
            result = compare(read_cases(args.baseline), read_cases(args.candidate),
                             resamples=args.resamples, seed=args.seed, include_cases=args.include_cases)
        payload = json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(payload + "\n", encoding="utf-8")
        else:
            print(payload)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"agent-memory: {exc}\n")
    return 0
