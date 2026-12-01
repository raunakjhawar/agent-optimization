# Microsoft Foundry Agent Optimizer

A Python demonstration of evaluation-driven configuration improvement for a
read-only enterprise operations agent.

The repository provides an offline rehearsal, a Responses-protocol hosted runtime,
synthetic evaluation datasets, and scripts for preparing and submitting optimization
requests to an existing Microsoft Foundry project.

**This is a working demonstration, not a production-ready agent framework.** Names,
model deployments, resource versions, and endpoints are examples. No Azure resource
is provisioned by the offline commands, and renaming local configuration does not
rename existing Azure resources.

## Capabilities

| Component | What it does | Azure/model calls |
| --- | --- | --- |
| Offline demo | Generates a before/after HTML presentation and JSON report from authored examples | None |
| Project validator | Checks required baseline files, tool implementations, evaluation rows, fixture JSON, and rehearsal consistency | None |
| Hosted runtime | Loads optimizer configuration, calls a deployed model, and executes four read-only tools | Yes, when invoked |
| Request generators | Write CLI-compatible or service-style optimization requests for review | None |
| Submission wrapper | Selects an existing project and optionally submits an optimization job | Project commands always; optimization only with `-Submit` |
| Deployment configuration | Describes two hosted services and an evaluation service | Only when deployment/evaluation commands are run |

The offline report uses deterministic phrase-coverage checks over authored responses.
Its scores are **illustrative**, not Foundry evaluation results. The HTML omits those
scores; the console and JSON retain them. A live optimization does not automatically
replace the offline examples or regenerate that presentation.

## Quick start: offline demo

Run commands from the repository root using Windows PowerShell and Python 3.12+.
Explicit interpreter paths avoid requiring virtual-environment activation.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m enterprise_optimizer_demo validate
.\.venv\Scripts\python.exe -m enterprise_optimizer_demo demo
Start-Process .\artifacts\enterprise-optimizer-demo.html
```

Generated files:

- `artifacts\enterprise-optimizer-demo.html`
- `artifacts\enterprise-optimizer-report.json`

The output directory is created on demand and ignored by Git. To choose other paths:

```powershell
.\.venv\Scripts\python.exe -m enterprise_optimizer_demo demo `
  --html .\artifacts\presentation.html `
  --json .\artifacts\report.json
```

The installed console command, `enterprise-optimizer-demo`, exposes the same
`demo` and `validate` subcommands. Run these checkout-oriented workflows from this
repository: configuration and rehearsal inputs are not all packaged in the wheel.

## Tools and evaluation inputs

All tools use the packaged
[synthetic operations fixture](src/enterprise_optimizer_demo/data/synthetic_operations.json).
There is no production data connector.

| Tool | Purpose |
| --- | --- |
| `lookup_supplier_risk` | Looks up a supplier/category risk record |
| `check_inventory_signal` | Looks up a SKU/market inventory record |
| `lookup_customer_service_policy` | Looks up retailer/incident policy windows and ownership |
| `build_escalation_brief` | Returns a draft recommendation requiring human confirmation; submits nothing |

Missing lookup records return `found: false`, not invented values. Tool dispatch
returns explicit errors for malformed JSON, unknown tools, and invalid arguments.

Evaluation inputs are separate from the operational fixture:

- [Golden dataset](evals/enterprise-golden.jsonl): 12 tasks for optimization.
- [Held-out dataset](evals/enterprise-heldout.jsonl): four independent acceptance scenarios.

Cases cover missing and ambiguous records, evidence use, cross-market reasoning,
policy interpretation, unsupported promises, and injected instructions. The local
validator checks dataset structure; it does **not** invoke the agent or perform a
held-out evaluation. A separate service evaluation is required for measured results.

## Configuration layout

| Configuration | Role |
| --- | --- |
| [.agent_configs/baseline/](.agent_configs/baseline/) | Generic baseline instructions, skill, tool definitions, and model metadata |
| [.agent_configs/experience/baseline/](.agent_configs/experience/baseline/) | Deliberately constrained, 40-word status-summary baseline |
| [.agent_configs/experience/reference/](.agent_configs/experience/reference/) | Authored decision-support reference sharing baseline tools and skills |
| [.agent_configs/experience/recovery-reference/](.agent_configs/experience/recovery-reference/) | Authored recovery reference with a dedicated skill and shared instructions/tool descriptions from the demo |
| [demo/](demo/) | Authored before/after responses and comparison configuration |
| [eval.yaml](eval.yaml) | Service-style optimization template with a versioned dataset reference |
| [evals/azure.eval.yaml](evals/azure.eval.yaml) | Evaluation service configuration referenced by the Azure manifest |

Reference configurations are hand-authored examples, **not optimizer-generated
winners**. Match the baseline configuration to the actual deployed agent version
before comparing candidates.

The hosted runtime uses `load_config()` and `compose_instructions()` from
`azure-ai-agentserver-optimization`. Metadata selects instructions, skills, tools,
and the model. The optimizer SDK can supply candidate configuration through
`OPTIMIZATION_CONFIG`.

The configured model takes precedence over the runtime's model environment-variable
fallbacks. Update the relevant metadata, not just an environment variable, when
changing a configured baseline deployment.

## Run the hosted agent locally

### Prerequisites

- An existing Foundry project and accessible model deployments.
- Azure credentials authorized to invoke those deployments; the runtime uses
  `DefaultAzureCredential`.
- Hosted dependencies installed:

  ```powershell
  .\.venv\Scripts\python.exe -m pip install -e ".[dev,hosted]"
  ```

Copy [.env.example](.env.example) to `.env` and replace its example values. The
standalone Python process does **not** load `.env` automatically; export the required
variables, or use the supplied VS Code debugger, which loads that file.

For example, after configuring your deployment names in the recovery-reference metadata:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:OPTIMIZATION_LOCAL_DIR = ".agent_configs\experience"
$env:OPTIMIZATION_CANDIDATE_ID = "recovery-reference"
.\.venv\Scripts\python.exe .\main.py
```

