# Skill optimization from traces (preview)

Evaluation-driven hosted-agent optimization can improve the existing skills in the
project's `.agent_configs/baseline/skills/` directory. Foundry also provides a separate
**Skill optimization (preview)** workflow that learns lessons from authorized agent
conversations.

## When to use it

Use trace-derived skill learning when:

- The team has readable conversations in a project-authorized Application Insights
  resource linked to Foundry.
- The trace window contains representative, completed activity.
- The organization permits that data to be analyzed.
- A repeatable skill pattern is emerging from real support or operations work.

Do not use it for production adoption without reviewing the exact learned content and
testing a newly versioned skill.

## Portal flow

1. Open the existing agent in Foundry.
2. Select **Optimize**.
3. Choose **Learn from past activity**.
4. Confirm the existing agent/version.
5. Select an approved trace interval and bounded sample.
6. Choose the evaluator and dataset or request generation from traces.
7. Select optimization and evaluation model deployments already in the project.
8. Review findings, proposed skill versions, score/token/latency comparison, and run
   activity before adoption.

A `Succeeded` run means the job completed. It does not mean every proposed skill is an
improvement.

## CLI request template

Replace all placeholder values. Unix timestamps must be inclusive-start/exclusive-end
integer seconds.

```yaml
display_name: Learn enterprise disruption-triage patterns
target_configuration:
  type: foundry_agent
  name: <existing-agent-name>
  version: "<existing-agent-version>"
optimization_model_configuration:
  model: <existing-supported-optimization-model-deployment>
optimization_configuration:
  type: skill_optimization
  context:
    - type: agent_traces
      trace_window:
        type: fixed
        start_time: 1792454400
        end_time: 1793059200
        max_traces: 20
```

Submit to the **existing** project:

```powershell
azd ai agent optimize `
  --config ".\skill-optimization.yaml" `
  --project-endpoint "<existing-project-endpoint>" `
  --no-wait
```

Retain the job ID, then inspect the exact candidate and any per-skill publication result.
Do not automatically rerun a job merely because status inspection fails; rerunning can
publish duplicate skill versions.

## Evaluation distinction

Trace-derived validation data is useful but not independent held-out evidence. For final
approval, combine:

- A reviewed learned skill version.
- An approved independent validation dataset.
- Per-skill publication outcomes.
- Safety and business-policy tests.
- A manual operating owner.

This preview workflow is not the primary all-target optimization loop demonstrated by
the hosted-agent code in this repository.

