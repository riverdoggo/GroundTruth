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
