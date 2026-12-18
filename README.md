# Azure IaC agent skills

Agent skills and two agents for designing, building, reviewing and shipping Azure
infrastructure with Terraform or Bicep: zero stored secrets, private networking, an offline
quality gate, observability, and a gated review-build-ship workflow with live proof.

Each skill is a folder with a `SKILL.md` (Agent Skills format: YAML front matter with `name`
and `description`, then Markdown instructions) plus optional `references/`, `scripts/` and
`evals/`.

## Contents

| Name | Kind | Use it for |
| --- | --- | --- |
| [`azure-architecture`](skills/azure-architecture/SKILL.md) | skill, entry point | Workload or landing zone design, multi-repo changes as gated phases, one infra change from review to live proof, tenant admin requests |
| [`azure-zero-secret-identity`](skills/azure-zero-secret-identity/SKILL.md) | skill | Managed identities, Entra app roles, Easy Auth, APIM token validation, keyless Foundry and Azure OpenAI, workload identity federation, two-phase key removal |
| [`azure-private-networking`](skills/azure-private-networking/SKILL.md) | skill | Subnet plan, private endpoints and DNS zones, VNet integration, NAT egress, APIM network modes, Front Door Private Link |
| [`azure-iac-quality`](skills/azure-iac-quality/SKILL.md) | skill | Module layout, offline gate (fmt, validate, TFLint, Trivy, `terraform test`), Checkov triage, plan review |
| [`azure-observability`](skills/azure-observability/SKILL.md) | skill | Diagnostic settings, log categories, alert tiers, structured logs, W3C tracing, KQL triage |
| [`azure-architect`](agents/azure-architect.md) | agent | Designs, plans, or writes the IaC for one approved change in a given worktree |
| [`azure-auditor`](agents/azure-auditor.md) | agent, read-only | Reviews a diff, design or live environment from one angle: `caf`, `security`, `network`, `observability`, `pipeline`, `data`, `live` |

## Install

Claude Code, for all projects:

```bash
git clone <repo-url> azure-iac-skills
cp -r azure-iac-skills/skills/* ~/.claude/skills/
cp azure-iac-skills/agents/*.md ~/.claude/agents/
```

For one repository, copy the same folders into `.claude/skills/` and `.claude/agents/`.
GitHub Copilot reads skills from `.github/skills/` in the repository.

## Use

Start with the entry skill:

```text
Use the azure-architecture skill: design the Azure hosting for our new internal API,
private only, no stored secrets, dev, test and prod. Then have azure-auditor review it
with the security and network angles.
```

Run the offline gate in a Terraform repository:

```bash
skills/azure-iac-quality/scripts/validate-all.sh <repo-root>
```

The gate needs `terraform`; it runs `tflint` and `trivy` when they are installed and skips
them otherwise.

## Requirements

- Terraform 1.7 or later (`terraform test` with mock providers).
- Azure CLI for live checks and Bicep.
- Optional: TFLint with the azurerm ruleset, Trivy, Checkov, terraform-docs.

## Evals

`skills/*/evals/trigger.json` lists prompts that should and should not load each skill. Use
them with any skill trigger evaluator.

## Licence

[MIT](LICENSE).
