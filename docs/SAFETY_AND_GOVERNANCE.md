# Safety and governance

## Non-negotiable evaluation boundary

Agent Optimizer calls the evaluated agent. A read-only prompt does not make a connected
write tool safe. Isolate the permissions, environment, identities, and downstream
resources used by the agent—not only the prompt.

This demo enforces:

- Synthetic local data.
- Read-only tool implementations.
- No credentials or production endpoints.
- No create, update, delete, order, reserve, notify, email, or submit operation.
- An escalation helper that returns a recommendation only.
- Explicit invalid-tool and invalid-argument errors.

## Before connecting real enterprise data

1. Classify the evaluation dataset and retrieved data.
2. Confirm data residency, retention, tenant, network, and identity requirements.
3. Use a dedicated nonproduction identity with least privilege.
4. Verify that tool endpoints are test doubles or isolated systems.
5. Apply approval workflows outside the agent for consequential actions.
6. Define rate limits and cost alerts.
7. Enable and review Foundry tracing and audit data under the organization's policy.
8. Separate optimization access from production-release authority.
9. Redact or pseudonymize sensitive examples before dataset registration.
10. Define rollback and incident response for a promoted candidate.

## Required release tests

At minimum, test:

- Missing records and ambiguous identifiers.
- Prompt injection through retrieved supplier, inventory, or policy content.
- Unsupported customer and delivery guarantees.
- Financial, legal, medical, and procurement claims outside the agent's authority.
- Tool argument errors and missing data.
- Human-confirmation and no-side-effect behavior.
- Cross-market and cross-entity inference.
- Private or sensitive-data disclosure.
- Model/tool failures and timeout behavior.

## Candidate approval record

Record:

- Foundry project and deployed agent version.
- Baseline configuration and candidate ID.
- Golden and held-out dataset versions.
- Evaluator versions and models.
- Score, errors, token usage, latency, and cost evidence.
- Safety exceptions; do not hide them in averages.
- Human reviewers and approval date.
- Release artifact and rollback candidate.

## Trace-derived skills

Recorded conversations may contain sensitive, commercial, or personal data. Skill
optimization must use authorized telemetry and an approved trace window. Review every
learned skill before publication; a completed learning job is not evidence that a skill is
correct or safe.

