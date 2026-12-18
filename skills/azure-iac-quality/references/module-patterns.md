# Module patterns

## Area modules

```text
module/
├── network/           # VNet, subnets, NSGs, route tables, NAT gateway, DNS zones, Bastion
├── data/              # SQL, Storage, Key Vault, Service Bus
├── apps/              # App Service plan, web app, function apps, settings
├── edge/              # Front Door, WAF policy, routes, origins, custom domains
├── ai/                # Foundry resource, projects, deployments, AI Search
├── monitoring/        # Log Analytics, Application Insights, diagnostic settings
├── alerts/            # action groups, metric, log and activity log alerts
├── private_endpoint/  # one endpoint + DNS zone group, called by every data module
└── rbac/              # every role assignment
environment/
└── <env>/<region>/    # backend.tf, providers.tf, main.tf, locals.tf, variables.tf, terraform.tfvars
```

## Parameterised alert operator

```hcl
variable "cpu_alert_operator" {
  type        = string
  description = "Comparison operator for the CPU metric alert"
  default     = "GreaterThan"
  validation {
    condition     = contains(["Equals", "NotEquals", "GreaterThan", "GreaterThanOrEqual", "LessThan", "LessThanOrEqual"], var.cpu_alert_operator)
    error_message = "Invalid metric alert operator."
  }
}
```

## Locals-first naming and tags

```hcl
locals {
  suffix         = "${var.workload}-${var.environment}-${var.region_code}"
  compact_suffix = replace(local.suffix, "-", "")

  names = {
    app = "app-${local.suffix}"
    kv  = substr("kv${local.compact_suffix}", 0, 24)
    st  = substr("st${local.compact_suffix}", 0, 24)
  }

  tags = merge(var.tags, {
    Environment = var.environment
    ManagedBy   = "Terraform"
    Workload    = var.workload
  })
}
```

## Thin root

```hcl
module "network" {
  source = "../../../module/network"
  config = local.network
  tags   = local.tags
}
```

Each module takes one typed `config` object built in the root's `locals.tf`, so adding a
setting touches the module's variable type, the locals and the tfvars, and nothing else.
