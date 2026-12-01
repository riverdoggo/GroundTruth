"""Regression of the live ARM rejection and no-persistent-logging safety gates."""

import importlib.util
import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

from groundtruth.automation.staging_fixture import write_json
from groundtruth.automation.staging_logging import (
    validate_bootstrap_logging,
    validate_environment_request,
    validate_logging_evidence,
)
from groundtruth.automation.staging_resources import infrastructure
from tests.test_staging import logging_evidence
from tests.test_staging import manifest as manifest

ROOT = Path(__file__).resolve().parents[1]


def test_live_rejection_is_reproduced_and_correction_only_omits_logging(manifest):
    failed = json.loads(
        (ROOT / "tests/fixtures/staging_logging_rejection_20261112.json").read_text()
    )
    properties = failed["request"]["properties"]
    assert properties["appLogsConfiguration"] == {"destination": "none"}
    with pytest.raises(ValueError, match="logging"):
        validate_environment_request(properties)
    corrected = deepcopy(properties)
    corrected.pop("appLogsConfiguration")
    template = infrastructure(manifest)
    environment = next(
        r for r in template["resources"] if r["type"] == "Microsoft.App/managedEnvironments"
    )
    assert environment["apiVersion"] == failed["api_version"] == "2024-03-01"
    assert environment["location"] == "northcentralus"
    assert environment["properties"] == corrected
    assert "appLogsConfiguration" not in environment["properties"]
    validate_bootstrap_logging(template)


@pytest.mark.parametrize(
    "logs",
    [
        None,
        {},
        {"destination": None},
        {"destination": ""},
        {"destination": "none"},
        {"destination": "log-analytics"},
        {"destination": "azure-monitor"},
    ],
)
def test_request_rejects_every_logging_substitution(manifest, logs):
    template = infrastructure(manifest)
    environment = next(
        r for r in template["resources"] if r["type"] == "Microsoft.App/managedEnvironments"
    )
    environment["properties"]["appLogsConfiguration"] = logs
    with pytest.raises(ValueError, match="logging"):
        validate_bootstrap_logging(template)


@pytest.mark.parametrize(
    "resource_type",
    [
        "Microsoft.OperationalInsights/workspaces",
        "Microsoft.Insights/components",
        "Microsoft.Insights/diagnosticSettings",
        "Microsoft.Insights/dataCollectionRules",
        "Microsoft.Compute/virtualMachines",
    ],
)
@pytest.mark.parametrize("nested", [False, True])
def test_rendered_inventory_rejects_paid_logging_or_extra_service(manifest, resource_type, nested):
    template = infrastructure(manifest)
    extra = {"type": resource_type, "apiVersion": "2024-01-01", "name": "unapproved"}
    if nested:
        template["resources"][0]["resources"] = [extra]
    else:
        template["resources"].append(extra)
    with pytest.raises(ValueError, match="resources"):
        validate_bootstrap_logging(template)


@pytest.mark.parametrize(
    "logs",
    [
        "absent",
        None,
        {},
        {"destination": None},
        {"destination": "none", "logAnalyticsConfiguration": None},
    ],
)
def test_readback_allows_no_sink_normalizations_without_claiming_api_acceptance(manifest, logs):
    observed = logging_evidence(manifest)
    if logs != "absent":
        observed["environment"]["properties"]["appLogsConfiguration"] = logs
    result = validate_logging_evidence(manifest, observed)
    assert result["logging_configuration"] == "no_persistent_destination"
    assert result["resource_provider_acceptance_proven_by_this_check"] is False


