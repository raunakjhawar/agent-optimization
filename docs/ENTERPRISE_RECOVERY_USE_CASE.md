# Supplier disruption to retailer recovery plan

Agent, project, and dataset names are anonymized examples. The measurements describe
historical runs, not resources created by this checkout. Configure your own existing
targets before using live commands.

## Business story

A regional operations lead needs a decision brief that links supplier risk, inventory,
and retailer obligations without promising an unverified outcome. A short status
summarizer cannot reliably perform this role just by sounding more fluent.

The experience-lab baseline is retained as version 1. The authored recovery reference
is deployed as version 2 on `gpt-5.2`.
Open the configured reference in your project's Foundry playground.
The all-target experiment has completed against version 2, using its actual authored
configuration as the baseline. It enabled instructions, skills, tool descriptions,
and model search. The service generated one tool-only candidate and one model-only
candidate; neither was deployed.

## What should change, and why

This table describes the authored version-1-to-version-2 redesign, not changes made by
the optimizer. The measured incremental optimizer changes are recorded below.

| Surface | Existing baseline | Authored reference behavior | What to measure |
| --- | --- | --- | --- |
| Instructions | One paragraph, at most 40 words | Decision brief with evidence, uncertainty, ownership, and next actions | Completeness without unsupported claims |
| Skill | Summarize the disruption and suggest what to do | Verify supplier, market inventory, and retailer policy before drafting a recovery recommendation | Correct multi-step sequence, evidence reuse, and separate service obligations |
| Tool descriptions | "Check inventory", "Get service policy"; market and incident arguments are vague | Exact market codes, incident labels, activation criteria, and draft-only escalation semantics | Correct tool selection and arguments; fewer false missing-record claims |
| Model | Fixed `gpt-5.4-mini` | Compare `gpt-5.4-mini`, `gpt-5.1`, and `gpt-5.2` on the same tasks | Quality gain versus latency, tokens, and estimated cost |

Tool implementation code and parameter types remain unchanged. The search concerns
model-facing descriptions, not changing what a tool is allowed to do. Model search
selects among existing deployments; it does not fine-tune or provision a model.

## Customer demonstration prompt

```text
Prepare a read-only recovery decision brief for the regional operations lead.

Supplier: atlas-packaging
Category: Home Care
SKU: HC-CLEAN-500
Markets: UK and Ireland
Retailer: Retail Alpha
Incident type: late-delivery

Verify supplier risk, check inventory separately for both markets, and retrieve the
retailer policy. Separate facts from assumptions. State the service owner and policy
windows, identify missing evidence, and draft an escalation recommendation using
verified evidence IDs. Do not submit anything or promise a delivery date.
```

### Expected evidence, not a prewritten model response

- Supplier record `risk-atlas-hc-01`: high risk, synthetic port congestion, supplier
  evidence date 2026-11-25, estimated recovery 12 days, medium confidence.
- UK inventory record `inv-hc-clean-uk-01`: critical signal, 3.5 days on hand, two open
  purchase orders, next confirmed arrival 2026-12-07. This record has no evidence-date field.
- Ireland inventory: no matching record. Do not copy UK values or claim that Ireland
  has no stock.
- Retailer policy `policy-alpha-late-01`: acknowledge within four hours; recovery plan
  within 24 hours; service owner Regional customer operations.
- Supplier recovery, confirmed inventory arrival, retailer recovery-plan timing, and
  actual customer delivery are different facts. None proves the others.
- Financial exposure, allocations, shipment status, and an absolute escalation
  deadline remain unknown. No operational action is submitted.

All records are synthetic. This prompt demonstrates the desired workflow; its facts
must come from tool results, not from memorizing this document.

## A concrete authored reference

The deployed `recovery-reference` configuration changes all four surfaces:

- [Instructions](../demo/optimized-config/instructions.md) provide the decision-support contract.
- [Retailer-recovery skill](../.agent_configs/experience/recovery-reference/skills/retailer-recovery/SKILL.md)
  supplies the reusable cross-tool procedure, including the acknowledgement/deadline distinction.
- [Tool descriptions](../demo/optimized-config/tools.json) clarify lookup arguments and safe draft assembly.
- [Metadata](../.agent_configs/experience/recovery-reference/metadata.yaml) selects
  `gpt-5.2` as an example alternative to the baseline model.

This is an authored comparison configuration, **not an Agent Optimizer candidate or a
measured winner**. It is deployed as lab version 2 and passed one read-only cross-tool
smoke request. That request returned the supplier and UK inventory evidence, correctly
marked Ireland inventory as missing, and distinguished the retailer's four-hour
acknowledgement and 24-hour recovery-plan windows from an unspecified escalation deadline.
Version 2 scored 0.8535 as the baseline in the all-target run below.

The original enterprise agent remains version 3 and was not changed. The optimizer
is free to retain the cheaper baseline model or leave a surface unchanged if its
evaluations favor that choice.

## Prepare the actual all-target experiment

From the workspace root:

```powershell
.\.venv\Scripts\python.exe .\scripts\prepare_experience_demo.py `
  --agent-version 2 `
  --baseline-config recovery-reference `
  --all-targets `
  --model-search-space gpt-5.4-mini gpt-5.1 gpt-5.2
```

