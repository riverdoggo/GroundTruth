"""Exact staging OIDC trust; no credential creation or token exchange."""

from groundtruth.automation.deployment import require

REPOSITORY = "LorandPervizaj/GroundTruth"
OWNER_ID = 190463140
REPOSITORY_ID = 1262832125
SUBJECT_PREFIX = "repo:LorandPervizaj@190463140/GroundTruth@1262832125"
ISSUER = "https://token.actions.githubusercontent.com"
AUDIENCE = "api://AzureADTokenExchange"


def federation_plan(m):
    """Pin names AND immutable IDs, with separate exact branch/environment contexts."""
    root = m["resource_group_id"] + "/providers/Microsoft.ManagedIdentity/userAssignedIdentities/"
    require(
        m["deploy_identity_id"] == root + "deploy-" + m["run_id"],
        "Wrong staging federation deployment identity",
    )
    return {
        "issuer": ISSUER,
        "audiences": [AUDIENCE],
        "deploy": {
            "identity": m["deploy_identity_id"],
            "subjects": [SUBJECT_PREFIX + ":environment:azure-staging"],
        },
        "janitor": {
            "identity": root + "janitor-" + m["run_id"],
            "subjects": [
                SUBJECT_PREFIX + ":ref:refs/heads/master",
                SUBJECT_PREFIX + ":ref:refs/heads/codex/publication-integration-20261104",
            ],
        },
    }


def validate_federation_evidence(m, evidence):
    """Check supplied GitHub settings and all three actual Azure FIC readbacks.

    These are configuration checks, not verification of a JWT or live Azure login.
    ARM IDs are case-insensitive; issuer, audience and subject are case-sensitive.
    """
    require(isinstance(evidence, dict), "Staging federation readback required")
    repo = evidence.get("repository", {})
    require(isinstance(repo, dict), "Staging federation repository readback required")
    owner = repo.get("owner", {})
    require(isinstance(owner, dict), "Staging federation owner readback required")
    require(
        repo.get("full_name") == REPOSITORY
        and repo.get("id") == REPOSITORY_ID
        and owner.get("login") == "LorandPervizaj"
        and owner.get("id") == OWNER_ID,
        "Staging federation repository names/immutable IDs differ",
    )
    settings = evidence.get("oidc_settings", {})
    require(isinstance(settings, dict), "Staging federation OIDC settings readback required")
    require(
        settings.get("use_default") is True
        and settings.get("use_immutable_subject") is True
        and settings.get("sub_claim_prefix") == SUBJECT_PREFIX,
        "Staging federation requires exact default immutable OIDC settings",
    )
    plan = federation_plan(m)
    expected = {
        (plan[role]["identity"].lower(), subject)
        for role in ("deploy", "janitor")
        for subject in plan[role]["subjects"]
    }
    records = evidence.get("credentials")
    require(
        isinstance(records, list) and len(records) == len(expected),
        "Exactly three staging federation credential readbacks required",
    )
    seen = set()
    for record in records:
        require(isinstance(record, dict), "Invalid staging federation credential")
        require(
            record.get("issuer") == ISSUER and record.get("audiences") == [AUDIENCE],
            "Staging federation issuer/audience differs (case-sensitive)",
        )
        identity, subject = record.get("identity"), record.get("subject")
        require(
            isinstance(identity, str) and isinstance(subject, str),
            "Staging federation identity/subject missing",
        )
        key = (identity.lower(), subject)
        require(
            key in expected and key not in seen,
            "Staging federation identity/subject differs or duplicates (subject case-sensitive)",
        )
        seen.add(key)
    return {"configuration": "validated", "credential_count": len(seen), "live_login_tested": False}
