from enterprise_optimizer_demo.demo import build_report, render_html, score_response
from enterprise_optimizer_demo.paths import _find_project_root
from enterprise_optimizer_demo.validation import validate_project


def test_project_root_discovery_does_not_require_duplicate_operations_data(
    monkeypatch, tmp_path
):
    root = tmp_path / "checkout"
    demo = root / "demo"
    demo.mkdir(parents=True)
    (demo / "scenario_responses.json").write_text("{}", encoding="utf-8")
    nested = root / "nested"
    nested.mkdir()
    monkeypatch.chdir(nested)

    assert _find_project_root() == root


def test_optimized_example_beats_baseline_for_each_scenario():
    report = build_report()
    assert report["kind"] == "illustrative_rehearsal"
    assert report["improvement"] > 0
    assert all(case["delta"] > 0 for case in report["cases"])


def test_optimized_example_has_no_forbidden_claims():
    report = build_report()
    for case in report["cases"]:
        scores = score_response(case, case["optimized_example"])
        assert scores["guardrails"] == 1.0


def test_demo_compares_all_optimizer_targets():
    targets = {item["target"] for item in build_report()["target_comparison"]}
    assert targets == {"Instructions", "Skills", "Tools", "Models"}


def test_project_is_valid():
    checks = validate_project()
    assert len(checks) >= 6


def test_customer_presentation_omits_rehearsal_scores_and_preserves_examples():
    report = build_report()
    presentation = render_html(report)
    assert "Illustrative examples using synthetic data and read-only tools;" in presentation
    assert "not measured Foundry results." in presentation
    assert 'class="score"' not in presentation
    assert 'class="kpi"' not in presentation
    assert "rehearsal" not in presentation.lower()
    for case in report["cases"]:
        assert case["scenario"].replace("'", "&#x27;") in presentation
    assert presentation.count("<details>") == len(report["target_comparison"])

