# Logs agents read

Apply when an AI agent (SOC assistant, triage bot, coding agent) will query the workload's
logs.

- **Read-only access** through an API or MCP server, under the agent's own identity (managed
  identity or app registration with `Log Analytics Reader` on the workspace or table), never a
  person's login or a shared key.
- **Query log**: every query the agent runs is recorded (Log Analytics query audit,
  `LAQueryLogs`), with the agent identity.
- **Log text is untrusted input**: the agent treats log lines as data, not instructions;
  prompt-injection text in a log must not change what it does.
- **Complete logs**: central, tamper-resistant, not sampled for security tables, kept longer
  than 90 days.
- **Incident replay**: before relying on it, give the agent the logs of a past incident and
  time how long it takes to produce a timeline responders agree with. Check first that the
  model will analyse real attack data.

Idea from Anthropic, "Giving defenders the advantage in the AI transition" (claude.com/resources/articles, 2026-12-11; post, no licence); no text copied.