@pytest.mark.parametrize(
    "fault",
    [
        "workspace",
        "monitor",
        "unknown_destination",
        "empty_destination",
        "hidden_workspace",
        "dapr",
        "telemetry",
        "unknown_configuration",
        "inventory_scope",
        "incomplete_inventory",
        "missing_environment",
        "extra_workspace",
        "extra_diagnostic",
        "duplicate_environment",
        "wrong_environment",
        "wrong_region",
        "dedicated_profile",
        "missing_diagnostics",
        "export_diagnostics",
        "not_ready",
    ],
)
def test_readback_denies_logging_sinks_and_unverified_or_extra_resources(manifest, fault):
    observed = logging_evidence(manifest)
    props = observed["environment"]["properties"]
    if fault in {"workspace", "monitor", "unknown_destination", "empty_destination"}:
        props["appLogsConfiguration"] = {
            "destination": {
                "workspace": "log-analytics",
                "monitor": "azure-monitor",
                "unknown_destination": "future-sink",
                "empty_destination": "",
            }[fault]
        }
    if fault == "hidden_workspace":
        props["appLogsConfiguration"] = {
            "destination": None,
            "logAnalyticsConfiguration": {"customerId": "unexpected"},
        }
    if fault == "dapr":
        props["daprAIConnectionString"] = "unexpected-connection"
    if fault == "telemetry":
        props["openTelemetryConfiguration"] = {"logsConfiguration": {"destinations": ["paid"]}}
    if fault == "unknown_configuration":
        props["appLogsConfiguration"] = {"unexpectedExport": True}
    if fault == "inventory_scope":
        observed["resource_group_id"] = "/other/group"
    if fault == "incomplete_inventory":
        observed["inventory_complete"] = False
    if fault == "missing_environment":
        observed["resources"].clear()
    if fault in {"extra_workspace", "extra_diagnostic"}:
        kind = (
            "Microsoft.OperationalInsights/workspaces"
            if fault == "extra_workspace"
            else "Microsoft.Insights/diagnosticSettings"
        )
        observed["resources"].append(
            {"id": manifest["resource_group_id"] + "/providers/" + kind + "/extra", "type": kind}
        )
    if fault == "duplicate_environment":
        observed["resources"].append(observed["resources"][0])
    if fault == "wrong_environment":
        observed["environment"]["id"] = "/production/environment"
    if fault == "wrong_region":
        observed["environment"]["location"] = "eastus2"
    if fault == "dedicated_profile":
        props["workloadProfiles"][0]["workloadProfileType"] = "D4"
    if fault == "missing_diagnostics":
        observed.pop("diagnostic_settings")
    if fault == "export_diagnostics":
        observed["diagnostic_settings"] = [{"workspaceId": "/unexpected/workspace"}]
    if fault == "not_ready":
        props["provisioningState"] = "Waiting"
    with pytest.raises(ValueError):
        validate_logging_evidence(manifest, observed)


@pytest.mark.parametrize("paid", [False, True])
def test_logging_check_is_offline_and_does_not_open_execution_gates(
    manifest, tmp_path, monkeypatch, paid
):
    observed = logging_evidence(manifest)
    if paid:
        observed["environment"]["properties"]["appLogsConfiguration"] = {
            "destination": "log-analytics"
        }
    write_json(tmp_path / "run.json", manifest)
    write_json(tmp_path / "evidence.json", {"logging": observed})
    monkeypatch.syspath_prepend(str(ROOT / "scripts/azure"))
    spec = importlib.util.spec_from_file_location(
        "stage_cli_logging_test", ROOT / "scripts/azure/staging.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def external_call_forbidden(*args):
        pytest.fail("Logging configuration check must make no external calls")

    monkeypatch.setattr(module, "run", external_call_forbidden)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "staging.py",
            "logging-check",
            "--manifest",
            str(tmp_path / "run.json"),
            "--evidence",
            str(tmp_path / "evidence.json"),
            "--output",
            str(tmp_path / "receipt.json"),
        ],
    )
    if paid:
        with pytest.raises(ValueError, match="logging"):
            module.main()
        assert not (tmp_path / "receipt.json").exists()
    else:
        module.main()
        assert json.loads((tmp_path / "receipt.json").read_text())["inventory_checked"] is True
