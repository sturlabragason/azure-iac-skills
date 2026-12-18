# Azure IaC agent skills

[![CI](https://github.com/sturlabragason/azure-iac-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/sturlabragason/azure-iac-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-6_skills-8A2BE2)](#skills)
[![Agents](https://img.shields.io/badge/agents-4-8A2BE2)](#agents)
[![Claude Code](https://img.shields.io/badge/Claude_Code-ready-D97757?logo=anthropic&logoColor=white)](#install)
[![GitHub Copilot](https://img.shields.io/badge/GitHub_Copilot-ready-000000?logo=githubcopilot&logoColor=white)](#install)
[![Terraform](https://img.shields.io/badge/Terraform-%E2%89%A51.7-7B42BC?logo=terraform&logoColor=white)](https://developer.hashicorp.com/terraform)
[![Bicep](https://img.shields.io/badge/Bicep-supported-0078D4?logo=microsoftazure&logoColor=white)](https://learn.microsoft.com/azure/azure-resource-manager/bicep/)
[![Azure](https://img.shields.io/badge/Azure-CAF_%2B_WAF-0078D4?logo=microsoftazure&logoColor=white)](https://learn.microsoft.com/azure/cloud-adoption-framework/)
[![gitleaks](https://img.shields.io/badge/secrets-gitleaks-2ea44f)](https://github.com/gitleaks/gitleaks)

Agent skills and agents for building Azure infrastructure with Terraform or Bicep the way a
careful platform team does: zero stored secrets, private networking, an offline quality gate,
observability, and a runbook-driven rollout where every change goes from review to live proof
through a crew of agents, with a human at every gate.

- [How it works](#how-it-works)
- [Skills](#skills)
- [Agents](#agents)
- [Install](#install)
- [Quick start](#quick-start)
- [Repository layout](#repository-layout)
- [Requirements](#requirements)
- [Evals and CI](#evals-and-ci)
- [Contributing](#contributing)
- [Licence](#licence)

## How it works

A rollout is a **master execution runbook**: numbered steps, each one small change with its own
branch, PR, apply and live proof. Each step runs in three phases with a user gate after each.

```mermaid
flowchart LR
    R[Runbook row] --> A
    subgraph A[A. Review]
        A1[azure-architect<br/>verify claims: code, live, Learn, provider schema] --> A2[Plan with claim table<br/>and baselines]
    end
    A --> G1{{Gate: plan approved}}
    G1 --> B
    subgraph B[B. Build in own worktree]
        B1[azure-architect<br/>writes IaC, offline gate green] --> B2[azure-auditor x angles<br/>read-only, parallel]
        B1 --> B3[azure-docs-keeper<br/>docs, diagrams, runbook row]
    end
    B --> G2{{Gate: commit and PR text approved}}
    G2 --> C
    subgraph C[C. Ship]
        C1[azure-release-operator<br/>PR, plan delta go/no-go] --> C2[User queues apply<br/>and approves pipeline gate]
        C2 --> C3[Live proof on the data plane] --> C4[Done line with PR and build links]
    end
    C --> M[Merge]
```

What makes it different from "ask an agent to write Terraform":

- **Claims are verified, not trusted.** Every statement in a step is checked against the code,
  live Azure, Microsoft Learn and the locked provider schema, and marked ✅, ⚠️ UNCONFIRMED or ❌.
- **One writer, many readers.** One agent writes per repo; auditors review one angle each, with
  the diff and the criteria only, not the writer's reasoning.
- **Done means proven.** ARM `Succeeded` is not proof. A step is done after a succeeded apply and
  live checks on the data plane, compared with a baseline recorded before the change.
- **Docs stay true in the same PR.** Status words need evidence; a merged but unapplied change
  is never marked done.
- **Humans keep the dangerous buttons.** Agents never queue applies, approve gates or merge
  unless told to.

## Skills

| Skill | Use it for |
| --- | --- |
| [`azure-runbook`](skills/azure-runbook/SKILL.md) | Run a rollout from a master execution runbook: start one, take step N with the agent crew, audit it against live state. Includes a [runbook template](skills/azure-runbook/references/runbook-template.md). |
| [`azure-architecture`](skills/azure-architecture/SKILL.md) | Entry point: workload or landing zone design, the per-step workflow (phases A–C), tenant admin requests, CAF and Well-Architected reviews |
| [`azure-zero-secret-identity`](skills/azure-zero-secret-identity/SKILL.md) | Managed identities, Entra app roles, Easy Auth, APIM token validation, keyless Foundry and Azure OpenAI, workload identity federation, two-phase key removal, proof battery |
| [`azure-private-networking`](skills/azure-private-networking/SKILL.md) | Subnet plan and delegations, private endpoints and DNS zones, VNet integration, NAT egress, APIM network modes, Front Door Private Link |
| [`azure-iac-quality`](skills/azure-iac-quality/SKILL.md) | Module layout, offline gate (fmt, validate, TFLint, Trivy, `terraform test`), Checkov triage, reading a plan for destroy and replace risk |
| [`azure-observability`](skills/azure-observability/SKILL.md) | Diagnostic settings, log categories, alert tiers, structured logs, W3C tracing, KQL triage |

## Agents

| Agent | Writes | Role |
| --- | --- | --- |
| [`azure-architect`](agents/azure-architect.md) | IaC, in the worktree it is given | Designs, plans, and writes the Terraform or Bicep for one approved change |
| [`azure-auditor`](agents/azure-auditor.md) | Nothing | Reviews from one angle per run: `caf`, `security`, `network`, `observability`, `pipeline`, `data`, `live` |
| [`azure-docs-keeper`](agents/azure-docs-keeper.md) | Docs only | Docs impact list, diagrams and renders, README counts, terraform-docs blocks, runbook row and done line |
| [`azure-release-operator`](agents/azure-release-operator.md) | The PR | Opens the PR, watches the pipeline, plan delta go/no-go, live evidence, structured failure reports |

## Install

### Claude Code

All projects:

```bash
git clone https://github.com/sturlabragason/azure-iac-skills.git
cp -r azure-iac-skills/skills/* ~/.claude/skills/
cp azure-iac-skills/agents/*.md ~/.claude/agents/
```

One repository: copy the same folders into `.claude/skills/` and `.claude/agents/` in that
repository.

### GitHub Copilot

Copy `skills/*` into `.github/skills/` in the repository. Copy each agent to
`.github/agents/<name>.agent.md`.

### Other agents

Each skill is a folder with a `SKILL.md` in the Agent Skills format: YAML front matter with
`name` and `description`, then Markdown. Any agent that loads that format can use them. Install
the skills together: they link to each other's references by relative path.

## Quick start

Design a workload:

```text
Use the azure-architecture skill: design the Azure hosting for our new internal API,
private only, no stored secrets, dev, test and prod. Then have azure-auditor review it
with the security and network angles.
```

Start and run a rollout:

```text
Use azure-runbook: turn that design into a master execution runbook, admin requests first.
Review step 1.
```

Run the offline gate in a Terraform repository:

```bash
skills/azure-iac-quality/scripts/validate-all.sh <repo-root>
```

The gate needs `terraform`; it runs `tflint` and `trivy` when installed and skips them
otherwise.

## Repository layout

```text
skills/<name>/
├── SKILL.md            # front matter + instructions
├── references/         # detail loaded on demand
├── scripts/            # executable helpers
└── evals/trigger.json  # prompts that should and should not load the skill
agents/<name>.md        # agent definitions
tools/lint_skills.py    # repository linter used by CI
```

## Requirements

- Terraform 1.7 or later (`terraform test` with mock providers).
- Azure CLI for live checks and Bicep.
- Optional: TFLint with the azurerm ruleset, Trivy, Checkov, terraform-docs.

## Evals and CI

- `skills/*/evals/trigger.json` lists prompts that should and should not load each skill. Use
  them with any skill trigger evaluator.
- CI ([`ci.yml`](.github/workflows/ci.yml)) runs on every push and PR:
  - `tools/lint_skills.py`: front matter (name matches folder, description 1–1024 characters),
    agent files, eval JSON shape, relative links;
  - `shellcheck` on the scripts;
  - `gitleaks` over the full history.

Run the linter locally:

```bash
python3 tools/lint_skills.py
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues as described in
[SECURITY.md](SECURITY.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Licence

[MIT](LICENSE) © 2026 Sturla Bragason.
