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