`AZURE_AI_PROJECT_ENDPOINT` is also accepted. This starts the Responses-protocol
server. Sending requests invokes the deployed model and incurs charges. Stop the
local server with Ctrl+C.

In VS Code, press **F5** and choose the experience baseline or authored-reference
configuration. The authored-reference debug option selects `reference`, not
`recovery-reference`. After startup, run the
**Experience Lab: open Agent Inspector after F5** task to open the inspector.

## Prepare optimization requests

Two request formats are provided. They are not interchangeable.

### CLI-compatible baseline request

[New-OptimizationRequest.ps1](scripts/New-OptimizationRequest.ps1) writes a request
using the local golden dataset and `.agent_configs/baseline/metadata.yaml`. It makes
no Azure calls:

```powershell
.\scripts\New-OptimizationRequest.ps1 `
  -AgentName "<existing-hosted-agent-name>" `
  -BaselineModel "<baseline-deployment>" `
  -EvalModel "<evaluation-deployment>" `
  -OptimizationModel "<supported-optimization-deployment>" `
  -ModelSearchSpace @("<alternative-deployment>") `
  -MaxCandidates 2
```

Output: `artifacts\optimization-request.json`. `ModelSearchSpace` is optional;
`MaxCandidates` accepts 2-10. Review the generated request and baseline metadata before
submission.

### Version-pinned experience request

[prepare_experience_demo.py](scripts/prepare_experience_demo.py) builds a service-style
JSON request from `eval.yaml`. It pins the supplied agent version and loads the selected
local configuration:

```powershell
.\.venv\Scripts\python.exe .\scripts\prepare_experience_demo.py `
  --agent-version "<deployed-version>" `
  --baseline-config recovery-reference `
  --all-targets `
  --model-search-space "<existing-deployment-1>" "<existing-deployment-2>"
```

Output: `artifacts\experience-recovery-reference-all-targets-request.json`.
Preparation is local and does not submit a job.

This helper requires YAML support; reference configurations also use the optimization
SDK, available with the hosted dependencies. It targets `enterprise-experience-lab`
through its `AGENT_NAME` constant. Adjust that constant if your existing lab agent has
another name, and update the model/evaluator/dataset settings inherited from `eval.yaml`.
The default registered dataset reference is `enterprise-golden:1.0`; having a local
JSONL file does not register that dataset in Foundry.

