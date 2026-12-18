# Checkov triage

Sort every finding into one of three buckets. Only the third is work.

## 1. Scanner false positives

- **Public network access checks** (for example `CKV_AZURE_59`) look for the azurerm 4.x
  argument `public_network_access_enabled = false`. Some azurerm 5.x resources use
  `public_network_access = "Disabled"`. Confirm the HCL, record as false positive.
- **Private endpoint checks** (`CKV2_AZURE_32`, `CKV2_AZURE_33`, `CKV2_AZURE_45` and similar)
  cannot see endpoints created in a separate private-endpoint or network module. Confirm the
  endpoint exists for the right subresource (`blob`, `sqlServer`, `vault`, `sites`, `account`).
- **Logging checks on classic storage logging** (`CKV2_AZURE_21`, `CKV_AZURE_33`) when
  diagnostics go to Log Analytics instead.

## 2. Accepted exceptions (write the reason down)

| Check | Typical reason |
| --- | --- |
| Customer-managed keys, infrastructure encryption (`CKV2_AZURE_1`, `CKV_AZURE_199`-`202`) | platform-managed keys accepted for the data class and tier |
| Service Bus public access (`CKV_AZURE_204`) | Standard tier has no private endpoints; local auth off, Entra RBAC only |
| App Service SCM public access (`CKV_AZURE_222`) | Microsoft-hosted build agents need it until a VNet agent exists; basic auth off |
| Zone redundancy, minimum instances (`CKV_AZURE_212`, `225`, `229`) | cost on dev/test SKUs; enforce in prod |
| App Service built-in auth (`CKV_AZURE_13`) | the app does OIDC itself |
| Storage shared key (`CKV2_AZURE_40`) | only while the two-phase move to identity is in progress, with a date |

Keep exceptions in one file (decision log or architecture doc) and reference it from the
skip comment.

## 3. Real defects (fix them)

Usual ones on a first scan: HTTP logs, detailed errors and failed request tracing off on the
web app (`CKV_AZURE_63`, `65`, `66`); VM extension operations allowed on a jump host
(`CKV_AZURE_50`); no SAS expiration policy (`CKV2_AZURE_41`); no blob soft delete
(`CKV2_AZURE_38`).

Check IDs move between Checkov releases; confirm each ID in the current Checkov policy index
before citing it.