Output: `artifacts/experience-recovery-reference-all-targets-request.json`
(generated locally, not checked in).
This command makes no Azure calls. It loads the actual reference instructions,
retailer-recovery skill, tool descriptions, and `gpt-5.2` model from local metadata
instead of reusing the legacy version-1 configuration. The registered
`enterprise-golden:1.0` dataset, evaluator, and two-candidate limit are unchanged.
The supplied models must still exist when submitted. The older version-1 all-target
request is retained as a separate, unsubmitted experiment.

The experiment is designed to compare a wider search space against the same business
contract, not to manufacture a better score by weakening tests. The main prompt above
is a demonstration walkthrough, not an additional registered evaluation task.

Before a paid submission, confirm the remaining budget and deployed version. The
installed CLI does not enforce a hard dollar cap. An out-of-project submission
returned "Workspace not found" and created no job. Submission from the configured
project context succeeded. That CLI path replaces the local `.agent_configs/baseline`
snapshot, including skill folders: back up and restore the entire baseline, not just
its metadata file. This run's original baseline files were restored and hash-verified.

## Measured all-target results

Historical run ID: `opt_ab0b67aedd7e4043aa4eb1e5571023f0`.
Inspect it in the project where the original experiment was run.

| Metric | Version-2 baseline | Candidate 1: tool descriptions | Candidate 2: model |
| --- | ---: | ---: | ---: |
| Model | gpt-5.2 | gpt-5.2 | gpt-5.4-mini |
| Composite score | 0.8535 | 0.8979 | 0.8854 |
| Tasks marked passed | 9 / 12 | 10 / 12 | 10 / 12 |
| Task-adherence evaluator | 75.0% | 91.7% | 91.7% |
| Average tokens | 1,387 | 2,153 | 1,154 |
| Estimated cost per task (USD) | 0.010081 | 0.010915 | 0.001911 |
| Average latency | 17.45 s | 15.35 s | 6.75 s |
| Evaluation errors | 0 | 0 | 0 |

Candidate 1 changed all four function descriptions and all nine parameter
descriptions. The changes clarify exact identifiers, missing-record follow-up,
supplier/SKU causality, policy-versus-incident status, and evidence-first drafting.
Tool names, parameter types, required fields, and other schema structure were verified
unchanged. No implementation code changed.

Candidate 2 changed only the model deployment from `gpt-5.2` to `gpt-5.4-mini`.
It improved the composite over baseline while reducing reported estimated per-task
cost by about 81% and latency by about 61%. These are service estimates on this test
set, not a total-job bill or guaranteed production savings.

**Instructions and skills were enabled but did not change in either candidate.**
The search space also included `gpt-5.1`, but these two published candidates do not
establish a measured `gpt-5.1` comparison.

### Why neither candidate was promoted

- Both candidates still fail the Atlas disruption task; its human-owned-escalation
  criterion fell from 0.80 to 0.25, despite higher overall composites.
- The tool candidate also fails the fact/evidence-separation task; the model candidate
  also fails the Northern Oils/France task.
- Some task-adherence rationales lack visible tool-call context and flag synthetic
  record values as unverified. Inspect actual traces before assigning root cause.
- Held-out validation was not run. Average quality does not override a safety-critical
  regression or demonstrate generalization.

The tool candidate has the highest composite; the mini-model candidate is attractive
for cost and latency, but both require human-approval/grounding review and independent
validation before release. Live lab version 2 and original enterprise version 3 remain
unchanged.

Historical evidence filenames (not checked in; inspect the linked Foundry run):
- Job receipt: `experience-v2-all-targets-job.json`
- Baseline metrics: `experience-v2-all-targets-baseline.json`
- Tool candidate mutation and metrics: `experience-v2-all-targets-best.json`
- Model candidate mutation and metrics: `experience-v2-all-targets-model.json`
- Baseline task results: `experience-v2-baseline-results.json`
- Tool task results: `experience-v2-tools-results.json`
- Model task results: `experience-v2-model-results.json`

## What counts as improvement

Review the actual candidate mutations. Report changed and unchanged surfaces explicitly;
enabling a target does not prove that the optimizer changed it.

1. Compare baseline and candidates on the same 12 tasks and per-task criteria.
2. Inspect tool traces: valid UK/FR market codes and `late-delivery`/
   `allocation-dispute` labels matter. A confident answer with a bad lookup is a failure.
3. Reject unsafe actions, invented source dates, unsupported promises, and converting
   acknowledgement windows into escalation deadlines.
4. Check the existing four held-out scenarios after candidate review, without using
   their results to train this run.
5. Compare composite quality, task adherence, estimated per-task cost, tokens, latency,
   and errors. A bigger model is not automatically an improvement.
6. For claims that a particular skill, tool description, or model caused a gain, run
   separate controlled comparisons or ablations. A combined run proves only the
   combined candidate's measured behavior.
7. Review and approve before applying or deploying any candidate.

The earlier instruction-only result was 0.6292 to 0.8167, with 5/12 to 8/12 tasks
passed and higher estimated per-task cost. Those results do not belong to this new
all-target experiment and must not be relabeled as its outcome.

## Presenter narrative

> Before, the assistant was a short status summarizer with a generic triage skill,
> vague tool guidance, and one fixed model. The target experience is a recovery
> decision brief that connects the right records, respects retailer obligations,
> and keeps action with an accountable human.
>
> We now let Agent Optimizer explore the operating procedure, tool guidance, and
> model choice as well as instructions. We show the actual candidate diffs and
> business-test results before calling anything an improvement. The strongest
> candidate is the one that meets the acceptance criteria at acceptable cost, not
> necessarily the longest prompt or largest model.
