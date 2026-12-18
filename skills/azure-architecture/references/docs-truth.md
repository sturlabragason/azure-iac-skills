# Docs truth: status from evidence, docs in the same PR

Every infra change updates the docs that describe it in the same PR, because docs drift
silently otherwise. Drift seen in practice:
- Steps marked done that were merged but never applied, or "proved" by a canceled build or an
  abandoned PR.
- Status line, tracker bullets and table disagreeing.
- README counts and SKUs copied from old docs instead of the code.
- Roadmap rows claiming settings that were off live.

Repo instructions win where they differ.

## 1. Where the truth comes from

| Claim | Source of truth | Not proof |
| --- | --- | --- |
| What is built | Code on `origin/main` (`git show origin/main:<path>`, `git grep ... origin/main`) | A branch, a shared checkout's working files |
| What is running | Live Azure (`az ... show/list`) per environment | Plan output, ARM `Succeeded` alone (probe the data plane) |
| That it shipped | Apply build succeeded with `Apply complete!`, from a PR that is completed or is the open PR carrying this line | Any other active PR, an abandoned PR, build canceled or failed, "queued" |
| A Microsoft limit or behaviour | A Microsoft Learn page, quoted | Memory, a reviewer's "I believe" |

## 2. Status words

Use exactly these in the runbook table, tracker and Status line; a row moves forward only on the
evidence named.

| Status | Evidence required |
| --- | --- |
| `⬜ Open` | none |
| `🔄 In progress: [PR N](...)` | PR exists |
| `🟡 Merged, not applied: [PR N](...)` | PR completed, no succeeded apply since |
| `🟡 Partial: ...` | which part is live and which is not |
| `✅ Done: [PR N](...), dev [build B](...)` | apply build succeeded, the verification checks run live with output, and the PR is completed or is the open PR that carries this line (reverted if it does not merge) |
| `➡️ Moved: to <item> (date, PR)` | the target row exists and says where it came from |

- A change with test or prod scope names the environment per build: `dev [build B]`,
  `test [build B]`, `prod [build B]`.
- A canceled or failed build may be cited only with the word "canceled" or "failed" next to it.
- The done line goes on the PR branch as soon as the build ID exists and is reverted if the
  apply or proof fails.

## 3. Impact scan (phase A, before the plan)

1. Collect keys from the request and the planned diff: module names, resource names and
   prefixes, variable names, SKUs, counts, regions, item IDs, branch name.
2. `git grep -n -i -E '<key1>|<key2>|...' origin/main -- '*.md' '*.dot' '*.svg' '*.mmd'`
3. Add every hit to the plan's **Docs impact** list with what changes. A hit that stays correct
   is listed as "checked, no change".

### Change to docs map (adapt the paths to the repo)

| Change | Docs to update |
| --- | --- |
| Any runbook item | the runbook: table row, tracker bullet, Status line, rows that mention it |
| New or removed resource, endpoint, subnet, DNS zone, region | network diagram and its render; architecture README component lists and counts; network module README |
| Module inputs, outputs or resources | that module's README (regenerate the `terraform-docs` block); module wiring diagram if wiring changed |
| SKU, instance count, zone or geo redundancy | sizing tables, prod rows |
| Identity, role, Key Vault secret, app setting | identity diagram, app settings and identities list, the secrets before/after picture if the secret set changes |
| SQL grants, data movement, private endpoint approval | data flow diagram, grants module README |
| Alerts, diagnostics, monitoring | alert response doc, alert and monitoring module READMEs |
| Pipelines, scanners, policies | CI README and pipeline setup doc |
| Anything a tenant admin must do | the admin requests runbook ([admin-requests.md](admin-requests.md)) |
| Repo conventions or workflow | the repo's agent instructions (`AGENTS.md`, `.github/copilot-instructions.md`) |

## 4. Doc pass (phase B, in the change's worktree)

1. Update every doc in the Docs impact list. Counts and names come from the code, not the old
   doc (count the resources in the module, list the zones from the network module).
2. Write the runbook row as `🔄 In progress`; never `✅` before phase C.
3. Check before the PR:
   - every markdown table row has as many cells as its header;
   - every row marked ✅ links a succeeded build and a PR that is completed or is this branch's own open PR (look them up with
     `az pipelines build show` and `az repos pr show`);
   - the Status line's done list matches the ✅ rows;
   - `git diff --check` is clean.
   If the repo has a docs checker script, run it instead: 0 errors.
4. Put a **Docs** section in the PR text: each doc updated (one line why) and each doc checked
   with no change.

## 5. Phase C and after the merge

- After the live proof, recheck the cited build: canceled or failed means the row goes to
  `🟡 Merged, not applied` (or `🔄 In progress`), and the tracker and Status line say so.
- After the merge: `git diff <branch head> origin/main -- '*.md' docs`. Anything missing goes
  into the next PR.
- Later test and prod applies add `test [build B]` / `prod [build B]` to the row when they
  succeed. A row whose scope is prod is ✅ only after the prod apply and its live checks.
