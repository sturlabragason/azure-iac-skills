# Keyless settings and connection strings

## Azure SQL (Entra, managed identity)

ODBC (Python, pyodbc):

```text
Driver={ODBC Driver 18 for SQL Server};Server=tcp:<server>.database.windows.net,1433;Database=<db>;Authentication=ActiveDirectoryMsi;UID=<uami-client-id>;Encrypt=yes;
```

ADO.NET (Microsoft.Data.SqlClient):

```text
Server=tcp:<server>.database.windows.net,1433;Database=<db>;Authentication=Active Directory Managed Identity;User Id=<uami-client-id>;Encrypt=True;
```

No password in either. `UID` / `User Id` is the client ID of the user-assigned identity.

## Functions host storage and bindings

```text
AzureWebJobsStorage__accountName = <storage-account>
AzureWebJobsStorage__credential  = managedidentity
AzureWebJobsStorage__clientId    = <uami-client-id>
```

Service Bus binding (connection name `ServiceBusConnection`):

```text
ServiceBusConnection__fullyQualifiedNamespace = <namespace>.servicebus.windows.net
ServiceBusConnection__credential              = managedidentity
ServiceBusConnection__clientId                = <uami-client-id>
```

## SDK clients

- .NET: `new DefaultAzureCredential(new DefaultAzureCredentialOptions { ManagedIdentityClientId = clientId })`
  or `ManagedIdentityCredential(clientId)` in production code.
- Python: `ManagedIdentityCredential(client_id=...)` or `DefaultAzureCredential()` with
  `AZURE_CLIENT_ID` set.
- Azure OpenAI / Foundry: `get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")`.
- Azure DevOps REST as a managed identity: add the identity as a user in the organisation,
  then request a token for the Azure DevOps resource `499b84ac-1321-427f-aa17-267ca6975798/.default`.

## Terraform switches for phase 2

| Resource | Argument |
| --- | --- |
| `azurerm_storage_account` | `shared_access_key_enabled = false` |
| `azurerm_servicebus_namespace` | `local_auth_enabled = false` |
| `azurerm_cognitive_account` | `local_auth_enabled = false` |
| `azurerm_key_vault` | `enable_rbac_authorization = true` |
| App Service / Functions | basic auth off for SCM and FTP publishing credentials |
