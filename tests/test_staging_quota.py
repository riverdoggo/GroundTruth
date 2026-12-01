"""Synthetic admission contracts and regression of the real empty Azure response."""

import copy
import importlib.util
import json
import sys
from datetime import timedelta
from pathlib import Path

import pytest

from groundtruth.automation.staging import preflight
from groundtruth.automation.staging_fixture import write_json
from groundtruth.automation.staging_quota import validate_quota_evidence
from tests.test_staging import NOW, evidence, quota_evidence
from tests.test_staging import manifest as manifest


def test_exact_scoped_consumption_record_proves_only_reported_headroom(manifest):
    result = validate_quota_evidence(manifest, quota_evidence(manifest), now=NOW)
    assert result["available"] == 3
    assert result["currentValue"] == 0.75
    assert result["environment_id"] == manifest["environment_id"]


@pytest.mark.parametrize("version", ["2024-03-01", "2025-07-01", "2026-07-01"])
def test_supported_stable_versions(manifest, version):
    e = quota_evidence(manifest)
    e["api_version"] = version
    e["pages"][0]["request_url"] = e["pages"][0]["request_url"].replace("2025-07-01", version)
    validate_quota_evidence(manifest, e, now=NOW)


@pytest.mark.parametrize(
    "records",
    [
        [],
        [
            {
                "name": {"value": "ManagedEnvironmentGeneralPurposeCores"},
                "limit": 100,
                "currentValue": 0,
            }
        ],
    ],
)
def test_empty_live_response_and_wrong_meter_fail_closed(manifest, records):
    e = quota_evidence(manifest)
    e["pages"][0]["response"] = {"value": records}
    with pytest.raises(ValueError, match="quota"):
        validate_quota_evidence(manifest, e, now=NOW)


@pytest.mark.parametrize(
    "field,value",
    [
        ("limit", None),
        ("limit", "100"),
        ("limit", True),
        ("limit", -1),
        ("limit", float("inf")),
        ("currentValue", float("nan")),
        ("currentValue", -1),
        ("currentValue", 4),
        ("currentValue", 1),
        ("currentValue", False),
        ("unit", "Cores"),
        ("usage", 0),
        ("id", "/production/usages/cores"),
    ],
)
def test_invalid_or_insufficient_meter_is_rejected(manifest, field, value):
    e = quota_evidence(manifest)
    e["pages"][0]["response"]["value"][0][field] = value
    with pytest.raises(ValueError, match="quota"):
        validate_quota_evidence(manifest, e, now=NOW)


@pytest.mark.parametrize(
    "fault",
    [
        "production",
        "region",
        "diagnostic",
        "future",
        "old",
        "expired",
        "http",
        "api",
        "duplicate",
        "missing_page",
        "foreign_link",
        "cycle",
        "extra_page",
        "regional_url",
    ],
)
def test_foreign_ambiguous_stale_or_incomplete_evidence_fails(manifest, fault):
    e = quota_evidence(manifest)
    page = e["pages"][0]
    now = NOW
    if fault == "production":
        e["environment_id"] = "/production/cae-metrik-beta"
    elif fault == "region":
        e["region"] = "eastus2"
    elif fault == "diagnostic":
        e["diagnostic_only"] = True
    elif fault in {"future", "old"}:
        e["checked_at"] = (NOW + timedelta(seconds=1 if fault == "future" else -1)).isoformat()
    elif fault == "expired":
        now += timedelta(hours=2, seconds=1)
    elif fault == "http":
        page["http_status"] = 403
    elif fault == "api":
        e["api_version"] = "2020-01-01"
    elif fault == "duplicate":
        page["response"]["value"] *= 2
    elif fault == "missing_page":
        page["response"]["nextLink"] = page["request_url"] + "&$skiptoken=next"
    elif fault in {"foreign_link", "cycle"}:
        link = (
            page["request_url"]
            if fault == "cycle"
            else "https://evil.invalid/usages?api-version=2025-07-01"
        )
        page["response"]["nextLink"] = link
        e["pages"].append({"request_url": link, "http_status": 200, "response": {"value": []}})
    elif fault == "extra_page":
        e["pages"].append(copy.deepcopy(page))
    elif fault == "regional_url":
        page["request_url"] = (
            "https://management.azure.com/subscriptions/sub/providers/Microsoft.App/locations/northcentralus/usages?api-version=2025-07-01"
        )
    with pytest.raises(ValueError, match="quota"):
        validate_quota_evidence(manifest, e, now=now)


def test_complete_pagination_is_required_even_when_first_page_has_meter(manifest):
    e = quota_evidence(manifest)
    link = e["pages"][0]["request_url"] + "&$skiptoken=next"
    e["pages"][0]["response"]["nextLink"] = link
    e["pages"].append({"request_url": link, "http_status": 200, "response": {"value": []}})
    assert validate_quota_evidence(manifest, e, now=NOW)["available"] == 3


def test_scalar_available_cores_cannot_replace_actual_evidence(manifest):
    manifest["approval"] = dict.fromkeys(manifest["approval"], True)
    e = evidence(manifest)
    del e["quota"]
    with pytest.raises(ValueError, match="quota"):
        preflight(manifest, e, now=NOW)


def test_quota_check_is_offline_and_does_not_grant_execution(manifest, tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    write_json(tmp_path / "run.json", manifest)
    write_json(tmp_path / "evidence.json", {"quota": quota_evidence(manifest)})
    monkeypatch.syspath_prepend(str(root / "scripts/azure"))
    spec = importlib.util.spec_from_file_location(
        "stage_quota_test", root / "scripts/azure/staging.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    class Clock:
        @staticmethod
        def now(tz):
            return NOW

    def forbidden(*args, **kwargs):
        pytest.fail("Offline quota validation must not call Azure or GitHub")

    monkeypatch.setattr(module, "datetime", Clock)
    monkeypatch.setattr(module, "run", forbidden)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "staging.py",
            "quota-check",
            "--manifest",
            str(tmp_path / "run.json"),
            "--evidence",
            str(tmp_path / "evidence.json"),
            "--output",
            str(tmp_path / "receipt.json"),
        ],
    )
    module.main()
    assert json.loads((tmp_path / "receipt.json").read_text())["available"] == 3
    assert not any(manifest["approval"].values())
