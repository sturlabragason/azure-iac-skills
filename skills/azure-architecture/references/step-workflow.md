# Step workflow: review, plan, build, ship

One change (a runbook step, a backlog item, an ad-hoc infra change) from review to proven live.
Three phases, each with a user gate. Post one line per phase while background work runs.

**Own worktree, always.** Other sessions may share the main checkout and switch its branch at
any time; uncommitted edits travel with it. Never edit, stage, commit or switch branches in the
main checkout or in a worktree you did not create.

## Plan (several changes, several repos)

Before phase A of the first change, when the work spans repos or has gated dependencies:

1. Build a dependency graph of the tasks across IaC, app code, functions, integrations and tenant
   administration.
2. Split it into a **day-1 parallel track** (no external blockers) and **gated tasks** (need a
   prior deploy, a schema migration, a client ID from a tenant admin, a DNS record).
3. Write each phase with: focus, entry criteria, owning agent, and shell commands whose exit
   code proves it done. "Looks done" is not a criterion.
4. Name the intermediate deployment milestones: what is deployed at each, which check proves
   it, and who gets the failure output.
5. Execute phase by phase. On a failed check, diagnose (see Progressive verification) and hand
   the error back to the writer; never mark a phase done on a claim.

## Phase A: review and plan (read-only)

1. **Sync.** `git fetch origin main`; report the head commit. Read main with
   `git show origin/main:<path>` and `git grep <pattern> origin/main`, not from working files of
   a checkout someone else may have switched.
2. **Read the request** and every item it depends on or mentions, plus later items that touch
   the same resources.
3. **Verify every claim**, each ✅ / ⚠️ UNCONFIRMED / ❌ with evidence, in a table:
   - **Code:** read the files named and trace the real flow end to end (app settings, VNet
     routing, module wiring, shared modules). Look for an existing module or pattern to reuse.
   - **Live:** `az ... show/list` in the target resource group. A written plan can be stale;
     the live resource is the truth.
   - **Microsoft Learn:** fetch the cited page and quote it. If Learn is silent, say UNCONFIRMED.
   - **Provider schema:** check every new argument against the locked provider version. In a
     scratch dir with the same `required_providers` and lock file, run
     `terraform providers schema -json`. Major versions rename arguments.
   - **Consumers:** grep the app repos that use the resource for anything the change can break
     (browser SDKs, connection strings, hostnames).
   - **Verification commands:** check they would actually prove the claim (right host, right
     scope, right table).
   - **Baseline before change:** for every live check you will run after the apply, record the
     value now (hourly counts over 72h, metric values, DNS answers). Also find a fixed-schedule
     signal (a timer function) and a probe you control (a request from inside the VNet, with
     HTTP code and remote IP). "No data after apply" means nothing without a known-good rate.
     - KQL: `az monitor app-insights query` defaults to a 1h offset; pass `--offset 72h`.
       `last`, `after` and similar are reserved words; name columns `lastSeen`.
   - **Probe the data plane, not just ARM.** ARM can show Succeeded/Approved while the service
     still rejects traffic (for example a private link scope linked before its private endpoint
     exists returns 403 until the link is re-created).
4. **Find what the request missed:** shared modules that need a change, ordering or apply-time
   gaps, sibling items affected (note them in their rows), subnet and IP budget, and the docs
   impact scan ([docs-truth.md](docs-truth.md) section 3).
5. **Ask only real choices** (recommended option first): one PR or two, the fallback if an
   UNCONFIRMED claim fails live. Default the rest and say so.
6. **Write the plan:** context; claim table; missed items; decisions; implementation (files,
   reused modules); docs impact; verification (local, then live). Nothing is written to the
   repo before the user approves it.

## Phase B: build

1. **Worktree and branch.** `git fetch origin main && git worktree add -b <branch> ../<repo>-<id> origin/main`.
   If the path exists or the branch is checked out elsewhere, pick a new suffix. If an earlier
   change is applied in dev but not merged, branch from it, or this apply reverts it. Stage only
   your own files (`git add <paths>`, never `git add -A`).
2. **Implement.** One writer per repo at a time. Small change: inline. Otherwise dispatch
   `azure-architect` with the worktree path, the request, the base commit, the approved plan and
   the rules below; it commits locally and does not push. Don't edit the worktree while it runs.
   - Locals first; no role assignments inside resource modules (keep RBAC in one place).
   - Environment roots byte-identical except tfvars, backend and README.
   - A test assert for every security setting.
   - Module READMEs updated; regenerate `BEGIN_TF_DOCS` blocks with `terraform-docs`.
