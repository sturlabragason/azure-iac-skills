---
name: azure-architecture
description: "Entry point for Azure architecture work: workload or landing zone design, multi-repo migrations as gated phases, one infra step from review to live proof, tenant admin requests, CAF/Well-Architected reviews. Chains the azure-* skills. Not for one narrow azure-* question."
---

# Azure architecture: the workflow

One way of working for Azure changes, from "what should we build" to "it is live and proven".
It chains the four topic skills and four agents; `azure-runbook` runs many changes in sequence. Each phase ends at a gate the user approves,
because the expensive mistakes (an apply that destroys, a secret that ships, a status that
lies) are cheap to stop before the gate and costly after it.

## When to use which entry

| The user says | Start at |
| --- | --- |
| "Design the Azure setup for X", "what should the landing zone look like" | Design (below), then the step workflow per change |
| "Plan the move to managed identity across these repos" | [references/step-workflow.md](references/step-workflow.md), section Plan |
| "Do step 12", "work on this infra change", pastes a runbook row | Step workflow phases A to C (with `azure-runbook` for the runbook row and tracker) |
| "Review this design / this Terraform against CAF and WAF" | Audit only: dispatch `azure-auditor` per angle |
| "We need the tenant admin to create the app registrations" | [references/admin-requests.md](references/admin-requests.md) |
| A single narrow question (one DNS zone, one role name) | The matching topic skill directly, not this one |

## Skills this chains

| Phase or concern | Load |
| --- | --- |
| Identity, Entra app roles, Easy Auth, keyless calls, pipeline federation | `azure-zero-secret-identity` |
| VNet, subnets, private endpoints, private DNS, egress, APIM network mode | `azure-private-networking` |
| Terraform or Bicep layout, offline gate, plan review | `azure-iac-quality` |
| Diagnostic settings, alerts, KQL triage, tracing | `azure-observability` |
| AI gateway policies, token limits, caching, content safety, backend routing | `azure-aigateway` from [microsoft/azure-skills](https://github.com/microsoft/azure-skills), if installed (load with `azure-zero-secret-identity` for keyless production auth) |

Load only the ones the change touches. A private-endpoint change needs networking and IaC, not
observability, unless it adds a resource that must log.

## Design (new workload or landing zone)

1. Write the requirements as a short list, each labelled SOURCED (quote and where it came from)
   or PROPOSED (your inference). Never present a PROPOSED item as a hard requirement.
2. Partition every analysis into `[AS-IS]` (what exists today, from code and live state),
   `[TO-BE]` (the target) and `[DELTA]` (the concrete changes). Keep legacy shims out of TO-BE.
3. Walk the five Well-Architected pillars and the CAF design areas the workload touches
   (identity, network topology, resource organisation and naming, governance, management). For
   each, take the Microsoft default and state it; deviate only with a reason.
4. Fix the non-negotiables (below) and the environment model up front: dev, test and prod roots
   with identical code, differing only in tfvars and backend.
5. Output: the design doc with requirements, AS-IS/TO-BE/DELTA, a decision list (option,
   recommendation, source), a diagram, and the ordered change list that feeds the plan.

## Step workflow (each change)

Full detail in [references/step-workflow.md](references/step-workflow.md). In short:

| Phase | What happens | Gate |
| --- | --- | --- |
| A. Review | Sync main, verify every claim (code, live, Learn, provider schema, consumers), record baselines, find what the request missed, docs impact scan | Plan approved |
| B. Build | Own worktree, one writer (`azure-architect` or inline), offline gate green, parallel read-only audits (`azure-auditor`, one angle each), docs pass | Commit and PR text approved |
| C. Ship | PR, the user queues the apply, plan delta checked against the expected count, live proof on the data plane, done line with evidence | Pipeline gate approved, then merge |

## Agents

| Agent | Role | Writes |
| --- | --- | --- |
| `azure-architect` | Designs, plans, and writes IaC in the worktree it is given | Yes, one repo at a time |
| `azure-auditor` | Reviews a diff or a live environment from one angle: `caf`, `security`, `network`, `observability`, `pipeline`, `data`, `live` | No, read-only |
| `azure-docs-keeper` | Docs impact list, diagrams, READMEs, runbook row and done line, in the change's worktree | Docs only |
| `azure-release-operator` | PR, pipeline watch, plan delta go/no-go, live evidence, failure reports to the writer | PR only |

Give the auditor only the diff location and the criteria, not your reasoning, so it reviews the
change rather than your argument for it. Run two or three angles in parallel on risky changes.

## Non-negotiables

- Zero stored secrets: no keys, SAS, passwords or connection strings with credentials; shared
  key and local auth disabled; managed identity or workload identity federation everywhere.
- Single writer per repo; reviewers and auditors are read-only.
- Environment roots share byte-identical code; only tfvars, backend and README differ.
- Done means proven: a succeeded apply and live checks with output. ARM `Succeeded` alone is not
  proof; probe the data plane.
- The user queues applies and approves gates. Never queue an apply, approve a gate or merge on
  their behalf unless the task says so.
- Docs and status stay true in the same PR: [references/docs-truth.md](references/docs-truth.md).

## Outputs

- Design: requirements (SOURCED/PROPOSED), AS-IS/TO-BE/DELTA, decisions with sources, diagram.
- Phase A: a plan with a claim table (✅ / ⚠️ UNCONFIRMED / ❌ with evidence), missed items,
  decisions, files, docs impact, verification commands and baselines.
- Phase B: green offline gate output, audit findings with file:line, each fixed or answered.
- Phase C: PR text under 4000 characters with a Docs list, the plan delta arithmetic, live proof
  output, and the status row moved only on evidence.

## Examples

- "Design the Azure hosting for our new internal API, private only, no secrets." → Design
  section; load identity and networking; output the design doc and change list.
- "Take step 7 of the runbook: add the Key Vault private endpoint." → Phases A to C; load
  networking and IaC; dispatch `azure-auditor` with angles `network` and `security`.
- "Review this Bicep against CAF before the client sees it." → `azure-auditor` angle `caf`,
  then `security`; report findings with file:line and a verdict.

## Troubleshooting

- Apply shows more changes than expected: recount resource by resource and diff against the
  previous apply's plan; recurring noise (helpers replaced every apply) is listed, not ignored.
- Everything shows `Succeeded` but traffic fails: trace from DNS, then routing, then ARM state,
  then the service's own answer; the first layer that disagrees is the cause.
- Live check shows no data after the apply: compare with the baseline recorded in phase A; with
  no baseline the absence proves nothing. Telemetry lags 2 to 5 minutes.
- A reviewer says "I believe": it stays UNCONFIRMED until a Learn page, the provider schema or a
  live probe shows it.
