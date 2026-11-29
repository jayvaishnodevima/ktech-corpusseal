import argparse
import json
import sys
from .core import read_jsonl, scan


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit text leakage across train and test JSONL splits")
    parser.add_argument("--train", required=True)
    parser.add_argument("--test", required=True)
    parser.add_argument("--threshold", type=float, default=0.75)
    parser.add_argument("--report", help="write JSON report to file")
    args = parser.parse_args(argv)
    try:
        report = scan(read_jsonl(args.train), read_jsonl(args.test), args.threshold)
        output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.report:
            from pathlib import Path
            Path(args.report).write_text(output, encoding="utf-8")
        print(output, end="")
        return 1 if report["leak_pairs"] else 0
    except (ValueError, OSError) as exc:
        print(f"CorpusSeal error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
