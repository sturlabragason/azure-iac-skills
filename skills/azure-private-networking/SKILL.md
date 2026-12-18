---
name: azure-private-networking
description: "Design or review private networking for an Azure workload: VNet/subnet layout, private endpoints and private DNS zones, App Service/Functions VNet integration, NAT Gateway egress, APIM network modes, Front Door Private Link. Gives the subnet plan and zone table."
---

# Azure private networking

Target: the data plane has no public endpoint. Apps reach data over private endpoints, egress
leaves through a known IP, and the only public entry is a WAF-fronted edge.

Pair with `azure-zero-secret-identity` (who may call).

## Subnet plan

One subnet per role. Delegations are exclusive, so never mix hosting types in one subnet.

| Subnet | Delegation | For |
| --- | --- | --- |
| `snet-web` | `Microsoft.Web/serverFarms` | App Service regional VNet integration (outbound) |
| `snet-func` | `Microsoft.App/environments` | Functions **Flex Consumption** (not `Microsoft.Web/serverFarms`; register the `Microsoft.App` provider) |
| `snet-pep` | none | private endpoints; set private endpoint network policies on so NSGs and UDRs apply |
| `snet-apim` | per APIM tier (below) | APIM injection or integration |
| `snet-agents` | `Microsoft.App/environments` | Foundry Agent Service with your own VNet (check current docs for the exact delegation) |
| `AzureBastionSubnet` | none | Bastion, if humans need a jump host |

Size for growth: Flex Consumption and Container Apps scale out into the subnet's addresses.

## Rules

1. **Public network access off** on every data resource, then a private endpoint in
   `snet-pep` with a `privateDnsZoneGroup` linking the right zone. Storage also gets
   `allowBlobPublicAccess = false`.
2. **One private DNS zone per endpoint suffix, linked to every VNet that resolves it**,
   registration off. Hub-and-spoke: zones live in the hub (or are policy-managed) and DNS
   resolution goes through the hub resolver; do not create duplicate zones per spoke.
   Zone table: [references/private-dns-zones.md](references/private-dns-zones.md).
3. **Foundry / Azure OpenAI** needs all three zones it can expose
   (`privatelink.cognitiveservices.azure.com`, `privatelink.openai.azure.com`,
   `privatelink.services.ai.azure.com`). Missing one gives "works in the portal, fails from
   the app".
4. **App outbound through the VNet**: `vnetRouteAllEnabled` / `vnet_route_all_enabled = true`
   on App Service and Functions, or private endpoints resolve but traffic still leaves
   publicly.
5. **Predictable egress**: NAT Gateway with a static public IP on `snet-web` and `snet-func`
   when partners must allow-list you.
6. **Service tiers that cannot go private**: Service Bus **Standard** has no private or
   service endpoints (Premium does), but it does take IP firewall rules. If Standard stays,
   allow-list the NAT IP, disable local auth and document the exception. Check every PaaS SKU
   before promising "fully private".
7. **Inbound edge**: Front Door with WAF. Dev/test can run Standard with custom rules; prod
   wants **Premium** for managed rule sets and Private Link to the origin, then the origin's
   public access is off.
8. **Build agents**: once SCM / Kudu, SQL or Key Vault are private, Microsoft-hosted agents
   cannot reach them. Use a VNet-attached agent pool (managed DevOps pools or self-hosted), or
   run data-plane steps (SQL grants, secret seeding) from inside the network. Until then,
   document public SCM as an exception with basic auth off.
9. **Function-to-function calls** inside the VNet: private endpoints on the callee, or
   access restrictions that allow the caller's subnet (`Microsoft.Web` service endpoint) or
   the NAT IP. Pick one and write down why.

## APIM network modes

| Tier | Inbound private | Outbound to private backends |
| --- | --- | --- |
| Developer / Premium (classic) | VNet injection, internal mode | injection |
| Standard v2 | inbound private endpoint | VNet integration |
| Premium v2 | VNet injection, or private endpoint | injection or integration |

For an AI gateway in front of a private Foundry resource: APIM must reach the Foundry
private endpoint (injection or integration into a VNet that resolves the Foundry zones), and
clients reach APIM privately (internal mode or private endpoint, zone
`privatelink.azure-api.net`). Injection settings are fixed at create time on some tiers;
decide before the first deploy.

## Method

1. Draw the flows: client to edge to app to data, app to AI, pipeline to app, admin to data.
2. For each target, note: private endpoint yes/no, zone, subnet, which identity calls it
   (`azure-zero-secret-identity` auth matrix).
3. Mark every public path that remains as an exception with reason, owner and date.
4. Validate DNS from where the caller runs, not from your laptop:
   `nslookup <name>.privatelink...` from an app console or jump host must return a private IP.

Property names in Terraform and Bicep:
[references/iac-properties.md](references/iac-properties.md).

## Examples

**"Lock down an AI assistant: web app, APIM, Foundry Agent Service, AI Search, Storage."**
Subnet plan with web, functions, agents, APIM and PE subnets; private endpoints for Foundry
(3 zones), Search, Storage, Key Vault; APIM mode chosen per tier; Front Door Premium in
front; list the exceptions (for example public SCM until a VNet agent exists).

**"The app gets a public IP when resolving the SQL server."**
The VNet running the app is not linked to `privatelink.database.windows.net`, or
`vnetRouteAllEnabled` is off, or a custom DNS server does not forward to Azure DNS
(168.63.129.16). Check in that order from the app's console.

## Sources

- Private endpoint DNS zone values:
  https://learn.microsoft.com/azure/private-link/private-endpoint-dns
- APIM virtual network concepts:
  https://learn.microsoft.com/azure/api-management/virtual-network-concepts

## Troubleshooting

- **Portal works, app fails**: the portal resolves publicly from your network; the app is in
  the VNet. Test from inside.
- **Flex Consumption deploy fails on the subnet**: wrong delegation
  (`Microsoft.Web/serverFarms` instead of `Microsoft.App/environments`) or the
  `Microsoft.App` provider is not registered on the subscription.
- **Changing a delegation or address space wants to replace the subnet**: everything in it
  is recreated. Plan a new subnet and migrate instead.
- **Checkov flags missing private endpoints**: scanners cannot follow endpoints built in a
  separate module; confirm by reading the network module (see `azure-iac-quality`).
