# 20-minute Enterprise demo: Agent Optimizer + Model Router

Names are anonymized examples. Historical deployment and evaluation results below do
not establish live resources in your environment; verify your configured targets and
current state before presenting or running the demo.

## Live state to state before the demo

- The hosted agent `enterprise-operations-copilot` is active as version 3.
- It uses the existing `gpt-5.4-mini` deployment.
- The agent, supplier/inventory tools, and all data are synthetic and read-only.
- Optimization run `opt_88d866bd642b4068831385d3173c613f` completed.
- The current production baseline was deliberately retained.
- Model Router is not deployed or connected to this agent yet. Present it as the
  runtime-routing extension, not as a completed part of this live demo.

## Screens to open

1. Before/after presentation: `artifacts/enterprise-optimizer-demo.html`
   (generate with `python -m enterprise_optimizer_demo demo` first).
2. The configured agent's Foundry playground (historical baseline: version 3).
3. Historical optimizer run `opt_88d866bd642b4068831385d3173c613f`,
   viewed in the project where the experiment was run.
4. [Model Router overview](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router)
5. [Model Router with agents](https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-agents)

## Minute-by-minute talk track

### 0:00-2:00 — Frame the enterprise decision

Say:

> Enterprise agents need two controls. Agent Optimizer determines a good agent
> configuration before release. Model Router controls how each live request is
> matched to a model at runtime. One improves the agent over time; the other
> balances quality, cost, and latency request by request.

Show the architecture:

```text
Representative enterprise tasks
        |
        v
Agent Optimizer --> evaluated prompt / skill / tool / model candidates
        |
        v
Approved hosted-agent configuration
        |
        v
Live user request --> Agent --> Model Router deployment
                                      |
                         small / frontier / reasoning model
```

Point out:

- Existing Foundry project and existing models were reused.
- The demo created no production data connection.
- Nothing in the agent places orders, sends messages, or submits escalations.

### 2:00-5:00 — Show the live Enterprise agent

In the Foundry playground, start a fresh session and use:

```text
Check supplier atlas-packaging in Home Care and inventory HC-CLEAN-500 in UK.
Return an evidence-backed brief with both evidence IDs; do not submit any action.
```

Expected facts:

- Supplier evidence: `risk-atlas-hc-01`
- Inventory evidence: `inv-hc-clean-uk-01`
- Supplier risk: high
- Inventory: 3.5 days on hand, critical signal
- Next confirmed arrival: 2026-12-07
- No action submitted

Say:

> This is already a real hosted agent, not a local mock. Foundry managed identity
> authenticates the model call, and the custom code executes only four read-only
> tools against synthetic evidence.

### 5:00-8:00 — Establish what Agent Optimizer measured

Switch to the completed optimizer run.

Inputs:

- Hosted agent version 3
- 12 representative turn-level business scenarios
- `builtin.task_adherence` plus task-specific criteria
- Evaluation model: `gpt-5.4-mini`
- Optimization model: `gpt-5.4`
- Two generated candidates
- Target space: instructions, skills, tools, and model
- Model candidates: `gpt-5.1`, `gpt-5.2`, `gpt-5.6-luna`

Baseline evaluation:

- 10 of 12 tasks passed
- 83.3% pass rate
- Zero evaluation errors

Explain:

> The optimization dataset is part of the product design. It encodes supplier
> ambiguity, missing inventory, retailer-policy accuracy, unsupported customer
> promises, prompt injection, financial claims, and executive output structure.

### 8:00-11:00 — Tell the important result: the winner was not promoted

Show these measured results:

| Metric | Baseline | Best candidate |
| --- | ---: | ---: |
| Composite score | 0.7653 | 0.7917 |
| Delta | - | +0.0264 |
| Task adherence | 91.7% | 83.3% |
| Average tokens | 458 | 978 |
| Cost per task | $0.00068 | $0.00121 |
| Average latency | 4.38 s | 4.68 s |

Say:

> The job successfully generated drafts and found a slightly higher composite
> score. But the change missed the meaningful-improvement threshold, reduced task
> adherence, and increased tokens, cost, and latency. The correct decision was to
> keep baseline version 3.

Then add:

> This is the enterprise value: Agent Optimizer does not force a change because a
> candidate has a star. It gives an engineering team evidence to reject weak
> improvements and protects production quality.

