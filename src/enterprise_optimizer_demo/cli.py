import argparse
import json
from pathlib import Path

from .demo import build_report, render_console, write_html
from .paths import PROJECT_ROOT
from .validation import validate_project


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="enterprise-optimizer-demo",
        description="Enterprise Agent Optimizer rehearsal for Microsoft Foundry.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    demo = subparsers.add_parser(
        "demo", help="Run the offline before/after presentation."
    )
    demo.add_argument(
        "--html",
        default=str(PROJECT_ROOT / "artifacts" / "enterprise-optimizer-demo.html"),
        help="Path for the generated presentation HTML.",
    )
    demo.add_argument(
        "--json",
        default=str(PROJECT_ROOT / "artifacts" / "enterprise-optimizer-report.json"),
        help="Path for the generated report JSON.",
    )
    subparsers.add_parser("validate", help="Validate configs, tools, and datasets.")
    return parser


def main() -> None:
    args = _parser().parse_args()
    if args.command == "validate":
        checks = validate_project()
        for check in checks:
            print(f"PASS: {check}")
        return

    report = build_report()
    html_path = Path(args.html).resolve()
    json_path = Path(args.json).resolve()
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_html(html_path, report)
    print(render_console(report))
    print()
    print(f"HTML presentation: {html_path}")
    print(f"JSON report: {json_path}")


if __name__ == "__main__":
    main()
