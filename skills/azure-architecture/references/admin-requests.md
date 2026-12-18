# Admin requests: what you need from people with rights you don't have

Zero-secret designs push work to tenant admins: app registrations, Graph application roles,
Exchange application RBAC, resource provider registration, DevOps org membership. These requests
block later phases, so they go out on day 1 and are written so the admin can act without a
meeting. One runbook per project holds them all.

## The runbook, in this order

1. **Scope** (three lines): what is being deployed, the zero-secret standard it follows, and that
   the requests carry no client secrets or certificates.
2. **Requests matrix**, one row per request:

   | ID | Domain | Role the admin needs | Action | What it blocks |
   | --- | --- | --- | --- | --- |
   | E1 | Entra ID | Application Administrator | Register the sign-in app, redirect URIs, federated credential for the web identity | Web sign-in; the `sso_client_id` input |
   | E2 | Entra ID | Privileged Role Administrator | Grant Graph application roles to the web identity's service principal | Directory sync |
   | X1 | Exchange Online | Exchange Administrator | Application RBAC scoped to one mailbox | Inbound mail |
   | S1 | Subscription | Contributor | Register resource providers, check regional quota | Provisioning |

   Name the least role that can do it (Application Administrator, not Global Administrator).
3. **AS-IS / TO-BE / DELTA** for identity: which secrets exist today, the keyless target, and the
   exact artefacts that bridge them.
4. **Ticket text, copy-paste ready**, one per admin team: subject with the request IDs, the
   target tenant, what to do in plain words, what to send back, and a pointer to the playbook.
   No internal file names, agent names or build numbers; only things the admin can open.
5. **Playbook per request**, self-contained: role required, the zero-secret constraint, then a
   `set -euo pipefail` script (Azure CLI, Graph REST or PowerShell) with every input as a
   variable at the top, idempotent where the API allows (`show` before `create`).
6. **Verification per request**: a command whose output proves it worked, plus a boundary check
   that proves it is not too wide (Exchange: `Test-ServicePrincipalAuthorization` returns
   InScope True for the target mailbox and False for any other).
7. **Handoff contract**: the values each request returns (app ID, object ID, app role ID, scope
   URI), the variable or tfvars key that consumes it, and where the admin sends it. IDs are not
   secrets, but never ask for a client secret.

## Rules

- Prefer a declarative path: a small standalone Terraform root (azuread provider) the admin runs
  with their own `az login` beats a script, and a script beats portal clicks. Offer both.
- Managed identity principals that the requests reference are provisioned first, and their
  client and principal IDs are listed in a table at the top of the playbooks.
- Graph IDs: use the well-known Microsoft Graph app ID `00000003-0000-0000-c000-000000000000`
  and look up permission IDs live (`az ad sp show --id 00000003-0000-0000-c000-000000000000
  --query "appRoles[?value=='User.Read.All'].id"`), never from memory.
- Federated credentials for a managed identity to act as an app registration: issuer
  `https://login.microsoftonline.com/<tenant>/v2.0`, subject the identity's principal ID,
  audience `api://AzureADTokenExchange`.
- App roles that gate a service set `appRoleAssignmentRequired = true` and assign the role to
  each calling identity explicitly.
- Track each request in the runbook with the status words from
  [docs-truth.md](docs-truth.md); a request is ✅ only when its verification command has run
  with output.
- Messages to admins hedge what they cannot check ("I believe ..."), suggest rather than decide
  anything they own, and log the sent text next to the draft.
