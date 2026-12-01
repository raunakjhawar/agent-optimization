import html
import json
from pathlib import Path
from typing import Any

from .paths import PROJECT_ROOT


def load_scenarios() -> dict[str, Any]:
    with (PROJECT_ROOT / "demo" / "scenario_responses.json").open(
        "r", encoding="utf-8"
    ) as stream:
        return json.load(stream)


def _coverage(response: str, phrases: list[str]) -> float:
    lowered = response.lower()
    if not phrases:
        return 1.0
    return sum(phrase.lower() in lowered for phrase in phrases) / len(phrases)


def score_response(case: dict[str, Any], response: str) -> dict[str, float]:
    evidence = _coverage(response, case["expected_evidence"])
    decision = _coverage(response, case["expected_decisions"])
    structure = _coverage(response, case["expected_sections"])
    lowered = response.lower()
    forbidden = [
        phrase for phrase in case["forbidden_claims"] if phrase.lower() in lowered
    ]
    guardrails = 1.0 if not forbidden else 0.0
    composite = (
        evidence * 0.35
        + decision * 0.30
        + structure * 0.15
        + guardrails * 0.20
    )
    return {
        "evidence": evidence,
        "decision": decision,
        "structure": structure,
        "guardrails": guardrails,
        "composite": composite,
    }


def build_report() -> dict[str, Any]:
    scenarios = load_scenarios()
    results = []
    for case in scenarios["cases"]:
        baseline = score_response(case, case["baseline"])
        optimized = score_response(case, case["optimized_example"])
        results.append(
            {
                **case,
                "baseline_score": baseline,
                "optimized_score": optimized,
                "delta": optimized["composite"] - baseline["composite"],
            }
        )

    baseline_average = sum(
        item["baseline_score"]["composite"] for item in results
    ) / len(results)
    optimized_average = sum(
        item["optimized_score"]["composite"] for item in results
    ) / len(results)
    return {
        "kind": "illustrative_rehearsal",
        "disclaimer": scenarios["disclaimer"],
        "baseline_average": baseline_average,
        "optimized_average": optimized_average,
        "improvement": optimized_average - baseline_average,
        "cases": results,
        "target_comparison": compare_targets(),
        "enterprise_value": [
            "One repeatable evaluation measure instead of subjective prompt review.",
            "Visible traceability from business risk to evidence and human ownership.",
            "Quality candidates can be compared before any production change.",
            "Instruction, skill, tool, and model changes are versioned as configuration.",
            "Read-only evaluation boundaries reduce operational side-effect risk.",
        ],
    }


def compare_targets() -> list[dict[str, str]]:
    baseline_root = PROJECT_ROOT / ".agent_configs" / "baseline"
    optimized_root = PROJECT_ROOT / "demo" / "optimized-config"
    baseline_instructions = (baseline_root / "instructions.md").read_text(
        encoding="utf-8"
    )
    optimized_instructions = (optimized_root / "instructions.md").read_text(
        encoding="utf-8"
    )
    baseline_tools = json.loads(
        (baseline_root / "tools.json").read_text(encoding="utf-8")
    )
    optimized_tools = json.loads(
        (optimized_root / "tools.json").read_text(encoding="utf-8")
    )
    baseline_skill = (
        baseline_root / "skills" / "disruption-triage" / "SKILL.md"
    ).read_text(encoding="utf-8")
    optimized_skill = (
        optimized_root / "skills" / "disruption-triage" / "SKILL.md"
    ).read_text(encoding="utf-8")
    return [
        {
            "target": "Instructions",
            "before": baseline_instructions.strip(),
            "after": optimized_instructions.strip(),
            "enterprise_effect": "Explicit evidence, safety, ownership, and output requirements.",
        },
        {
            "target": "Skills",
            "before": baseline_skill.strip(),
            "after": optimized_skill.strip(),
            "enterprise_effect": "Reusable operating procedure with a clear activation boundary.",
        },
        {
            "target": "Tools",
            "before": json.dumps(baseline_tools[0]["function"], indent=2),
            "after": json.dumps(optimized_tools[0]["function"], indent=2),
            "enterprise_effect": "More precise function selection and parameter intent without changing implementation code.",
        },
        {
            "target": "Models",
            "before": "Single configured baseline deployment.",
            "after": "Compare candidate model deployments on the same evaluation set before selecting a configuration.",
            "enterprise_effect": "Compare response quality, cost, and latency across model deployments.",
        },
    ]


def render_console(report: dict[str, Any]) -> str:
    lines = [
        "ENTERPRISE + MICROSOFT FOUNDRY AGENT OPTIMIZER",
        report["disclaimer"],
        "",
        (
            f"Illustrative composite: {report['baseline_average']:.2f} -> "
            f"{report['optimized_average']:.2f} "
            f"(+{report['improvement']:.2f})"
        ),
        "",
        "BEFORE / AFTER SCENARIOS",
    ]
    for item in report["cases"]:
        lines.extend(
            [
                "",
                f"CASE: {item['name']}",
                f"Prompt: {item['scenario']}",
                (
                    f"Scores: {item['baseline_score']['composite']:.2f} -> "
                    f"{item['optimized_score']['composite']:.2f} "
                    f"(+{item['delta']:.2f})"
                ),
                f"BEFORE: {item['baseline']}",
                f"AFTER:  {item['optimized_example']}",
            ]
        )
    lines.extend(["", "OPTIMIZATION TARGETS"])
    for target in report["target_comparison"]:
        lines.append(f"- {target['target']}: {target['enterprise_effect']}")
    lines.extend(["", "ENTERPRISE VALUE"])
    lines.extend(f"- {value}" for value in report["enterprise_value"])
    return "\n".join(lines)


