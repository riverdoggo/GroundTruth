# Stage A quota investigation — November 12, 2026

**BLOCKED; no new Azure execution.** Read-only investigation and a stricter staging-only raw-quota validator are documented in [QUOTA_OBSERVABILITY_20261112.md](QUOTA_OBSERVABILITY_20261112.md). CLI 2.85.0 uses usage API 2025-07-01; three direct REST versions and native CLI return usable records on production, explicitly not staging-capacity proof. The deleted staging environment had only one empty observation about 67 seconds after Succeeded. Root cause remains unresolved; no full retry is technically justified without further service guidance or a separately approved bounded quota-only experiment. All mandatory deployment/rollback tests below remain unexecuted.

# Stage A omitted-logging attempt — November 12, 2026

**FAIL overall at the three-available-Consumption-cores gate. The corrected ARM environment request was accepted, actual no-persistent-logging checks passed, and the new environment was subsequently deleted with full owned cleanup verified. No workloads or rollout tests were started.**

Source `13f5e6efaba370748d5758032ae2fbd58d983348`. New run `20261112-9b0b2ae4`. First resource `2026-11-12T10:02:47.504607+00:00`, target expiry `2026-11-12T12:02:47.504607+00:00`, incident deadline `2026-11-12T14:02:47.504607+00:00`. Azure cleanup verified `2026-11-12T10:16:30.554777+00:00`; GitHub cleanup `2026-11-12T10:13:37.597287+00:00`, within the original time limits and $3 authorization.

## Actual gate results

