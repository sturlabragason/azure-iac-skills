# <Workload> <environment> master execution runbook

**Status (<YYYY-MM-DD>, checked against live Azure and the pipeline):** Done: 1–3. In progress: 4.
Merged, not applied: none. Open: 5–6.
**Target:** `<resource-group>` in `<region>`, environment `<env>`.
**Standard:** zero stored secrets, managed identity RBAC, workload identity federation.

## Execution table

| Step | What | Repo / branch | Depends on | Verification (proves it live) | Status |
| --- | --- | --- | --- | --- | --- |
| **1** | Log Analytics and Application Insights, diagnostic settings | `<iac-repo>` / `feat/step-1-monitoring` | none | `az monitor diagnostic-settings list --resource <id>` shows the workspace | ✅ Done: [PR 101](<pr-url>), dev [build 501](<build-url>) |
| **2** | User-assigned identities per component | `<iac-repo>` / `feat/step-2-identities` | 1 | `az identity list -g <rg> -o table` lists one per component | ✅ Done: [PR 102](<pr-url>), dev [build 502](<build-url>) |
| **3** | Key Vault private endpoint and DNS zone | `<iac-repo>` / `feat/step-3-kv-pe` | 2 | `nslookup <kv>.vault.azure.net` from the jump host returns a private IP | ✅ Done: [PR 103](<pr-url>), dev [build 503](<build-url>) |
| **4** | Storage data-plane RBAC, phase 1 (keys still on) | `<iac-repo>` / `feat/step-4-storage-rbac` | 2 | app logs show token auth to blob | 🔄 In progress: [PR 104](<pr-url>) |
| **5** | Storage shared key off, phase 2 | `<iac-repo>` / `feat/step-5-storage-keys-off` | 4 + app PR A1 | `az storage account show --query allowSharedKeyAccess` is `false`; upload round-trip works | ⬜ Open |
| **6** | Sign-in app registration with federated credential | tenant admin request E1 | 2 | registration shows 0 client secrets; sign-in works | ⬜ Open |

## Tracker

- **Step 3:** ✅ Key Vault reachable only over the private endpoint; public access off; proof:
  private IP from the jump host, 403 from outside. [PR 103](<pr-url>), dev [build 503](<build-url>).
- **Step 4:** 🔄 PR open; plan delta 3 to add, 0 to destroy.

## Other lanes

| ID | Lane | What | Blocks |
| --- | --- | --- | --- |
| A1 | App repo | Use `DefaultAzureCredential` for blob access | 5 |
| E1 | Tenant admin | Register the sign-in app (Application Administrator) | 6 |

Status words and the evidence each needs: `azure-architecture/references/docs-truth.md`.
