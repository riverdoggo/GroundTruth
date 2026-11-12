"""Offline admission evidence validation; never infer capacity from defaults or production."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from urllib.parse import parse_qs, urlsplit

from groundtruth.automation.deployment import require

API_VERSIONS = {"2024-03-01", "2025-07-01", "2026-07-01"}
METER = "ManagedEnvironmentConsumptionCores"


def validate_quota_evidence(m: dict, evidence: dict | None, *, now: datetime) -> dict:
    """Require a complete ARM usage observation from this run before workload admission.

    This proves reported quota headroom, not physical allocation capacity. The
    observation remains bound to the two-hour run, including later rollout checks.
    """
    require(isinstance(evidence, dict), "Actual staging quota evidence required")
    require(
        evidence.get("environment_id") == m["environment_id"]
        and evidence.get("region") == m["region"]
        and not evidence.get("diagnostic_only")
        and not evidence.get("not_staging_capacity_evidence"),
        "Foreign or diagnostic quota evidence",
    )
    version = evidence.get("api_version")
    require(isinstance(version, str) and version in API_VERSIONS, "Unsupported quota API version")

    def timestamp(value):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            require(parsed.tzinfo is not None, "Timezone required for quota evidence")
            return parsed.astimezone(UTC)
        except (AttributeError, TypeError, ValueError) as exc:
            raise ValueError("Invalid quota evidence timestamp") from exc

    checked = timestamp(evidence.get("checked_at"))
    require(
        timestamp(m["created_at"]) <= checked <= now <= timestamp(m["expires_at"])
        and now - checked <= timedelta(hours=2),
        "Stale, future or foreign-run quota observation",
    )
    path = m["environment_id"] + "/usages"
    expected = "https://management.azure.com" + path + "?api-version=" + version
    pages = evidence.get("pages")
    require(isinstance(pages, list) and bool(pages), "Missing quota response pages")
    records, seen = [], set()
    for page in pages:
        require(isinstance(page, dict), "Invalid quota response page")
        url = page.get("request_url")
        require(
            isinstance(url, str) and url == expected and url not in seen, "Broken quota pagination"
        )
        seen.add(url)
        parsed = urlsplit(url)
        require(
            parsed.scheme == "https"
            and parsed.netloc == "management.azure.com"
            and parsed.path.lower() == path.lower()
            and not parsed.fragment
            and parse_qs(parsed.query).get("api-version") == [version],
            "Foreign quota request scope",
        )
        body = page.get("response")
        require(
            page.get("http_status") == 200
            and isinstance(body, dict)
            and "error" not in body
            and isinstance(body.get("value"), list),
            "Unsuccessful or malformed quota response",
        )
        for record in body["value"]:
            require(isinstance(record, dict), "Malformed quota record")
            if isinstance(record.get("name"), dict) and record["name"].get("value") == METER:
                records.append(record)
        expected = body.get("nextLink")
        require(
            expected is None or isinstance(expected, str) and bool(expected),
            "Invalid quota nextLink",
        )
    require(expected is None, "Incomplete quota pagination")
    require(len(records) == 1, "Missing or ambiguous Consumption-core quota record")
    record = records[0]
    limit, current = record.get("limit"), record.get("currentValue")
    require(
        all(type(v) in (int, float) and math.isfinite(v) and v >= 0 for v in (limit, current))
        and current <= limit
        and record.get("unit", "Count") == "Count",
        "Invalid quota limit/currentValue/unit",
    )
    require("usage" not in record or record["usage"] == current, "Conflicting quota usage")
    require(
        "id" not in record
        or isinstance(record["id"], str)
        and record["id"].lower() == (path + "/" + METER).lower(),
        "Foreign quota record ID",
    )
    available = limit - current
    require(available >= 3, "Insufficient quota: three available Consumption cores required")
    return {
        "environment_id": m["environment_id"],
        "api_version": version,
        "checked_at": checked.isoformat(),
        "meter": METER,
        "limit": limit,
        "currentValue": current,
        "available": available,
    }