| Gate / test | Actual outcome |
| --- | --- |
| Approved source/CI, production, policies, quota slot and current prices | PASS |
| Exact reviewed janitor installation, new identities and exact-group role | PASS |
| Three actual immutable federation readbacks | PASS |
| Independent live OIDC login and janitor scope/manifest check | **PASS**, [run 43197305370](https://github.com/LorandPervizaj/GroundTruth/actions/runs/43197305370) |
| Single environment PUT with `appLogsConfiguration` omitted | **PASS**, Azure accepted; provisioning reached **Succeeded** in North Central US |
| Actual logging readback | **PASS**: `destination=null`, `logAnalyticsConfiguration=null`; no instrumentation/export connection |
| Actual diagnostics / full group inventory | **PASS**: diagnostics `[]`, four expected tracked resources (environment + three identities); no persistent sink/workspace/additional service; provider-reported infrastructure resource group is null |
| Required >=3 available Consumption cores | **FAIL — unverifiable**: own-environment usage command succeeded but returned an empty quota list |
| Revision, Table authorization/denial, zero-traffic, promotion, rollback, failure/drift/interruption tests | **NOT EXECUTED** |
| Independent expiry deletion and complete workload deletion tests | **NOT EXECUTED** |
| Owner fallback deletion of the actual environment/bootstrap | **PASS**, direct absence responses and independent list checks |

## Specific new blocker: unavailable core-quota evidence

The command targeted the exact newly created environment:

```text
az containerapp env list-usages --resource-group rg-metrik-stage-20261112-9b0b2ae4 --name cae-20261112-9b0b2ae4 --subscription c73c2fd1-9b7f-4221-a868-757128f2e416 -o json
```

It exited successfully (0) at the timestamp in `environment-cores-readback.json`, with:

```json
{"value": []}
```

There was no Consumption-core record containing a limit and current usage. The required three available cores therefore could not be established. **This is not evidence of a zero limit or exhausted quota.** The cause of the empty response (API visibility/support/timing) is not established by this attempt. No production quota/default, regional environment-count quota or unrelated core meter was substituted. No workload was created to probe capacity, quota increase requested, alternate environment created, API write retried or resource configuration changed. The attempt stopped at that gate.

The logging correction is now proven against the live provider: the request omitted the optional property, Azure accepted it, and actual readback normalized it to null/no persistent destination. The former literal-string rejection did not recur. Static schema validity was not used as proof of acceptance; actual ARM results, Succeeded readback, diagnostics and complete inventory are retained separately.

## Complete cleanup and production comparison

The unexpired run was cleaned immediately through the authorized owner fallback. Its exact group ID and complete ownership/expiry tags were checked before deletion. Only the recorded new janitor role assignment/custom role were removed, followed by the owned group and environment. GET readbacks are **HTTP 404** for the actual environment, group, role/assignment, all three identities and all three federation records. Independent subscription lists show no staging or managed-group, identity or access-grant survivors.

All eight temporary staging variables and the janitor workflow file were removed; no GitHub secrets were created. Historical janitor workflow state is `deleted` and the successful live run/evidence remain available. The master's file tree is restored to `be008863f74784eb9d4da645d2b8a01679b2aae4`. History retains only the authorized installation `9c3f0f6fde68926d638f2c088f1a8372a4c82d37` and removal `c508405957b3eefd7b13d375cb5662b423c378a6` changes; master HEAD is not claimed unchanged. Production workflow files/gates were never edited or enabled. PR #20 remains draft and unmerged.

Production fingerprint before/after: `c09762c637dae8b10f58ab6737cb3255243eb4c22edc6964c1e4554757b1b08b`. Exact serving image, original 100% traffic and application configuration match. Serving data-identity/backend/source fields are included in that matched stable fingerprint; current explicit readback is retained in `production-after.json`. No listing/store writes or production B/C action occurred. OIDC settings and production identities/trust remain unchanged. All **2,249** original checkout files and dirty status are preserved.

## Costs and remaining work

The allocated environment was idle, one Consumption profile, without apps, a logging destination or a managed infrastructure group. No registry, storage or application workload was allocated. **Expected incremental resource cost is $0 under the reviewed pricing; measured charges remain unavailable.** The exact-group ActualCost query returned HTTP 200 with 0 rows. Empty/delayed billing is not a measured invoice zero. Deletion evidence is independent of billing.

Next blocker to resolve: identify a supported, authoritative means of confirming available Consumption cores for the selected environment type before workloads. This report does not establish why the usage list was empty or authorize another resource attempt, probe workload, quota increase, changed environment type or weakened gate. All original test/cleanup/budget restrictions remain in force. The current attempt is stopped; outstanding real tests are incomplete, not passed.

Actual receipts in the integration checkout `.tmp/stage-a-ncus-execution-20261112-2/`: `stage-a-receipt.json`, `janitor-live-receipt.json` and artifact, federation/RBAC readbacks, `environment-request.json`, `environment-create-response.json`, `environment-readback.json`, `environment-allocation-receipt.json`, `environment-diagnostics-readback.json`, `environment-resources-readback.json`, `logging-evidence.json`, `logging-live-receipt.json`, `environment-cores-readback.json`, `core-capacity-receipt.json`, owner-fallback HTTP log, Azure/GitHub cleanup receipts, production snapshots, `final-preservation.json` and `cost-query.json`.

---

# Disabled-logging correction preparation — November 12, 2026

The staging ARM generator now omits optional `appLogsConfiguration` entirely. Guards reject the previously rejected literal string, null/empty substitutions, persistent logging sinks and additional bootstrap services. A read-only logging/inventory checker and preflight gate require actual successful environment properties, complete resource inventory and empty diagnostic-settings readback before workloads. Regression cases retain the exact failed request/response below. The immutable OIDC and independent janitor implementations remain unchanged.

Both the corrected omission and the historically rejected literal pass the published versioned ARM schema. That discrepancy is preserved in the schema-validation receipt: static validation is not a claim of provider acceptance. Exact corrected SHA, test/CI links and preparation receipts are recorded in PR #20's final correction summary. No Azure resources/validation calls, janitor installation, spending, settings/gate changes or Stage A restart occur during this correction. The actual November 12 attempt below remains **FAIL**; only its prior live OIDC/janitor verification is PASS. Environment allocation and rollout tests still require a separately approved live attempt at the corrected full SHA. If that single request is rejected again, stop with the exact response; do not silently enable another logging service.

---

# Stage A corrected-source retry — November 12, 2026

**FAIL: Azure rejected the single environment request at logging-configuration validation. Complete owned cleanup verified. Corrected OIDC authentication and independent janitor verification passed live. No template change or allocation retry occurred.**

Approved source: `217ef0d00dd06af195f92bb3fc6385e0ae39e7f7`. Isolated run: `20261112-df355a39`. First-resource timestamp `2026-11-12T09:14:59.058389+00:00`; expiry `2026-11-12T11:14:59.058389+00:00`; incident deadline `2026-11-12T13:14:59.058389+00:00`. Azure cleanup was verified at `2026-11-12T09:24:55.720123+00:00` and GitHub cleanup at `2026-11-12T09:23:55.217155+00:00`, within the original time limits.

## Actual results

| Gate / test | Actual result |
| --- | --- |
| Reviewed source / exact CI / permissions / production / regional policy | PASS, live read-only checks |
| Fresh North Central US quota / pricing | Environment slot available; ~$0.85 two-hour / ~$1.481 four-hour estimate; $3 ceiling unchanged |
| Exact reviewed janitor installation | PASS; only the new temporary staging workflow file added |
| Three staging identities and exact-group janitor RBAC | PASS, actual Azure creation and authorization readback; no production access |
| All three immutable federation readbacks | PASS, actual issuer/audience/subject/identity validation using corrected code |
| Corrected Azure OIDC login and independent janitor check | **PASS**, [run 43190183871](https://github.com/LorandPervizaj/GroundTruth/actions/runs/43190183871); real `azure/login@v2` success plus `scope_verified_no_mutation` cleanup receipt, exact manifest and tooling source verified |
| New Consumption environment allocation | **FAIL**, single Azure ARM PUT rejected as Bad Request |
| Core quota, revisions, Table denial, promotion, 70/30 rollback, failure/drift/interruption tests | **NOT EXECUTED** because the required environment did not exist |
| Independent expiry deletion / full environment-and-workload deletion tests | **NOT EXECUTED**; owner-fallback removal of actual bootstrap is separately verified |
| All owned temporary resource/access/configuration cleanup | **PASS**, direct absence responses plus independent list/readback checks |

## Specific new blocker

The reviewed `staging_resources.infrastructure()` renders:

```json
"appLogsConfiguration": {"destination": "none"}
```

The single `PUT` to the new `Microsoft.App/managedEnvironments` resource using API `2024-03-01` was rejected by Azure with `InvalidRequestParameterWithDetails`:

> AppLogsConfiguration.Destination is invalid.  App Logs destination 'none' not supported. Supported values: 'log-analytics', 'azure-monitor' or none

The raw request and Azure CLI response are retained. A direct GET **before group deletion** returned HTTP **404 ResourceNotFound** for the environment, confirming that it was not allocated. No registry, storage account or app was created. No automatic fallback to Log Analytics/Azure Monitor, logging configuration edit, new API version, new SKU, resize, alternative region or second PUT was attempted.

The failure is now isolated to staging ARM disabled-logging serialization. The corrected immutable-subject configuration was exercised successfully by a real Azure login; the earlier AADSTS700213 blocker did not recur. Application revision creation, traffic promotion and rollback have still not been exercised in Azure.

## Cleanup and unchanged production

The staging workflow was disabled before teardown. The approved owner fallback verified the exact group ID and complete ownership/expiry tags, removed only the recorded staging role assignment and custom role, and deleted the owned bootstrap group. GET readbacks return HTTP 404 for the group, role/assignment, all three identities, all three federation records and the rejected environment. Subscription list checks found no staging group, run identity, role/assignment or provider-managed group survivors.

All eight temporary `METRIK_STAGING_*` variables were deleted; no new GitHub secrets were created. The temporary janitor workflow file was removed. Its successful live run and evidence remain as history. `master`'s file tree is restored to `be008863f74784eb9d4da645d2b8a01679b2aae4`. Its history records only the authorized installation `3cc85d4a677a2257a0c43f84378b844ea1646307` and removal `eeeb51a592a463086139512bc4c022cb94e7b1a8` commits; its HEAD is not claimed to have stayed at the pre-run SHA. All production workflow files and gate values remain unchanged; PR #20 remains draft and unmerged.

Production before/after fingerprint: `c09762c637dae8b10f58ab6737cb3255243eb4c22edc6964c1e4554757b1b08b`. Revision `ca-metrik-api--phase5-c-889184ff8a24` remains at 100% with the same pinned image. GitHub immutable OIDC settings, production identities/federation, listing data and application configuration were not changed. All **2,249** original checkout file hashes and its dirty status are preserved.

## Costs and next executable step

Only the free resource-group, identity and RBAC/federation bootstrap existed. The environment request was rejected before allocation and no paid workloads were created. **Expected incremental Azure resource cost: $0.** The exact-group ActualCost query returned HTTP 200 with 0 rows; **measured charges are unavailable**, not asserted to be a measured zero. The query response is retained.

The next correction is narrowly defined: render disabled logging in the staging ARM request using a form accepted by the current Azure API, without enabling a paid logging sink. Review/test that serialization change and obtain approval of its exact new source before another allocation attempt. This report does not authorize a retry or a preparation redesign; the current attempt is stopped. The existing $3/time/isolation limits remain unchanged.

Actual sanitized receipts: integration checkout `.tmp/stage-a-ncus-execution-20261112/`, including `stage-a-receipt.json`, `janitor-live-receipt.json`, downloaded `janitor-artifact/`, actual federation/RBAC readbacks, `environment-request.json`, `environment-create-response.json`, `rejected-environment-readback.json`, `owner-fallback-cleanup-http.json`, `azure-cleanup-receipt.json`, `github-cleanup-receipt.json`, production snapshots, `final-preservation.json` and `cost-query.json`.

---

# Staging federation correction preparation — November 10, 2026

The staging-only generator now uses the immutable owner/repository prefix established by the failed run below. A fail-closed configuration validator checks repository IDs/settings and all three exact issuer/audience/subject/identity readbacks; preflight requires that evidence. Tests cover each default-branch, integration-branch and protected-environment credential independently, including legacy names, wrong IDs, case/issuer/audience/context mismatches, wildcard trust and incomplete/duplicate credential sets. See `deploy/staging/README.md` for the evidence contract and separate retry prerequisites.

This is preparation only. The failed run below remains **FAIL**; the corrected independent janitor and all real rollout tests remain **NOT EXECUTED**. No Azure identity/federation, GitHub OIDC setting, janitor installation, resource allocation, production gate or spending change is part of this correction. The exact corrected source SHA and actual test/CI receipts are recorded in PR #20's final correction summary; execution requires a new approval of that full SHA. The original approval of `11d80b3` does not cover corrected execution.

---

# Stage A attempt 2 — November 10, 2026

**FAIL: independent janitor OIDC verification failed. Owned bootstrap and temporary GitHub configuration fully removed; no environment or paid workload was allocated.** Application deployment/rollback tests remain incomplete. No retry, federation-rule change, region/size change or spending extension was performed.

Approved source: `11d80b3434da67527ec6371ab1617788764ff442`. Run: `20261110-b387e91b`. First resource creation: `2026-11-10T09:22:51.638482+00:00`; Azure deletion verified by `2026-11-10T09:29:50.999469+00:00`; GitHub cleanup verified by `2026-11-10T09:31:14.192508+00:00`. Both precede the two-hour target and four-hour deadline.

## Actual receipts and outcome

| Check | Actual outcome |
| --- | --- |
| Approved commit and CI | Passed source/read-only checks; CI 42207953403 and performance 42207953388 remain successful for the approved source |
| Production baseline, quota, region policy, prices | Passed; North Central US 0/1 environment usage before allocation; ~$0.85 two-hour / ~$1.481 four-hour estimate; $3 ceiling unchanged |
| Exact reviewed GitHub janitor installation | **PASS**; workflow-write operation accepted; byte-identical to reviewed template; only one staging janitor file added |
| Staging group and restricted identities | **PASS**; new exact run group, three distinct identities, exact-group four-action janitor role, no production access |
| Independent janitor verification | **FAIL**, [run 42790665637](https://github.com/LorandPervizaj/GroundTruth/actions/runs/42790665637), at `azure/login@v2`, Azure `AADSTS700213` |
| Environment allocation and core quota | **NOT EXECUTED**; stopped before environment allocation |
| Revision, Table authorization/denial, promotion and exact 70/30 rollback tests | **NOT EXECUTED** |
| Failure, foreign drift, interruption/recovery and independent expiry deletion tests | **NOT EXECUTED** |
| Approved owner-fallback cleanup | **PASS** for actual bootstrap removal; does not count as successful independent janitor deletion |
| Production after-state | Matches opening fingerprint, revision/image and 100% traffic; writers/gates remain disabled/closed |

## Root cause established by actual Azure/GitHub evidence

The reviewed staging-only federation template configured:

`repo:LorandPervizaj/GroundTruth:ref:refs/heads/master`

The GitHub-issued assertion actually contained:

`repo:LorandPervizaj@190463140/GroundTruth@1262832125:ref:refs/heads/master`

Azure rejected that exact mismatch with `AADSTS700213` at 09:26:19 UTC. GitHub's read-only OIDC subject settings confirm `use_default=true`, `use_immutable_subject=true`, and prefix `repo:LorandPervizaj@190463140/GroundTruth@1262832125`. This is a compatibility defect in the staging federation configuration; the application deployment controller has not yet been exercised in Azure. The previous GitHub OAuth-scope blocker is resolved: the exact workflow installation succeeded.

No wildcard, broader trust, production identity change, GitHub OIDC customization change or second login/deployment attempt was used. The local synthetic images were verified against the approved source but never pushed. The bootstrap manifest explicitly marked zero/one image digest placeholders as pending registry binding; they were used only to bind cleanup scope, never treated as registry digests or deployed.

## Complete cleanup verification

The independent janitor was disabled immediately after its failed check. The authorized owner fallback removed only the recorded staging role assignment and custom role, then deleted the exact owned group after checking its ID and complete ownership/expiry tags. Recorded GET responses verify **HTTP 404** for the group, assignment, custom role, each of three identities, and all three federation records. Independent subscription list readbacks show no staging group, run identity, custom role or principal/scope assignment survivors.

All eight temporary `METRIK_STAGING_*` repository variables were deleted. No new GitHub secrets were created. The temporary janitor file was removed and the historical workflow is in `deleted` state, so it cannot keep running against a removed identity. Its failed run/evidence remain available for audit.

`master`'s **file tree is restored exactly** to its pre-run tree `be008863f74784eb9d4da645d2b8a01679b2aae4`. Its history now contains the narrowly authorized installation `a1e8dc28802dec7035bd1ecf5264c6b707bf024b` and removal `82e5fa689ec93b3b67db052b5f2792a84b477843` commits; it is not claimed that the branch's commit SHA stayed unchanged. No production workflow file was edited. PR #20 remains draft and unmerged.

Production before/after fingerprint: `c09762c637dae8b10f58ab6737cb3255243eb4c22edc6964c1e4554757b1b08b`. Revision `ca-metrik-api--phase5-c-889184ff8a24` remains at 100%, with the same pinned image. Repository and `azure-beta` publication/deployment gates and operator windows match baseline. All 2,249 original checkout file hashes and its dirty status are preserved; no listing publication or production B/C action occurred.

## Costs and next executable step

Only the resource group, managed identities and RBAC/federation bootstrap were created; these have no resource charge under the reviewed plan. No Container Apps environment, registry, storage or application was allocated. **Expected incremental Azure resource cost: $0.** A read-only ActualCost query scoped to the exact deleted group returned HTTP 200 with 0 billing rows. **Observed billed charges are unavailable**, not represented as a measured zero. The cost-query response is retained; delayed billing is not evidence of resource deletion.

Before any further execution, prepare a reviewed staging-only federation correction that binds the exact immutable prefix obtained from the repository's OIDC settings for each master/integration/protected-staging subject. Preserve GitHub immutable-subject settings and all production federation/identities. Rerun preparation/negative tests and obtain new execution approval at the corrected source commit. Do not resume or retry this stopped attempt.

Actual sanitized response receipts are in the integration checkout `.tmp/stage-a-ncus-execution-20261110-2/`: `stage-a-receipt.json`, `janitor-verification-run.json`, `janitor-failed.log`, `repository-oidc-subject-settings.json`, resource/federation create responses, `owner-fallback-cleanup-http.json`, `azure-cleanup-receipt.json`, `github-cleanup-receipt.json`, production before/after snapshots, `final-preservation.json` and `cost-query.json`. The earlier failed permission attempt remains below as history.

---

# Stage A North Central US execution receipt — November 10, 2026

**Decision: FAIL — independent-janitor prerequisite failed before Azure provisioning.** This is an installation/authentication blocker, not a failed deployment-controller test. No retry was made.

## Approved source and CI correction

Execution used a separate clean checkout of approved commit `11d80b3434da67527ec6371ab1617788764ff442`. The amendment's exact-commit CI checkbox was corrected in documentation-only commit `87df85e`, citing [successful CI 42207953403](https://github.com/LorandPervizaj/GroundTruth/actions/runs/42207953403) and [performance 42207953388](https://github.com/LorandPervizaj/GroundTruth/actions/runs/42207953388). Runtime tooling stayed pinned to the approved commit. PR #20 was not merged.

## Actual attempt and blocker

Read-only checks confirmed the approved GitHub source, existing production fingerprint, North Central US environment quota **0 used / 1 allowed**, enabled Students subscription, bootstrap owner permission, unchanged closed production writer gates, and no existing staging groups. The current November 10 retail quote remained about $0.85 for two hours / $1.481 for four hours, below the $3 authorization. Local Docker built and inspected both synthetic images from the exact approved source, with North Central US labels and verified synthetic contents; no image was pushed and no registry manifest digest was asserted.

The first janitor installation mutation, `POST /repos/LorandPervizaj/GroundTruth/git/trees`, returned **HTTP 404**. The failed request would have added only `.github/workflows/staging-janitor.yml`, copied byte-for-byte from the approved template. Execution stopped before creating a Git commit or updating the default branch. No Azure resource group, managed identity, role, federation, environment, registry, storage or application was created.

Read-only OAuth headers and `gh auth status` show scopes `gist, read:org, repo`, with **no `workflow` scope**. GitHub [documents that `workflow` permits adding/updating workflow files](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/scopes-for-oauth-apps). This missing capability is the likely blocker; the HTTP 404 alone does not prove its precise cause. Authentication was not changed and the operation was not retried.

## Cleanup and production verification

No Azure deletion was needed: the attempt never entered Azure bootstrap. Independent post-stop reads verified:

- No `rg-metrik-stage-*` resource groups.
- No November 10 runtime/deploy/janitor identities or run-specific janitor roles.
- No role assignments scoped to staging groups.
- No installed staging workflow, staging variables or new credentials created by this attempt.
- Default branch remains `0b6f5ce3bc26a1b0313ae7f726e235b64c8f2d52`; production writer workflows, repository/environment gates and windows are unchanged.
- Production before/after fingerprint is `c09762c637dae8b10f58ab6737cb3255243eb4c22edc6964c1e4554757b1b08b`; revision `ca-metrik-api--phase5-c-889184ff8a24` remains at 100%, with the same digest-pinned image. No production secrets, identities, data or Azure configuration changed.

**All mandatory real Azure cases remain NOT EXECUTED**: janitor identity verification; environment/core allocation; A/B baseline; zero-traffic candidate; Table access and each denial/TLS/RBAC case; promotion; exact A70/B30 rollback; failed candidate, foreign drift and interrupted-run recovery; actual expiry/deletion tests. Absence of uncreated resources verifies no survivors, but does not count as the mandatory real deletion test.

## Costs and next step

Expected incremental Azure resource cost is **$0**, because no resources were provisioned. Actual billed charges are **unavailable**, not represented as a measured zero. The $3 ceiling and original time/resource limits remain unchanged.

Restore workflow-write authorization for the narrow janitor installation, then obtain approval for a new attempt. Do not resume, reprovision, change region/size, or expand authorization under this stopped attempt.

Sanitized actual read receipts and the machine-readable outcome are retained in the integration checkout at `.tmp/stage-a-ncus-execution-20261110/`, including `stage-a-receipt.json`, production snapshots, quota/account/permission responses, OAuth scopes and independent post-stop resource/access readbacks. Local synthetic-image evidence is in the approved execution checkout `.tmp/stage-a-ncus-20261110/.tmp/synthetic-stage/image-receipt.json`. These local images were not deployed.
