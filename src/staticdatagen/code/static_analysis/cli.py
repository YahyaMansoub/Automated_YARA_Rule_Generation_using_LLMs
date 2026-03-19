import argparse
import json
import sys
from pathlib import Path

from .analyzer import analyze_sample


def main() -> int:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Analyze a malware sample with static analysis."
    )
    parser.add_argument("sample", help="Path to the sample file.")
    parser.add_argument(
        "--out-dir",
        default="outputs/static_analysis",
        help="Output directory for results (default: outputs/static_analysis).",
    )
    parser.add_argument(
        "--no-malwarebazaar",
        action="store_true",
        help="Skip MalwareBazaar lookup.",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output.",
    )

    args = parser.parse_args()

    sample_path = Path(args.sample)
    if not sample_path.exists():
        print(f"Error: Sample file not found: {sample_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    malwarebazaar_first = not args.no_malwarebazaar

    result = analyze_sample(sample_path, malwarebazaar_first=malwarebazaar_first)

    if "error" in result:
        print(f"Error: {result['error']}", file=sys.stderr)
        return 1

    sha256 = result.get("sha256")
    if not sha256:
        print("Error: No SHA256 in result", file=sys.stderr)
        return 1

    output_file = out_dir / f"{sha256}.json"

    try:
        indent = 2 if args.pretty else None
        with open(output_file, "w") as f:
            json.dump(result, f, indent=indent)
    except Exception as e:
        print(f"Error: Failed to write output: {e}", file=sys.stderr)
        return 1

    print(f"Saved: {output_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
