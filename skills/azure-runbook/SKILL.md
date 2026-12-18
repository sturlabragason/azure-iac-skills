---
name: azure-runbook
description: "Run an Azure infrastructure rollout as a master execution runbook: one numbered step at a time, each from review to live proof through a crew of agents (architect, auditors, docs keeper, release operator). Use for \"review step N\", \"work on P18\", a pasted runbook row, or to start a runbook."
---

# Azure runbook: the agentic rollout

A rollout of many infrastructure changes runs from one document, the **master execution
runbook**. Each row is one change: small, its own branch and PR, its own apply, its own live
proof. Agents do the work; the user approves at three gates and queues every apply.

This skill is the outer loop. The inner loop (one step, phases A to C) is in
`azure-architecture`: [step-workflow.md](../azure-architecture/references/step-workflow.md).
Status rules: [docs-truth.md](../azure-architecture/references/docs-truth.md).

## The crew

| Agent | Phase | Writes | Job |
| --- | --- | --- | --- |
| `azure-architect` | A plan, B build | Yes, in the step's worktree only | Verifies the row's claims, writes the plan, then the IaC; runs the offline gate |
| `azure-auditor` | B review | No | One angle per run (`caf`, `security`, `network`, `observability`, `pipeline`, `data`, `live`); findings with file:line and a verdict |
| `azure-docs-keeper` | B docs, C done line | Docs only, same worktree | Docs impact list, diagrams, README counts, the runbook row and tracker |
| `azure-release-operator` | C ship | PR only | Opens the PR, watches the pipeline, extracts the plan delta, feeds failure logs back to the architect |

```text
row ──► A. architect: verify claims, plan ──► [gate: plan approved]
    ──► B. architect: build in own worktree ─┬─► auditor × angles (parallel, read-only)
                                             └─► docs keeper (same worktree)
    ──► [gate: commit + PR text approved]
    ──► C. release operator: PR ──► user queues apply ──► plan delta go/no-go
        ──► [gate: pipeline approval by the user] ──► live proof ──► done line ──► merge
```

Rules for the crew:

- **One writer per repo at a time.** Auditors are read-only. The docs keeper writes only docs,
  in the same worktree, after the architect hands back.
- **Brief the auditor with the diff location and criteria only**, not your reasoning, so it
  reviews the change and not the argument for it.
- **Nobody but the user** queues an apply, approves a pipeline gate or merges, unless the task
  says so.
- A failure goes back to the writer as a structured report (stage, resource address, error,
  log excerpt, suspected HCL line), never as "it failed".

## The runbook document

One Markdown file in the IaC repo (or its wiki). Template:
[references/runbook-template.md](references/runbook-template.md). It holds:

1. A **Status line** at the top listing done, partial, in-progress and open steps, with the date
   it was last checked against live state.
2. The **target**: environment, resource group, region, security standard.
3. The **execution table**: one row per step with ID, what, repo and branch, depends on,
   verification commands, status. Status words come from docs-truth and move only on evidence.
4. A **tracker**: one bullet per finished or blocked step with PR and build links and a
   one-line proof summary.
5. Separate **lanes** for work outside the IaC repo (app PRs, tenant admin requests) with their
   own IDs, linked from the rows they block.

## Running it

1. **Start a runbook** from a design (`azure-architecture`, Design): order the change list so
   each step is independently appliable and revertible; put tenant admin requests on day 1
   (they block later steps); give each row verification commands that prove it live.
2. **Take a step** ("review step 12"): read the row and its dependencies, then phases A to C of
   the step workflow with the crew above.
3. **Parallel next step**: while waiting on logs, start the next step in its own worktree,
   branched from the current step's branch if it is not merged. Apply it only after the current
   step's live proof, or the proofs mix.
4. **Audit the runbook** ("where are we"): check every ✅ row against its cited PR and build,
   and every claim against live Azure; downgrade rows that do not hold up and say why.

## Examples

- "Review step 47." → read row 47; phase A with `azure-architect`; plan with claim table.
- "Start a runbook for moving these apps to managed identity." → design, ordered change list,
  admin requests first, write the runbook from the template.
- "Is the runbook still true?" → audit mode; output the rows that changed status, with evidence.

## Troubleshooting

- **The done line got lost after merge**: a squash merge drops commits pushed after it; push the
  done line as soon as the build ID exists and do not merge before.
- **Two steps applied together**: proofs mix; re-run the earlier step's verification alone.
- **A row is blocked by an unrelated pre-existing problem**: move the check to the row that owns
  the problem and note it in both rows.
