# Data-plane roles for keyless access

Built-in role names and IDs. The ID is the same in every tenant; prefer the name in code and
check the ID with `az role definition list --name "<name>" --query [].name -o tsv`.

| Target | Role | ID | Use |
| --- | --- | --- | --- |
| Key Vault | Key Vault Secrets User | `4633458b-17de-408a-b874-0445c86b69e6` | read secrets (app runtime, `@Microsoft.KeyVault(...)` refs) |
| Storage (blob) | Storage Blob Data Contributor | `ba92f5b4-2d11-453d-a403-e96b0029c9fe` | read/write blobs |
| Storage (blob) | Storage Blob Data Reader | `2a2b9908-6ea1-4ae2-8e65-a410df84e7d1` | read blobs |
| Functions host storage (`AzureWebJobsStorage`) | Storage Blob Data Owner | `b7e6dc6d-f1e8-4753-8033-0f276bb0955b` | minimum for the host; add Storage Queue Data Contributor for blob triggers |
| Service Bus | Azure Service Bus Data Sender | `69a216fc-b8fb-44d8-bc22-1f3c2cd27a39` | send |
| Service Bus | Azure Service Bus Data Receiver | `4f6d3b9b-027b-4f4c-9142-0e5a2a2247e0` | receive |
| Foundry / Azure OpenAI | Cognitive Services OpenAI User | look up | model inference |
| App Service / Functions | Website Contributor | look up | deploy code from a pipeline |
| Azure SQL | none (Azure RBAC is control plane) | - | contained DB user: `CREATE USER [<uami-name>] FROM EXTERNAL PROVIDER;` then `ALTER ROLE db_datareader ADD MEMBER ...` |

Notes

- Scope each assignment to the single resource, not the resource group, unless the identity
  really needs every resource in it.
- Keep role assignments out of resource modules: one RBAC module or file per environment, so
  "who can do what" reads in one place and a reviewer sees every grant.
- Key Vault must use the RBAC permission model (`enable_rbac_authorization = true`) for these
  roles to apply.
- SQL users are created from inside the database. When the server is private, run the grant
  script from inside the network (jump host run command, or a VNet-attached build agent)
  under an Entra admin identity, idempotently (`IF NOT EXISTS`).
