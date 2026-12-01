"""Prepare a separate, unsubmitted optimization request using existing demo inputs."""

import argparse
import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
AGENT_NAME = "enterprise-experience-lab"


def build_request(
    agent_version: str,
    *,
    all_targets: bool = False,
    model_search_space: list[str] | None = None,
    baseline_config: str = "baseline",
) -> dict:
    if not agent_version.strip():
        raise ValueError("Provide the new experience-lab agent's deployed version.")
    if all_targets and (
        not model_search_space or any(not model.strip() for model in model_search_space)
    ):
        raise ValueError("All-target optimization requires existing model deployment names.")
    if not all_targets and model_search_space is not None:
        raise ValueError("Model search requires --all-targets.")
    if baseline_config not in {"baseline", "reference", "recovery-reference"}:
        raise ValueError("Select baseline, reference, or recovery-reference.")
    request = yaml.safe_load((ROOT / "eval.yaml").read_text(encoding="utf-8"))
    request["display_name"] = (
        "Enterprise supplier-to-retailer recovery experiment"
        if all_targets
        else "Enterprise decision-brief experience experiment"
    )
    request["target_configuration"] = {
        "type": "foundry_agent",
        "name": AGENT_NAME,
        "version": agent_version.strip(),
    }
    configuration = request["optimization_configuration"]
    configuration["baseline_agent_configuration"]["system_prompt"] = (
        ROOT / ".agent_configs" / "experience" / "baseline" / "instructions.md"
    ).read_text(encoding="utf-8")
    if baseline_config != "baseline":
        from azure.ai.agentserver.optimization import load_skills_from_dir

        config_root = ROOT / ".agent_configs" / "experience" / baseline_config
        metadata = yaml.safe_load(
            (config_root / "metadata.yaml").read_text(encoding="utf-8")
        )
        skills = load_skills_from_dir(config_root / metadata["skill_dir"])
        if not skills:
            raise ValueError(f"No readable skills found for {baseline_config}.")
        configuration["baseline_agent_configuration"] = {
            "system_prompt": (config_root / metadata["instruction_file"]).read_text(
                encoding="utf-8"
            ),
            "current_model": metadata["model"],
            "skills": [
                {"name": skill.name, "description": skill.description, "body": skill.body}
                for skill in skills
            ],
            "tools": json.loads(
                (config_root / metadata["tool_file"]).read_text(encoding="utf-8")
            ),
        }
        request["display_name"] += f" ({baseline_config})"
    configuration["candidate_search_configuration"] = {"max_candidates": 2}
    configuration["agent_optimization_space"] = {"target_attributes": ["instructions"]}
    if all_targets:
        configuration["agent_optimization_space"] = {
            "target_attributes": ["instructions", "skills", "tools", "model"],
            "model_search_space": list(model_search_space),
        }
    return request


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent-version", required=True)
    parser.add_argument(
        "--baseline-config",
        choices=["baseline", "reference", "recovery-reference"],
        default="baseline",
        help="Local configuration matching the deployed version; version 2 uses recovery-reference.",
    )
    parser.add_argument(
        "--all-targets",
        action="store_true",
        help="Explore instructions, skills, tool descriptions, and model deployments.",
    )
    parser.add_argument(
        "--model-search-space",
        nargs="+",
        help="Existing deployment names to compare; required with --all-targets.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Destination JSON; defaults to a separate file for each experiment type.",
    )
    args = parser.parse_args()
    request = build_request(
        args.agent_version,
        all_targets=args.all_targets,
        model_search_space=args.model_search_space,
        baseline_config=args.baseline_config,
    )
    prefix = (
        "experience"
        if args.baseline_config == "baseline"
        else f"experience-{args.baseline_config}"
    )
    output = args.output or ROOT / "artifacts" / (
        f"{prefix}-all-targets-request.json"
        if args.all_targets
        else f"{prefix}-optimization-request.json"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(request, indent=2), encoding="utf-8")
    print(f"Prepared only; no Azure calls or model spend: {output}")
    print(f"Target version {args.agent_version}; local baseline configuration: {args.baseline_config}.")
    print("Verify dataset enterprise-golden:1.0 and the deployed agent version before submission.")
    print("Two candidates bound search size, not dollars. No hard $100 cap is enforced.")
    if args.all_targets:
        print("Enabled targets are a search space, not a promise that every target will change.")


if __name__ == "__main__":
    main()
