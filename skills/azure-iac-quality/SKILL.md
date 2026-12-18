---
name: azure-iac-quality
description: "Write, refactor, validate or review Azure Terraform or Bicep before commit, PR or apply: module layout, the offline gate (fmt, validate, TFLint, Trivy, terraform test with mocks), Checkov triage, and reading a plan or what-if for destroy/replace risk."
---

# Azure IaC quality

A repeatable quality bar for Azure infrastructure code that needs no cloud credentials until
the plan, and a short checklist for deciding whether a plan is safe to apply.

Pair with `azure-private-networking` and `azure-zero-secret-identity` for what the code should
build. For generic Terraform style, the HashiCorp `terraform-style-guide` and
`terraform-test` skills, if installed, go deeper.

## Layout rules

1. **Domain area modules**: one module per cohesive area (network, data, apps, edge,
   monitoring, alerts, rbac, a shared private-endpoint module). Not one omnibus module, and no
   pass-through wrappers around a single resource.
2. **Thin environment roots** (`environment/<env>/<region>/`): providers, backend and module
   calls only. `main.tf` is the inventory; logic lives in `locals.tf`; values live in
   `terraform.tfvars`, the only file that should differ between environments. Check that the
   rest are identical across environments (`md5sum environment/*/*/variables.tf`).
3. **Locals-first**: names, tags and composite objects are derived once in `locals.tf`;
   resources read `local.names.*` and `local.tags`.
4. **Parameterise, don't hardcode** operators, thresholds, SKUs and action types; typed
   variables with descriptions, defaults and `validation` blocks.
5. **RBAC in its own module**, never inside resource modules, so every grant is reviewable in
   one place.
6. **No secrets in code or tfvars**; provider auth comes from `ARM_*` / OIDC environment, the
   backend config is not hardcoded.
7. **CAF naming**: `{abbrev}-{workload}-{env}-{region}[-{instance}]`, compact form without
   hyphens for 24-character, alphanumeric-only names (storage, often Key Vault). Abbreviations
   and the traps: [references/naming.md](references/naming.md). Names the application code
   depends on (setting keys, container names, data-protection names) are listed and never
   renamed: a rename is a replace.

Examples of the patterns: [references/module-patterns.md](references/module-patterns.md).

## Offline gate (run before every commit and PR)

```bash
scripts/validate-all.sh <repo-root>
```

It runs, and stops on the first failure:

| Step | Command | Pass |
| --- | --- | --- |
| 1 | `terraform fmt -check -recursive .` | exit 0 |
| 2 | `terraform init -backend=false -input=false && terraform validate` in every dir with `.tf` | valid everywhere |
| 3 | `tflint --init && tflint --recursive` (azurerm ruleset) | no issues (warnings fail too) |
| 4 | `trivy config --severity MEDIUM,HIGH,CRITICAL .` | 0 findings, or each in `.trivyignore` with a reason |
| 5 | `terraform test` (mock providers, `*.tftest.hcl`) | all assertions pass |

Bicep: `az bicep build --file main.bicep` (lint and compile), then
`az deployment group what-if` with the parameter file once credentials exist.

Checkov in the pipeline: triage with
[references/checkov-triage.md](references/checkov-triage.md) to split scanner false positives
and accepted exceptions from real defects. An accepted exception is written down with its
reason, not just suppressed.

## Is this plan safe?

| Symbol | Meaning | Worry |
| --- | --- | --- |
| `+` create | new resource | normal |
| `~` update in place | changed, no recreate | read what changed |
| `-/+` replace | destroy and recreate | high: downtime, data loss |
| `-` destroy | deleted | high |
| `<=` read | data source | none |

Checklist:

1. Right environment and state (working dir, pipeline target)?
2. Bottom line: is `to destroy` what you expected (usually 0)?
3. Any replace or destroy? Read the `# forces replacement` attribute. A database, storage
   account, Key Vault, VNet or subnet replace is a stop until understood.
4. Do the `~` changes match the PR's intent and nothing else? Unexpected ones are drift
   (someone edited the portal) or a provider upgrade.
5. Shared files changed identically across environments?
6. No secrets in the diff or tfvars.

A large destroy count is usually a wrong variable, wrong environment or a changed `for_each`
key, not an intended delete. Prod data resources should carry delete locks. Apply exactly the
saved, reviewed plan file; never two applies against one state at once.

## Examples

**"Validate my Terraform before I open the PR."**
Run `scripts/validate-all.sh .`, fix in order, rerun; paste the gate table with results in
the PR description; triage any Checkov output with the reference.

**"Review this module refactor."**
Check layout rules 1-7, then ask for the plan: renamed resources should come with `moved`
blocks so the plan shows 0 to destroy.

## Troubleshooting

- **`terraform validate` fails only in one environment**: the shared files differ between
  environments; diff them.
- **Checkov flags something the code clearly sets**: scanner rules lag provider majors
  (argument renamed) or cannot follow values across modules; confirm in HCL, record as false
  positive.
- **`terraform test` needs credentials**: a provider is not mocked (`mock_provider` block
  missing) or a data source reads live state; mock it or override it.
- **Plan wants to replace after a rename**: add a `moved { from = ... to = ... }` block.
