---
name: azure-observability
description: "Set up or review monitoring for an Azure workload: diagnostic settings to Log Analytics, log categories, alert tiers and action groups, structured JSON logs with W3C tracing, log scrubbing, KQL triage of 5xx and function errors. Not for cost or Grafana."
---

# Azure observability

Every resource sends logs and metrics to one place, every alert has a severity and an owner,
and one request can be followed across every service by its trace ID.

## Rules

1. **Diagnostic settings on every resource**, to the environment's central Log Analytics
   workspace (resource-specific tables, not AzureDiagnostics, where offered). Build them in
   the monitoring module from a map of resource IDs, so a new resource cannot miss one.
   Azure Policy (`DeployIfNotExists`) catches the ones Terraform did not create.
2. **Log categories to enable at minimum**:

   | Service | Categories |
   | --- | --- |
   | Front Door | `FrontDoorAccessLog`, `FrontDoorHealthProbeLog`, `FrontDoorWebApplicationFirewallLog` |
   | App Service | `AppServiceHTTPLogs`, `AppServiceConsoleLogs`, `AppServiceAppLogs` |
   | Functions | `FunctionAppLogs` |
   | Azure SQL | `SQLSecurityAuditEvents`, `DatabaseWaitStatistics`, `Errors` |
   | Key Vault | `AuditEvent` |
   | APIM | `GatewayLogs`; LLM logs for AI APIs where available |
   | Foundry / Cognitive Services | `Audit`, `RequestResponse` (metadata; prompt content only by decision) |
   | Storage | `StorageRead`, `StorageWrite`, `StorageDelete` (per service) |

3. **Alert tiers**, all routed to the environment's action group:
   - **Sev 0-1 (page)**: availability test failing, database unreachable, dead-letter count
     above 0, function host crash loop, Foundry or APIM 5xx spike.
   - **Sev 2-3 (ticket)**: HTTP 5xx rate above 1%, CPU or memory above 80%, latency over the
     SLO, model throttling (429) trend, certificate or secret expiry within 30 days.
   - Each alert names its runbook entry ("what it means, what to do") in the description.
   Thresholds and operators are module variables (see `azure-iac-quality`).
4. **Structured JSON logs** with `Timestamp`, `Level`, `ServiceName`, `Environment`,
   `CorrelationId`, `TraceId`, `SpanId`. OpenTelemetry (Azure Monitor distro) in .NET and
   Python; Serilog or `logging` with a JSON formatter if not.
5. **W3C trace context** (`traceparent`, `tracestate`) propagated on every HTTP call and in
   message properties, so edge, app, functions, APIM and model calls join on one trace.
6. **Scrub before emitting**: bearer tokens, `Authorization` headers, passwords, connection
   strings, SAS tokens and personal data never reach logs. For AI workloads, logging prompt
   and completion text is a data-protection decision made explicitly, not a default.
7. **Private monitoring** when the network is private: Azure Monitor Private Link Scope
   (AMPLS) with its DNS zones (see `azure-private-networking`).

## KQL triage

```kusto
// HTTP 5xx in the last hour by route
AppServiceHTTPLogs
| where TimeGenerated > ago(1h) and ScStatus >= 500
| summarize Failures = count() by CsMethod, CsUriStem, ScStatus
| order by Failures desc

// Function errors
FunctionAppLogs
| where TimeGenerated > ago(1h) and Level in ("Error", "Critical")
| project TimeGenerated, AppName, FunctionName, Message, ExceptionDetails

// One request across services (workspace-based Application Insights)
union AppRequests, AppDependencies, AppExceptions, AppTraces
| where OperationId == "<trace-id>"
| order by TimeGenerated asc
```

## Examples

**"Add monitoring to the new environment."**
Diagnostic settings for every resource ID from the module outputs; the category table above;
action group; the Sev 0-1 alerts first; an availability test on the public health endpoint.

**"Users see errors since this morning."**
Run the 5xx query, take an `OperationId` from a failure, run the cross-service query, read
the first exception in the chain.

## Troubleshooting

- **No logs in the workspace**: the diagnostic setting exists but targets another workspace,
  or the category is not enabled; with AMPLS, the ingestion endpoints do not resolve
  privately from the source.
- **Traces do not join**: a hop drops `traceparent` (custom HTTP client, queue message
  without properties); add propagation there.
- **Alert never fires**: the metric namespace or dimension is wrong, or the threshold
  operator is inverted; test with a temporary low threshold.

## Adopted

Also apply each check listed here. Each file holds one adopted check and its credit; delete its line to switch it off.

- [logs-agents-read](adopted/logs-agents-read.md): when an AI agent queries the logs: read-only own identity, query log, untrusted text, complete retention, incident replay.
