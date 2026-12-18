# Zero-secrets proof battery

Run before sign-off of an environment. Record the command or screenshot reference per row.

| Check | Step | Expected proof |
| --- | --- | --- |
| Sign-in | Sign in through the public host; open the app registration. | Lands in the app; sign-in log shows success; registration has 0 client secrets. |
| Protected APIs | Unauthenticated POST to each function / API; call without the app role; call from the intended caller. | 401; 401 or 403; success. |
| Storage | Upload then download a file with shared key disabled. | Round-trip works; `az storage account show --query allowSharedKeyAccess` is `false`. |
| Messaging | Send and receive with local auth disabled. | Works; namespace shows `disableLocalAuth: true`. |
| SQL | App reads and writes; no password in any connection string. | Queries succeed under the identity. |
| AI model | Call the model through the app or APIM. | Response returns; Foundry resource shows `disableLocalAuth: true`. |
| Mail (if used) | Send and receive through the scoped mailbox; `Test-ServicePrincipalAuthorization` on another mailbox. | Mail flows once (no duplicates); other mailbox `InScope = False`. |
| Pipeline | Deploy from the pipeline. | Service connection type is workload identity federation; no secret on it. |
| Secret scan | `az webapp config appsettings list`, `az functionapp config appsettings list`, `az keyvault secret list`, repo grep for `AccountKey=`, `SharedAccessSignature`, `Password=`, `client_secret`. | Nothing found, or each hit is a listed exception. |

When moving an inbound mailbox from an old system to a new one, remove the mailbox setting
from the old app and add it to the new one in the same window, so each mail creates exactly
one item.
