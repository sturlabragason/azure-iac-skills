---
name: azure-zero-secret-identity
description: "Design or review keyless Azure auth: managed identities, Entra app roles, Easy Auth, APIM token validation, keyless Foundry/Azure OpenAI calls, workload identity federation, moving off keys and connection strings. Gives the auth matrix, role names and cutover order."
---

# Azure zero-secret identity

Target: no stored secret anywhere Azure supports an identity. Every hop is an Entra token
checked against a role. Least privilege, one identity per component.

Pair with `azure-private-networking` (the network half).

## Rules

1. **One user-assigned managed identity (UAMI) per component** (web, each function app, each
   worker, APIM). Shared identities hide who did what and widen the blast radius. Use
   system-assigned only when the identity should live and die with the resource.
2. **Data-plane RBAC, never keys.** Storage, Service Bus, Key Vault, SQL and Foundry all take
   Entra tokens. Role table: [references/roles.md](references/roles.md).
3. **Service-to-service over HTTP: bearer token + app role.** The callee has an app
   registration with an Application ID URI (`api://<app>`) and an app role with
   *assignment required = yes*; callers' identities get the role. The callee checks audience
   and role: App Service Easy Auth (`authsettingsV2`, unauthenticated action `Return401`,
   token store off) or APIM `validate-azure-ad-token`.
4. **Keyless AI.** Foundry / Azure OpenAI with `local_auth_enabled = false` (keys off) and the
   caller's identity holding `Cognitive Services OpenAI User` on the resource. Through APIM:
   APIM's identity holds the role and the policy gets the token for
   `https://cognitiveservices.azure.com` (snippet below).
5. **User sign-in without a client secret.** The app registration gets a federated credential
   whose subject is the web app's UAMI (audience `api://AzureADTokenExchange`), so the app
   proves itself with a token from its managed identity. The registration shows 0 secrets.
6. **Pipelines: workload identity federation (OIDC) service connections**, one per
   environment. No long-lived client secrets; prod credentials never reach lower
   environments. Grant the deploy identity the narrowest deploy role (for example
   `Website Contributor` on the apps it deploys, not Contributor on the subscription).
7. **Mailbox access is scoped in Exchange, not in Entra.** Graph `Mail.*` application
   permissions granted in Entra cover every mailbox in the tenant. Use Exchange Online RBAC for
   Applications with a management scope so the identity reaches only its mailbox, and verify
   with `Test-ServicePrincipalAuthorization` (other mailboxes return `InScope = False`).
8. **Directory reads**: Graph application roles (`User.Read.All`, `GroupMember.Read.All`) on
   the identity's service principal, granted by a tenant admin. List all admin grants up front
   (app registrations, app role assignments, Graph roles, Exchange scopes, resource provider
   registrations such as `Microsoft.App` and `Microsoft.CognitiveServices`); they are the
   slow, external part of any rollout.

## Method: the auth matrix

Before any Terraform or Bicep, write one row per hop. It is the design, the review checklist
and the admin-request list in one.

| Source | Target | Mechanism | Secret stored | Role / audience | Notes |
| --- | --- | --- | --- | --- | --- |
| User | Web app | OIDC, federated credential to web UAMI | None | app registration | 0 client secrets |
| Web UAMI | SQL | Entra token, contained DB user | None | db roles | `Authentication=ActiveDirectoryMsi` |
| Web UAMI | Blob | Azure RBAC | None | Storage Blob Data Contributor | shared key off |
| Web UAMI | AI function | Bearer for `api://<ai-app>` | None | app role `AI.Invoke` | Easy Auth 401 |
| Client app | APIM | Bearer for `api://<gateway>` | None | app role | `validate-azure-ad-token` |
| APIM UAMI | Foundry | Managed identity token | None | Cognitive Services OpenAI User | keys off |
| Pipeline | App | WIF service connection | None | Website Contributor | per environment |

Any row whose "Secret stored" is not `None` is either a gap with an owner and a date, or a
documented exception with its reason (for example a service tier without Entra support).

## Cutover order: two phases

Turning keys off before the code uses identities is an outage. Always:

1. **Phase 1**: grant the identity its role and wire the identity settings (client ID,
   endpoint, `__credential = managedidentity`, `__fullyQualifiedNamespace`) next to the old
   secret.
2. **Deploy the code** that uses `ManagedIdentityCredential` / `DefaultAzureCredential`, and
   prove it live (logs show token auth, not key auth).
3. **Phase 2**: disable the key path (`shared_access_key_enabled = false`,
   `local_auth_enabled = false`), delete the secret from settings and Key Vault, and remove
   roles that only existed to write secrets (Key Vault Secrets Officer on build or jump hosts).

While Key Vault references remain, refresh App Service references after a rotation:
`POST {site-id}/config/configreferences/appsettings/refresh`.

Keyless connection strings and settings:
[references/keyless-config.md](references/keyless-config.md).

## APIM in front of Foundry

```xml
<inbound>
  <base />
  <validate-azure-ad-token tenant-id="{{tenant-id}}" header-name="Authorization"
      failed-validation-httpcode="401">
    <audiences><audience>api://{{gateway-app}}</audience></audiences>
    <required-claims>
      <claim name="roles" match="any"><value>AI.Invoke</value></claim>
    </required-claims>
  </validate-azure-ad-token>
  <authentication-managed-identity resource="https://cognitiveservices.azure.com"
      client-id="{{apim-uami-client-id}}" output-token-variable-name="aoai-token" />
  <set-header name="Authorization" exists-action="override">
    <value>@("Bearer " + (string)context.Variables["aoai-token"])</value>
  </set-header>
</inbound>
```

Use `validate-azure-ad-token` for Entra tokens and `validate-jwt` only for other identity
providers. A backend resource with managed identity credentials does the token step for you
(importing an API from Foundry sets it up). A subscription key alone is a shared secret: fine
as a temporary step, not the target.

## Proof battery (before sign-off)

Run each and record the evidence. Table form:
[references/proof-battery.md](references/proof-battery.md).

- Sign-in works and the app registration has **0 client secrets**.
- An unauthenticated call to each protected API returns **401**; a caller without the app role
  is refused; the intended caller succeeds.
- Data paths round-trip with keys **disabled** (blob upload/download, message send/receive,
  SQL query, model call with `local_auth_enabled = false`).
- Scoped mailbox: other mailboxes are out of scope.
- Secret scan: app settings, Key Vault and the repo hold no passwords, SAS tokens, account
  keys or client secrets.

## Examples

**"Design auth for an AI assistant: web front end, APIM, Foundry Agent Service."**
Write the auth matrix (user to front end; front end to APIM with an app role; APIM UAMI to
Foundry with OpenAI User; agent tools to their data stores with data-plane roles), list the
admin grants, flag each non-`None` row, and use the proof battery as acceptance criteria.

**"Move our functions off the storage connection string."**
Phase 1: grant Storage Blob Data Owner (plus Storage Queue Data Contributor for blob
triggers) and set `AzureWebJobsStorage__accountName` and
`__credential`; deploy; prove; Phase 2: `shared_access_key_enabled = false`, delete the old
setting.

## Sources

- Authenticate and authorize access to AI APIs in APIM:
  https://learn.microsoft.com/azure/api-management/api-management-authenticate-authorize-ai-apis
- `authentication-managed-identity` policy:
  https://learn.microsoft.com/azure/api-management/authentication-managed-identity-policy

## Troubleshooting

- **403 right after a role assignment**: RBAC propagation takes minutes; retry before changing
  anything. Check the scope (resource vs resource group) and that the code uses the UAMI, not
  the system identity (`AZURE_CLIENT_ID` / `client_id` set).
- **Easy Auth 401 for a valid caller**: the token audience must match an allowed audience
  exactly (`api://x` vs the client ID GUID), and the caller must request `api://x/.default`.
- **Function host fails after shared key off**: triggers and the deployment package path may
  still use the key; move `AzureWebJobsStorage` to identity first, then turn the key off.
- **Model call 401 with keys off**: the SDK still sends `api-key`; switch to a token
  credential with the `https://cognitiveservices.azure.com/.default` scope.