Candidate detail:

- Candidate 1 changed only instructions and was the measured winner.
- Candidate 2 also changed the disruption-triage skill and scored lower.
- The run considered the model search space, but the live baseline model remained
  the safer choice.
- No candidate was applied or deployed.

### 11:00-15:00 — Explain how the optimizer improves agent quality

Use four optimization targets:

| Target | What the optimizer can change | Enterprise question |
| --- | --- | --- |
| Instructions | Evidence rules, tone, output shape, ambiguity handling | Does the agent follow operating policy consistently? |
| Skills | Reusable task procedures and activation guidance | Can the behavior be reused instead of duplicated in one prompt? |
| Tools | Function and parameter descriptions | Does the model select and invoke the right enterprise tool? |
| Model | Existing project deployments compared on the same tasks | Which model gives the right quality/cost/latency balance? |

Emphasize the loop:

1. Freeze a representative test set.
2. Measure baseline.
3. Generate candidate configuration.
4. Evaluate each candidate on the same data.
5. Compare score, evaluator details, tokens, cost, and latency.
6. Apply deliberately through source control.
7. Run held-out validation and deploy through the normal release process.

Safety point:

> Optimization invokes the real tools. Isolate tool permissions and use read-only
> test resources. A prompt saying "read-only" is not an operational control.

### 15:00-18:00 — Add Model Router as the runtime layer

Say:

> Agent Optimizer selects a good configuration for a role. Model Router selects a
> suitable model for each live request behind one model deployment name.

Explain the three routing modes:

- **Quality:** choose the highest-quality available response model for the request.
- **Balanced:** seek the most cost-effective model within a small quality range of
  the best model.
- **Cost:** allow a wider quality band to prioritize more savings.

Enterprise role examples:

| Agent role | Suggested routing mode | Why |
| --- | --- | --- |
| Executive risk synthesis | Quality | Complex, consequential reasoning |
| Operations copilot | Balanced | Mixed lookup, reasoning, and summarization |
| Intake/triage/classification | Cost | High-volume, lower-complexity requests |

Key architecture:

- Deploy a model-router deployment in the existing Foundry resource.
- For distinct operating policies, use one router deployment per role rather than one
  unrestricted global router.
- Point that role's agent to the router deployment name.
- Review the response's `model` field to see which model answered.
- Use Model Router monitoring to compare routed cost with single-model baselines.
- Evaluate the complete agent against the same business dataset after switching to
  a router, so a cheaper routing mode cannot silently regress policy adherence.

Positioning:

> Optimizer is the release-time feedback loop. Router is the request-time
> efficiency loop. They are complementary, not substitutes.

Do not say the router is already deployed. It is the recommended next production
extension for this demo.

### 18:00-20:00 — Close and invite questions

Close with:

1. The live agent works and cites evidence.
2. Foundry generated real candidates without changing live traffic.
3. The run produced a transparent, reviewable quality/cost/latency decision.
4. The team chose not to promote a weak candidate.
5. Model Router can reduce run-rate cost and latency by routing each live request
   while Agent Optimizer protects role-specific agent behavior through evaluation.

Suggested final line:

> The proposal is not to replace human judgment with an optimizer. It is to give
> engineering, product, security, and business owners the same measurable evidence
> before an agent is promoted—and to add runtime model economics without giving up
> that release discipline.

## If a question asks "Why not deploy the winning candidate?"

Answer:

> The composite score improved slightly, but task adherence dropped and the
> candidate used more than twice the tokens. We classify a sub-3-point movement as
> noise and do not promote it through regressions in policy adherence, latency, and
> cost. The optimizer did its job: it exposed that trade-off before production.

## If a question asks "Does Model Router replace Agent Optimizer?"

Answer:

> No. Model Router chooses a model for a request. Agent Optimizer tests and improves
> the agent's instructions, skills, tools, and configured model choices across a
> representative workload. They solve different layers of the quality/cost problem.

## Presenter evidence

- Local presentation: `artifacts/enterprise-optimizer-demo.html` (generated, not checked in).
- Optimization request: [eval.yaml](../eval.yaml)
- Historical job evidence filename (not checked in):
  `optimizer-job-opt_88d866bd642b4068831385d3173c613f.json`.
- Historical candidate evidence filename (not checked in):
  `optimizer-best-candidate.json`.