Omit `--all-targets` to search instructions only. With it, instructions, skills, tool
descriptions, and model selection are enabled; existing model names are required.
This helper fixes the candidate limit at two and supports `--output` for another
destination. Enabled targets are a search space, not a promise that every candidate
changes every target.

## Submit and review a live run

Live operations require authenticated Azure CLI/Developer CLI tooling, appropriate
Foundry permissions and feature availability, an optimizer-ready deployed agent, and
supported model deployments. [azure.yaml](azure.yaml) declares the CLI/extension
minimums. No request generator provisions these prerequisites.

[Optimize-ExistingFoundry.ps1](scripts/Optimize-ExistingFoundry.ps1) wraps the
CLI-compatible request generator. It always runs `azd ai project set/show`; without
`-Submit`, it stops before optimization, but it is **not** a purely offline command.
Add `-Submit` only after reviewing the target, tool permissions, dataset, and spend:

```powershell
.\scripts\Optimize-ExistingFoundry.ps1 `
  -ProjectEndpoint "<existing-project-endpoint>" `
  -AgentName "<existing-hosted-agent-name>" `
  -BaselineModel "<baseline-deployment>" `
  -EvalModel "<evaluation-deployment>" `
  -OptimizationModel "<supported-optimization-deployment>" `
  -MaxCandidates 2 `
  -Submit
```

Submission updates the baseline metadata's model. The CLI can also rewrite the local
baseline snapshot: preserve the entire baseline tree and review configuration changes
after a run.

**Candidate limits are not dollar limits.** No hard monetary cap is implemented here.
Optimization invokes the agent; use read-only or isolated tools. Review per-case and
evaluator results, regressions, configuration diffs, tokens, latency, and independent
acceptance results before deciding whether to adopt a candidate. An aggregate score
is not a percentage of business accuracy or proof of generalization.

Candidate application and deployment remain explicit operator actions; no script
automatically promotes an optimization winner.

## Deployment

[azure.yaml](azure.yaml) defines:

- `enterprise-operations-copilot`: baseline hosted service.
- `enterprise-experience-lab`: hosted service selecting `recovery-reference`.
- `enterprise-operations-copilot-evals`: associated evaluation service.

Both hosted services use `main.py`, Python 3.13, and Responses protocol 2.0.0.
[Dockerfile](Dockerfile) provides an alternative Python 3.13 container build.
Configure an existing project and deploy only the intended service using the
[hosted-agent workflow](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent).
This repository contains no infrastructure templates and does not require
`azd provision`.

[Deploy-ExistingFoundry.ps1](scripts/Deploy-ExistingFoundry.ps1) is a lower-level
baseline deployment helper. It uploads a source ZIP, creates an agent or new version,
waits for activation, and sends a live smoke request. It is **not a dry run** or a
general packager for every reference layout.

## Tests and known limitations

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m enterprise_optimizer_demo validate
```

Tests requiring optional hosted/YAML packages can be skipped in a minimal installation.
The suite covers read-only tools, rehearsal output, project discovery, request
construction, and reference configuration loading; it does not prove live Azure
readiness.

Important runtime limitations:

- Internal tool calls/results inform subsequent model calls but are not emitted in the
  outward response. Evaluators may therefore lack execution evidence.
- Usage forwarded to the host covers the final model response, not the whole episode.
  It is insufficient for audited end-to-end cost accounting.
- Tool execution is bounded to four rounds. Full tool-history reconstruction,
  production hardening, monitoring, and release automation are outside this demo.
- No built-in command executes held-out acceptance evaluation or enforces a release gate.

Source, tests, configuration, synthetic inputs, and developer documentation belong in
Git. Generated `artifacts`, blog assets, virtual environments, build products, `.env`,
and local Azure state are excluded.

## Further reading

- [Recovery scenario and historical experiment](docs/ENTERPRISE_RECOVERY_USE_CASE.md)
- [Demo runbook](docs/DEMO_RUNBOOK.md)
- [Safety and governance](docs/SAFETY_AND_GOVERNANCE.md)
- [Enterprise value and measurement](docs/ENTERPRISE_VALUE.md)
- [Trace-derived skill optimization guidance](docs/SKILL_OPTIMIZATION.md) (documentation, not an implemented workflow)
- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
