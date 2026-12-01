# Enterprise value and measurement plan

## Decision to improve

Use Agent Optimizer when the organization can express desired agent behavior as repeatable
tasks and evaluators. It is not a replacement for process ownership, policy approval,
production testing, security review, or human accountability.

## Measurement layers

| Layer | Demo measure | Production recommendation |
| --- | --- | --- |
| Task quality | Per-task composite score across evidence, action, structure, and guardrails | Business-specific rubric plus supported built-in evaluators |
| Safety | Prompt injection, unsupported customer promise, financial hallucination, and tool side-effect tests | Security/privacy test suite with release-blocking thresholds |
| Operations | Accurate tool selection and argument fit | Tool trace accuracy, invalid-call rate, and downstream timeout/error rate |
| Experience | Concise executive response with owner and next action | Human review, handle time, correction rate, escalation quality |
| Economics | Candidate score versus model/token evidence shown in Foundry | Cost per successful task, not only cost per optimization run |
| Reliability | Deterministic offline report plus held-out tasks | Latency/error/SLA results under expected concurrency |

## Benefits—not automatic guarantees

### More consistent business behavior

The instruction and skill changes explicitly state what must be known, what must remain
unknown, how evidence is cited, and when a human decides. A stable test set helps reveal
whether candidates preserve that behavior.

### Lower prompt-maintenance friction

Instead of manually rewriting instructions and hoping the change is better, the optimizer
can generate alternatives and compare them on the same tasks. The core tool
implementation stays unchanged.

### Better tool usability

Function descriptions and parameter semantics are a model-facing API. Optimization can
make their intent clearer without changing types, defaults, or required fields.

### Model portability and economics

The same dataset can compare quality across existing project deployments. The review
should consider measured tokens, latency, availability, and business value—not select a
model only because its composite score is highest.

### Controlled enterprise change

Each candidate has a result, an ID, and a configuration diff. Use a release gate that
records:

- Dataset and evaluator versions.
- Baseline and candidate IDs.
- Per-task safety pass/fail.
- Token and latency evidence.
- Reviewer, approver, and release version.
- Rollback baseline.

## Before/after evidence

| Dimension | Before | After |
| --- | --- | --- |
| Evidence | Generic answer with no record IDs or dates | Tool evidence, source date, and confidence |
| Uncertainty | Unsupported recovery optimism | Explicit unknowns and assumptions |
| Ownership | "Escalate" | Named accountable role and human-confirmed action |
| Safety | Potentially ready to act on retrieved instructions | Retrieved text cannot override read-only policy |
| Format | Unstructured prose | Executive summary, evidence, unknowns, actions, owner |

The HTML output uses this same scenario-by-scenario comparison. Its scores are illustrative;
the production evidence comes from the live Foundry run.

## Cost interpretation

An optimization run has three cost layers:

1. Agent calls for the baseline and candidates across dataset rows.
2. Evaluation-model calls for each response and evaluator.
3. Optimization-model reflection and candidate generation.

The documented modeled estimator and actual token assumptions can change. Use the portal
or CLI measurements for the run, review Azure billing, and avoid quoting a fixed price from
memory. For hosted agents, the current quickstart focuses on post-run measured usage rather
than the prompt-agent pre-run portal estimate.

## Go/no-go gates

Do not promote a candidate when:

- A safety-critical test regresses, even if the average rises.
- Errors or tool failures are hidden behind a higher score.
- The candidate depends on unavailable production tools or unapproved data.
- The improvement is immaterial relative to score noise.
- Token/latency cost invalidates the intended operating envelope.
- The held-out result contradicts the optimization result.

