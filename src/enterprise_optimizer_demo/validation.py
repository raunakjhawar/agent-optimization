import json

from .demo import build_report
from .paths import PROJECT_ROOT
from .tools import TOOL_HANDLERS, load_operations_data, load_tool_definitions


def validate_project() -> list[str]:
    checks: list[str] = []
    required = [
        PROJECT_ROOT / ".agent_configs" / "baseline" / "instructions.md",
        PROJECT_ROOT / ".agent_configs" / "baseline" / "metadata.yaml",
        PROJECT_ROOT / ".agent_configs" / "baseline" / "tools.json",
        PROJECT_ROOT
        / ".agent_configs"
        / "baseline"
        / "skills"
        / "disruption-triage"
        / "SKILL.md",
        PROJECT_ROOT / "evals" / "enterprise-golden.jsonl",
        PROJECT_ROOT / "evals" / "enterprise-heldout.jsonl",
    ]
    missing = [str(path.relative_to(PROJECT_ROOT)) for path in required if not path.exists()]
    if missing:
        raise ValueError(f"Missing required project files: {', '.join(missing)}")
    checks.append("Required optimizer configuration and evaluation files exist.")

    tool_definitions = load_tool_definitions(
        PROJECT_ROOT / ".agent_configs" / "baseline" / "tools.json"
    )
    names = [tool["function"]["name"] for tool in tool_definitions]
    if len(names) != len(set(names)):
        raise ValueError("tools.json contains duplicate function names")
    unimplemented = set(names) - set(TOOL_HANDLERS)
    if unimplemented:
        raise ValueError(f"Unimplemented tool functions: {sorted(unimplemented)}")
    checks.append(f"All {len(names)} configured tools have read-only implementations.")

    for name in ["enterprise-golden.jsonl", "enterprise-heldout.jsonl"]:
        path = PROJECT_ROOT / "evals" / name
        identifiers: set[str] = set()
        count = 0
        with path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                if not line.strip():
                    continue
                row = json.loads(line)
                if not row.get("name") or not row.get("query"):
                    raise ValueError(f"{name}:{line_number} requires name and query")
                if row["name"] in identifiers:
                    raise ValueError(f"{name}:{line_number} duplicates task name")
                identifiers.add(row["name"])
                count += 1
        checks.append(f"{name} contains {count} valid, uniquely named tasks.")

    report = build_report()
    if report["optimized_average"] <= report["baseline_average"]:
        raise ValueError("Illustrative before/after report does not show improvement")
    if len(report["target_comparison"]) != 4:
        raise ValueError("The demo must compare all four optimizer targets")
    checks.append(
        "Illustrative before/after report improves the same scenarios across all four targets."
    )

    load_operations_data()
    checks.append("Synthetic operations data is valid JSON.")
    return checks
