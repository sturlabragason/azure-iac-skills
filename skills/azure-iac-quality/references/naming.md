# CAF naming

Pattern: `{abbrev}-{workload}-{env}-{region}[-{instance}]`, for example
`app-assist-p-weu-001`. Environment code one letter or short word (`d`, `t`, `p`); region a
short code (`weu`, `neu`, `sdc`). Pick one form and keep it in `locals.tf`.

| Resource | Abbreviation | Note |
| --- | --- | --- |
| Resource group | `rg` | |
| Virtual network / subnet | `vnet` / `snet` | |
| Network security group | `nsg` | |
| NAT gateway | `ng` | not `nat` |
| Public IP | `pip` | |
| Private endpoint | `pep` | not `pe` |
| Bastion | `bas` | |
| App Service plan / web app | `asp` / `app` | |
| Function app | `func` | |
| Container Apps env / app | `cae` / `ca` | |
| API Management | `apim` | |
| Front Door profile / endpoint | `afd` / `fde` | |
| Azure SQL server / database | `sql` / `sqldb` | |
| Storage account | `st` | 3-24, lowercase letters and digits only, globally unique |
| Key Vault | `kv` | 3-24 characters, globally unique |
| Service Bus namespace | `sbns` | |
| Log Analytics workspace | `log` | |
| Application Insights | `appi` | |
| Foundry resource / project | `aif` / `proj` | check the current CAF list |
| AI Search | `srch` | |
| User-assigned identity | `id` | some teams use `uami`; pick one |
| Action group | `ag` | |

Compact form for short, alphanumeric-only names: drop hyphens and shorten the workload, for
example `stassistpweu001`. Compute it in locals and assert the length with a `validation` or
`precondition`.

Source: https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-abbreviations
