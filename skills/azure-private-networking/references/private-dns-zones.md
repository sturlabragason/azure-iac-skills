# Private DNS zones (Azure public cloud)

Source: https://learn.microsoft.com/azure/private-link/private-endpoint-dns (check it for
services not listed here and for sovereign clouds).

| Service | Subresource (`groupId`) | Private DNS zone |
| --- | --- | --- |
| Azure SQL | `sqlServer` | `privatelink.database.windows.net` |
| Key Vault | `vault` | `privatelink.vaultcore.azure.net` |
| Storage blob | `blob` | `privatelink.blob.core.windows.net` |
| Storage queue / table / file / dfs | `queue` / `table` / `file` / `dfs` | `privatelink.<sub>.core.windows.net` |
| Service Bus (Premium) | `namespace` | `privatelink.servicebus.windows.net` |
| Event Hubs | `namespace` | `privatelink.servicebus.windows.net` |
| Foundry / Azure OpenAI (`Microsoft.CognitiveServices/accounts`) | `account` | `privatelink.cognitiveservices.azure.com`, `privatelink.openai.azure.com`, `privatelink.services.ai.azure.com` (all three) |
| AI Search | `searchService` | `privatelink.search.windows.net` |
| API Management | `Gateway` | `privatelink.azure-api.net` |
| App Service / Functions | `sites` | `privatelink.azurewebsites.net` |
| Cosmos DB (NoSQL) | `Sql` | `privatelink.documents.azure.com` |
| Container Registry | `registry` | `privatelink.azurecr.io` |
| Azure Monitor (AMPLS) | `azuremonitor` | `privatelink.monitor.azure.com`, `privatelink.oms.opinsights.azure.com`, `privatelink.ods.opinsights.azure.com`, `privatelink.agentsvc.azure-automation.net`, `privatelink.blob.core.windows.net` |

A Foundry project that uses its own Storage, Search and Cosmos DB for Agent Service state
needs those resources' zones too.