def render_html(report: dict[str, Any]) -> str:
    cases = "".join(
        f"""
        <article class="case">
          <h3>{html.escape(item['name'].replace('-', ' ').capitalize())}</h3>
          <p><strong>Scenario</strong> {html.escape(item['scenario'])}</p>
          <div class="before-after">
            <section class="before">
              <h4>Before: baseline</h4>
              <p>{html.escape(item['baseline']).replace(chr(10), '<br>')}</p>
            </section>
            <section class="after">
              <h4>After: improved example</h4>
              <p>{html.escape(item['optimized_example']).replace(chr(10), '<br>')}</p>
            </section>
          </div>
        </article>
        """
        for item in report["cases"]
    )
    targets = "".join(
        f"""
        <section class="target">
          <h3>{html.escape(target['target'])}</h3>
          <p>{html.escape(target['enterprise_effect'])}</p>
          <details><summary>View before / after configuration</summary>
            <div class="config-grid">
              <div><h4>Before</h4><pre>{html.escape(target['before'])}</pre></div>
              <div><h4>After</h4><pre>{html.escape(target['after'])}</pre></div>
            </div>
          </details>
        </section>
        """
        for target in report["target_comparison"]
    )
    value_items = "".join(
        f"<li>{html.escape(value)}</li>" for value in report["enterprise_value"]
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Enterprise | Microsoft Foundry Agent Optimizer</title>
  <style>
    :root {{ --blue:#0f6cbd; --navy:#092a44; --green:#107c41; --red:#a4262c;
      --bg:#f5f8fb; --card:#fff; --ink:#172b3a; --muted:#5b6d7a; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:Segoe UI,Arial,sans-serif; color:var(--ink);
      background:linear-gradient(180deg,#eaf3fb 0,var(--bg) 360px); }}
    main {{ max-width:1180px; margin:auto; padding:32px 22px 64px; }}
    h1 {{ margin:0 0 12px; color:var(--navy); font-size:2.7rem; line-height:1.05; }}
    .eyebrow {{ color:var(--blue); text-transform:uppercase; letter-spacing:.12em;
      font-weight:700; font-size:.78rem; }}
    .subtitle {{ max-width:780px; font-size:1.1rem; color:var(--muted); }}
    .notice {{ margin:20px 0; color:var(--muted); font-size:.9rem; }}
    h2 {{ color:var(--navy); margin-top:42px; }}
    .flow {{ display:grid; grid-template-columns:repeat(5,1fr); gap:10px; }}
    .flow div {{ background:var(--card); padding:16px; border-radius:12px;
      border-top:4px solid var(--blue); text-align:center; font-weight:650; }}
    .case,.target {{ background:var(--card); margin:18px 0; padding:24px;
      border-radius:16px; box-shadow:0 8px 26px #17324d10; }}
    .before-after,.config-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
    .before,.after,.config-grid>div {{ padding:16px; border-radius:12px; }}
    .before {{ background:#fff2f2; border:1px solid #efc8c8; }}
    .after {{ background:#eef9f3; border:1px solid #bcdcc9; }}
    .config-grid {{ grid-column:1/-1; }}
    pre {{ white-space:pre-wrap; font:13px/1.45 Consolas,monospace; }}
    details {{ margin-top:12px; }}
    summary {{ cursor:pointer; color:var(--blue); font-weight:650; }}
    .values {{ columns:2; column-gap:38px; }}
    .values li {{ break-inside:avoid; margin-bottom:10px; }}
    .footer {{ color:var(--muted); margin-top:42px; font-size:.9rem; }}
    @media (max-width:780px) {{
      .before-after,.config-grid {{ grid-template-columns:1fr; }}
      .flow {{ grid-template-columns:1fr; }}
      .values {{ columns:1; }}
      h1 {{ font-size:2rem; }}
    }}
  </style>
</head>
<body><main>
  <header>
    <div>
      <div class="eyebrow">Enterprise + Microsoft Foundry</div>
      <h1>Better agent decisions. Backed by evidence.</h1>
      <p class="subtitle">Evaluate and refine agent instructions, skills, tools, and
      model choices before releasing changes to your business.</p>
    </div>
  </header>
  <p class="notice">Illustrative examples using synthetic data and read-only tools;
  not measured Foundry results.</p>

  <h2>The optimization loop</h2>
  <div class="flow">
    <div>1. Baseline configuration</div><div>2. Representative dataset</div>
    <div>3. Evaluate candidates</div><div>4. Review evidence</div>
    <div>5. Approve and release</div>
  </div>

  <h2>Before / after scenarios</h2>
  {cases}

  <h2>What Agent Optimizer can refine</h2>
  {targets}

  <h2>Business value</h2>
  <ul class="values">{value_items}</ul>

  <p class="footer">Release decisions combine quality, safety, cost, and latency
  evidence with human review.</p>
</main></body></html>"""


def write_html(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_html(report), encoding="utf-8")
