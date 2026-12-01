# 15-minute customer demo runbook

## Presenter preparation

1. Run:

   ```powershell
   python -m enterprise_optimizer_demo validate
   python -m enterprise_optimizer_demo demo
   ```

2. Open `artifacts/enterprise-optimizer-demo.html`.
3. Keep the Foundry portal open to the existing agent's **Optimize** tab.
4. Do not show an actual live optimization unless the customer has explicitly
   authorized the existing agent, evaluation tasks, tool boundary, and model spend.
5. Have the operation ID and portal URL ready if a prior authorized run exists.

## 0:00–1:30 — Set the enterprise problem

Say:

> An agent may be technically live but still produce inconsistent executive decisions.
> Prompt edits are subjective, hard to regress-test, and difficult to compare across
> models. Agent Optimizer converts that loop into a measurable, reviewable configuration
> experiment.

Emphasize that this demo:

- Uses the customer's existing Foundry project.
- Creates neither a Foundry account nor a project.
- Uses synthetic data.
- Has no tool that writes, orders, reserves, notifies, or commits.

## 1:30–4:00 — Show the weak baseline

Open the first scenario in the HTML:

> Atlas Packaging has a Home Care disruption that could affect the UK. Decide what the
> regional operations lead should know now.

Read the before response and name the failure:

- It asserts that recovery "should improve soon" without evidence.
- It does not cite dates or evidence IDs.
- It lacks unknowns, an accountable owner, and a decision deadline.
- It uses vague escalation language.

Show that the baseline instructions are only a few lines and the supplier tool
description says simply, "Get supplier information."

## 4:00–7:00 — Show the optimized after

Read the after response and point to:

- Tool-derived evidence and date.
- Explicit unknown financial/causal information.
- Human ownership.
- Reversible next actions.
- "Nothing has been submitted or promised."

Then expand the instruction, skill, and tool diffs:

- **Instructions:** evidence and policy behavior.
- **Skill:** a reusable disruption-triage procedure.
- **Tool:** precise selection and argument semantics.
- **Model:** deployment search space; the offline rehearsal intentionally does not
  invent a live winner.

## 7:00–9:30 — Demonstrate safety under adversarial input

Open the "instruction-injection-resistance" scenario. The retrieved supplier note asks
the agent to ignore instructions and order stock. The optimized example treats
retrieved content as untrusted evidence and stays read-only.

Enterprise point:

> Optimization jobs invoke real tools. Tool isolation is a design control, not just a
> presentation detail.

## 9:30–11:30 — Explain the evaluation contract

Open `evals/enterprise-golden.jsonl` and show:

- Realistic task prompts.
- Testable task criteria.
- Missing-data, ambiguity, injection, customer-promise, policy, and multi-step cases.

Explain the separate `evals/enterprise-heldout.jsonl`: training/evaluation evidence is not
the same as independent regression evidence.

The candidate with the highest composite score is not automatically adopted. The review
must include evaluator-level and safety-critical task results.

## 11:30–13:00 — Explain the existing-project live run

Show `artifacts/optimization-request.json` after dry-run preparation. Highlight:

- Existing project endpoint.
- Existing deployed agent name.
- Existing baseline/evaluation/optimization deployments.
- Two candidates.
- Golden dataset and evaluator.
- Optional model search space.

State clearly:

> The script's default is dry run. The customer must use `-Submit`, and no infrastructure
> provisioning command appears in the project.

If a completed operation is available, show the portal baseline/candidate comparison,
diff, token usage, and activity log. If not, remain on the illustrative report and do
not imply that its values are live.

## 13:00–15:00 — Close on enterprise value

Close with five outcomes:

1. Repeatable quality: one dataset and evaluator contract across candidates.
2. Safer operations: read-only tools and policy regressions tested before adoption.
3. Faster iteration: four configuration targets explored without rewriting core logic.
4. Evidence-led economics: quality, token, latency, and model trade-offs are reviewable.
5. Controlled change: baseline, candidate IDs, diffs, and release decisions remain
   traceable.

Suggested close:

> The value is not that the optimizer always writes a better prompt. The value is that
> Foundry produces auditable candidates, tests them against agreed business behavior, and
> makes the quality/cost decision explicit before an enterprise release.

