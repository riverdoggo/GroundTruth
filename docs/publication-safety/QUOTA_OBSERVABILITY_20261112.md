# Stage A Consumption-core quota investigation — November 12, 2026

**BLOCKED. No further full Azure retry is technically justified yet.** The latest environment was deleted successfully; its single empty usage response does not establish zero capacity or exhausted quota. This investigation performed read-only Azure/GitHub diagnostics and local implementation/testing only. No environments, workloads, identities, workflows, grants or quota requests were created.

## Established observations

Run `20261112-9b0b2ae4` used reviewed source `13f5e6efaba370748d5758032ae2fbd58d983348`. The environment PUT used API `2024-03-01`, omitted `appLogsConfiguration`, and succeeded. The allocation receipt was recorded at `10:08:14.116924Z`; the sole usage observation at `10:09:21.592237Z` was approximately **67.475 seconds later**. CLI exit code was 0, body `{"value":[]}`, with no `nextLink`. There is no preserved HTTP trace/request ID for that observation; a successful CLI exit is not represented here as a captured HTTP status. Logging/isolation and cleanup passed; deployment/rollback/independent-expiry tests remain unexecuted.

The installed Azure CLI is **2.85.0**, with the built-in Container Apps command and no Container Apps extension override. Inspection of its installed client confirms `ManagedEnvironmentClient.list_usages` calls the environment `/usages` ARM endpoint using **2025-07-01** and returns response JSON directly. This matches [the versioned official CLI source](https://github.com/Azure/azure-cli/blob/azure-cli-2.85.0/src/azure-cli/azure/cli/command_modules/containerapp/_clients.py). The environment-creation API and usage API versions are distinct; that alone does not establish a defect.

Read-only production diagnostic results, explicitly **not staging-capacity evidence**:

| Query | Result |
| --- | --- |
| Native CLI, API 2025-07-01 | One exact Consumption-core record, limit 100, currentValue 0.75 |
| Direct REST, 2024-03-01 | Same record and values |
| Direct REST, 2025-07-01 | Same record and values |
| Direct REST, 2026-07-01 | Same record and values |

All commands exited successfully. The three selected stable versions are advertised by this subscription's provider metadata and accepted by production's usage endpoint. Other advertised versions were not tested. The actual record omits `unit` and also contains `usage:0.75`; the validator permits absent units and requires any supplied alias to agree. No response had pagination. Production's quota values prove nothing about the deleted staging environment.

## Root cause remains unresolved

There is no observed general CLI decoding or authentication failure. The failed run's management permissions readback included `actions:["*"]`, `notActions:[]`; the same active caller can read production quotas. No 401/403 was preserved. This makes a broad permission failure less likely, but does not rule out service-side behavior specific to the deleted resource.

Production has `workloadProfiles:null` (legacy Consumption-only); staging had one explicit Consumption workload profile (workload-profiles environment). These are different environment types, even though both run Consumption workloads. [Microsoft distinguishes these types](https://learn.microsoft.com/en-us/azure/container-apps/structure). Region, age and existing workloads also differ. **None is established as the cause.** The documented usage API is not documented as restricted to legacy environments. The available evidence cannot determine whether a new/empty workload-profiles environment initializes quota reporting later, needs service-side remediation, or behaves differently by region/version.

The [official REST contract](https://learn.microsoft.com/en-us/rest/api/resource-manager/containerapps/managed-environment-usages/list?view=rest-resource-manager-containerapps-2025-07-01) exposes `name.value`, `limit`, `currentValue` and optional pagination. The observed staging body had no continuation link; pagination cannot recover its missing record. No repeat staging query or cross-version staging comparison is possible now without creating a new resource, which is forbidden under this task.

[Microsoft's quota guidance](https://learn.microsoft.com/en-us/azure/container-apps/quotas) supports the environment's Portal Quota page and CLI. Portal is an authoritative supported UI when it shows an actual scoped limit/current usage, but **independence of its backend is unverified**. No staging Portal value was observed; a Portal default, regional quota or production screenshot cannot replace staging evidence. No quota-increase request was made.

## Implemented correction

The prior preflight accepted a supplied numeric summary. It now additionally requires complete raw usage evidence bound to the manifest's exact environment and region, a supported API version, and an observation within that run's two-hour lifetime. It accepts exactly one canonical `ManagedEnvironmentConsumptionCores` record with finite, nonnegative numeric `limit` and `currentValue`, rejects ambiguous/conflicting records, checks complete same-scope pagination, and computes available cores. Summary fields must agree with that calculation. Empty, unrelated, stale, foreign, diagnostic-only, malformed and insufficient results fail closed.

This is admission evidence captured **before any staging workloads**, valid only for that run. It does not guarantee physical allocation capacity or authorize execution. All existing janitor, identity, immutable OIDC, logging, region, spending and production gates remain required. The offline `quota-check` command cannot query Azure, create resources or grant approvals. See `deploy/staging/README.md` for the evidence shape.

## Revised GO/NO-GO and alternatives requiring approval

- **NO-GO now:** staging has no authoritative three-core record; live rollout tests remain incomplete. Green local/CI tests cannot clear this gate. No full-run authorization is implied.
- Preferred next step: obtain Microsoft service guidance using the preserved timestamps, resource ID, API versions, environment type and empty result. A support request would require separate authorization to submit; this investigation did not submit one.
- If fresh observation is necessary, separately approve a **quota-only bootstrap experiment**, retaining North Central US, the independent janitor, isolated staging identities, no persistent logging, the $3 ceiling and existing two/four-hour limits. Create one environment once; before any registry/storage/apps, collect GET-only `/usages` responses at agreed bounded intervals (for example immediately, 1, 3, 5 and 10 minutes), comparing the three tested stable APIs, with sanitized request IDs/status/timestamps and complete pagination. Inspect that exact environment's Portal page if needed. Delete all owned resources even if reporting stays empty. No automatic reprovisioning or full Stage A continuation.
- GO for a later, separately approved full Stage A run requires actual scoped evidence from **that full run's new environment** with at least three available Consumption cores, all original prerequisites, exact-commit CI, fresh pricing/quotas, working independent cleanup and production baselines. An earlier diagnostic environment's values cannot be reused.
- A workload capacity probe is **not authorized** and is not equivalent to the original pre-workload quota gate. If Microsoft confirms the meter cannot be exposed before workloads, an amended verification design would require explicit review and approval; no silent substitute, fixed default, smaller allocation, different region or legacy environment switch is permitted.

## Evidence and preservation

Local validation: **286 passed**, one warning, across staging/quota/logging, deployment safety/interfaces, Table identity, API security and dependency-security contracts. All-source Ruff lint/format, active and inactive staging actionlint, `uv lock --check`, and `uv pip check` passed. These are local contracts, not live Azure capacity or deployment results.

CI run `43203029360` exposed a separate GitHub audit-job authorization error: gitleaks received HTTP 403 listing PR commits, before scanning. Its dependency audit passed; the local staged and complete branch-history scans found no leaks. The PR's CI audit job now explicitly requests only `contents:read` and `pull-requests:read`, with automatic PR comments disabled. This follows [GitHub's endpoint permission requirement](https://docs.github.com/en/rest/pulls/pulls#list-commits-on-a-pull-request); no Azure identity, production workflow, default-branch file or deployment gate was changed. Final-head CI must pass independently; this first failure is not counted as a successful scan.

Raw local receipts: `.tmp/quota-observability-20261112/` (`before.json`, provider versions, four explicitly diagnostic usage responses, environment-type projection and `diagnostic-summary.json`). Original run receipts remain `.tmp/stage-a-ncus-execution-20261112-2/`, including the empty result, Succeeded readback, logging, cleanup and preservation receipts. No tokens or raw app secrets were collected in this report.

Final validation results, preservation comparisons and the exact final commit are recorded with the PR and final response; no historical Stage A failure is reclassified as passed.

Preservation readback: production fingerprint remains `c09762c637dae8b10f58ab6737cb3255243eb4c22edc6964c1e4554757b1b08b`; remote master remains `c508405957b3eefd7b13d375cb5662b423c378a6`, with its restored tree, closed gates, disabled writer workflows and immutable OIDC settings unchanged. All **2,249** historically preserved dirty-file hashes still match. The original checkout's HEAD/branch differs from the old October baseline: it is `5a1aba382a4447476870187999416369ea807550` on `cursor/oci-xk-alt-signup-paths-1b02`; reflog dates those unrelated Oracle documentation commits/branch selection to **November 10**, before this investigation. This task did not reset or alter that checkout; the obsolete HEAD/branch comparison is not reported as passed.