3. **Local proof** (raw output, all green before review): the offline gate from
   `azure-iac-quality` (fmt, validate in every env root, tests, linters), plus
   `md5sum environment/*/<region>/{locals,main,outputs,variables}.tf`. Plan tests that count
   resources need the new count in every environment.
4. **Audit in parallel, read-only.** Dispatch `azure-auditor` with only the diff location and
   the criteria, one angle per run:

   | The change touches | Angle |
   | --- | --- |
   | Always | `caf` (naming, Learn guidance, repo invariants, what could break) |
   | Network, identity, secrets | `security`, `network` |
   | Alerts, diagnostics, logs | `observability` |
   | Pipelines, service connections | `pipeline` |
   | SQL grants, migrations | `data` |

   Ask for `[AS-IS]`/`[TO-BE]`/`[DELTA]`, findings with file:line, and a verdict. Fix every
   finding or answer it with evidence.
5. **Docs pass** in the same worktree, by `azure-docs-keeper` after the writer hands back: [docs-truth.md](docs-truth.md) section 4. Diagrams that
   show topology (subnets, private endpoints, DNS zones, compute counts, ingress and egress)
   change with the code; look at every rendered image before committing.

## Phase C: ship

Steps 2 to 4 can be handed to `azure-release-operator`; the done line in step 5 to
`azure-docs-keeper`.


1. **Gate: show the commit message and PR text.** Plain language, under 4000 characters: what
   changed, what to expect during apply, post-apply checks, local checks, and a **Docs** list
   (each doc updated, and each checked with no change). On approval, commit, check that
   `git log --oneline origin/main..HEAD` shows only this change, push, open the PR.
2. **The user queues the apply.** Check that the apply pipeline has no active run first. State
   the expected plan delta, recounted resource by resource.
3. **Plan check before the user approves the gate.** Wait (bounded, in the background) for the
   plan task, pull its log, strip ANSI codes, extract the `# ... will be` lines and `Plan:`.
   Compare with the previous apply's plan extracted the same way; list the recurring noise
   (helpers replaced every apply, in-place updates of computed settings). Report this change's
   delta with the arithmetic, confirm nothing real is destroyed, give go or no-go.
4. **Live proof after apply.** Confirm the build result and the `Apply complete!` line (it can
   show fewer changes than the plan; say so). Run every verification check against the
   environment with raw output; exclude keys. Checks inside the VNet go through a jump host
   (`az vm run-command invoke ... --command-id RunShellScript`) or a probe you control.
   Telemetry lags 2 to 5 minutes: wait bounded (about 15 minutes), never with a foreground
   sleep. No data by then: investigate before anything merges. A check blocked by an unrelated
   pre-existing problem moves to the item that owns that problem, and you say so.
5. **Done line before the merge.** Push the status line with PR and build links to the same PR
   as soon as the build ID exists. Tell the user not to merge before that commit is pushed: a
   squash merge drops later pushes. If the apply or proof fails, push a commit that reverts the
   line. After the merge, `git diff <branch head> origin/main`; anything missing goes into the
   next PR.

## Progressive verification

Run the gates in order; a later gate means nothing while an earlier one fails.

| Gate | Proves | Typical checks |
| --- | --- | --- |
| 1. Infrastructure | Resources exist and are wired | Terraform outputs, role assignments propagated, DNS answers private IPs, network reachability from inside |
| 2. Persistence | Data stores accept the identity | SQL connect as the managed identity, migrations applied, schema objects present |
| 3. App health and auth | Apps start and gate access | `/healthz` 200, sign-in redirect, unauthenticated call returns 401 |
| 4. Integration | Services call each other keylessly | App to function with a bearer token, queue round trip, outbound calls |
| 5. Security | Nothing secret is left | Shared key and local auth off, secret scan clean, public network access off |

On a failure, query the logs for the failing hop (`AppServiceHTTPLogs`, `FunctionAppLogs`,
`AzureDiagnostics` with `Category == "FrontDoorAccessLog"` for Front Door; see `azure-observability`), match the pattern (Entra
`AADSTS` codes, 403 from a firewall or private link, 502 from an unhealthy origin), and hand the
root cause with the query and its output to the writer before re-testing.

## Running the next change in parallel

While waiting for logs, the next change can start in its own worktree, branched from the current
change's branch if that is not merged yet. Run its apply only after the current change's live
proof is done, or the proofs mix.

## When blocked

A permission denial is final. Do not retry it another way. Say what was blocked and why, and give
the user the exact command if the action is theirs.
