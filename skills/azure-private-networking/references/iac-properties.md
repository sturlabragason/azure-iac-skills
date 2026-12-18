# Terraform (azurerm) and Bicep property names

| Concern | Terraform azurerm | Bicep / ARM |
| --- | --- | --- |
| Public access off (SQL, KV, Storage, Cognitive) | `public_network_access_enabled = false` (4.x); some 5.x resources use `public_network_access = "Disabled"` | `publicNetworkAccess: 'Disabled'` |
| No anonymous blob access | `allow_nested_items_to_be_public = false` | `allowBlobPublicAccess: false` |
| PE subnet policies | `private_endpoint_network_policies = "Enabled"` | `privateEndpointNetworkPolicies: 'Enabled'` |
| Route all app egress via VNet | `vnet_route_all_enabled = true` (site_config) | `vnetRouteAllEnabled: true` |
| HTTPS only / TLS 1.2 | `https_only = true`, `minimum_tls_version = "1.2"` / `min_tls_version = "TLS1_2"` | `httpsOnly: true`, `minimumTlsVersion: 'TLS1_2'` |
| Subnet delegation | `delegation { service_delegation { name = "Microsoft.App/environments" } }` | `delegations: [{ name: 'flex', properties: { serviceName: 'Microsoft.App/environments' } }]` |
| Private endpoint + zone group | `azurerm_private_endpoint` with `private_service_connection` and `private_dns_zone_group` | `Microsoft.Network/privateEndpoints` + child `privateDnsZoneGroups` |
| Zone link | `azurerm_private_dns_zone_virtual_network_link`, `registration_enabled = false` | `Microsoft.Network/privateDnsZones/virtualNetworkLinks`, `registrationEnabled: false` |

Notes

- Check argument names against the provider version you pin; azurerm renames arguments
  between majors, and static scanners lag behind (`azure-iac-quality` has the triage).
- One reusable private-endpoint module (endpoint + zone group) keeps every endpoint the same
  shape; data resources call it rather than declaring endpoints inline.
- Bicep checks: `az bicep build --file main.bicep`, then
  `az deployment group what-if --resource-group <rg> --template-file main.bicep --parameters main.bicepparam`.
