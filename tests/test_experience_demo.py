import importlib.util
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


def _preparer():
    spec = importlib.util.spec_from_file_location(
        "prepare_experience_demo", ROOT / "scripts" / "prepare_experience_demo.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_experience_request_targets_separate_agent_and_preserves_task_contract():
    yaml = pytest.importorskip("yaml")
    original = yaml.safe_load((ROOT / "eval.yaml").read_text(encoding="utf-8"))
    request = _preparer().build_request("7")
    assert request["target_configuration"] == {
        "type": "foundry_agent",
        "name": "enterprise-experience-lab",
        "version": "7",
    }
    configuration = request["optimization_configuration"]
    original_configuration = original["optimization_configuration"]
    assert configuration["evaluation_configuration"] == original_configuration["evaluation_configuration"]
    assert configuration["baseline_agent_configuration"]["tools"] == original_configuration["baseline_agent_configuration"]["tools"]
    assert configuration["baseline_agent_configuration"]["system_prompt"] != original_configuration["baseline_agent_configuration"]["system_prompt"]
    assert configuration["agent_optimization_space"] == {"target_attributes": ["instructions"]}


def test_experience_request_requires_deployed_version():
    pytest.importorskip("yaml")
    with pytest.raises(ValueError, match="deployed version"):
        _preparer().build_request(" ")


def test_all_target_request_expands_search_without_changing_baseline_or_evaluation():
    pytest.importorskip("yaml")
    preparer = _preparer()
    instruction_only = preparer.build_request("1")
    all_targets = preparer.build_request(
        "1",
        all_targets=True,
        model_search_space=["gpt-5.4-mini", "gpt-5.1", "gpt-5.2"],
    )
    before = instruction_only["optimization_configuration"]
    after = all_targets["optimization_configuration"]
    assert all_targets["target_configuration"] == instruction_only["target_configuration"]
    assert after["baseline_agent_configuration"] == before["baseline_agent_configuration"]
    assert after["evaluation_configuration"] == before["evaluation_configuration"]
    assert after["candidate_search_configuration"] == before["candidate_search_configuration"]
    assert after["agent_optimization_space"] == {
        "target_attributes": ["instructions", "skills", "tools", "model"],
        "model_search_space": ["gpt-5.4-mini", "gpt-5.1", "gpt-5.2"],
    }


@pytest.mark.parametrize(
    "options",
    [
        {"all_targets": True},
        {"all_targets": True, "model_search_space": []},
        {"all_targets": True, "model_search_space": [" "]},
        {"model_search_space": ["gpt-5.2"]},
    ],
)
def test_model_search_rejects_incomplete_or_conflicting_options(options):
    pytest.importorskip("yaml")
    with pytest.raises(ValueError):
        _preparer().build_request("1", **options)


def test_recovery_request_uses_deployed_reference_instead_of_legacy_baseline():
    pytest.importorskip("yaml")
    optimization = pytest.importorskip("azure.ai.agentserver.optimization")
    preparer = _preparer()
    request = preparer.build_request(
        "2",
        baseline_config="recovery-reference",
        all_targets=True,
        model_search_space=["gpt-5.4-mini", "gpt-5.1", "gpt-5.2"],
    )
    baseline = request["optimization_configuration"]["baseline_agent_configuration"]
    reference_root = ROOT / ".agent_configs" / "experience" / "recovery-reference"
    assert baseline["current_model"] == "gpt-5.2"
    assert baseline["system_prompt"] == (
        ROOT / "demo" / "optimized-config" / "instructions.md"
    ).read_text(encoding="utf-8")
    assert baseline["tools"] == json.loads(
        (ROOT / "demo" / "optimized-config" / "tools.json").read_text(encoding="utf-8")
    )
    assert baseline["skills"] == [
        {"name": skill.name, "description": skill.description, "body": skill.body}
        for skill in optimization.load_skills_from_dir(reference_root / "skills")
    ]
    assert request["target_configuration"]["version"] == "2"
    assert baseline != preparer.build_request("1")["optimization_configuration"]["baseline_agent_configuration"]


@pytest.mark.parametrize(
    ("candidate", "model"),
    [
        ("baseline", "gpt-5.4-mini"),
        ("reference", "gpt-5.4-mini"),
        ("recovery-reference", "gpt-5.2"),
    ],
)
def test_experience_config_loads_shared_read_only_tools(monkeypatch, candidate, model):
    optimization = pytest.importorskip("azure.ai.agentserver.optimization")
    from enterprise_optimizer_demo.tools import TOOL_HANDLERS

    for key in ["OPTIMIZATION_CONFIG", "OPTIMIZATION_RESOLVE_ENDPOINT"]:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("OPTIMIZATION_CANDIDATE_ID", candidate)
    config = optimization.load_config(
        config_dir=ROOT / ".agent_configs" / "experience"
    )
    assert config is not None
    assert config.instructions
    assert config.model == model
    assert {tool["function"]["name"] for tool in config.tool_definitions} == set(TOOL_HANDLERS)
