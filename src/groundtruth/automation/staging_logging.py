"""Staging logging policy: omit persistence configuration and inspect live readback."""

from collections import Counter

from groundtruth.automation.deployment import require

BOOTSTRAP_TYPES = {
    "Microsoft.Authorization/roleDefinitions": 1,
    "Microsoft.ManagedIdentity/userAssignedIdentities": 3,
    "Microsoft.App/managedEnvironments": 1,
    "Microsoft.ContainerRegistry/registries": 1,
    "Microsoft.Storage/storageAccounts": 1,
    "Microsoft.Storage/storageAccounts/tableServices/tables": 1,
}


def validate_environment_request(properties):
    require(
        properties
        == {"workloadProfiles": [{"name": "Consumption", "workloadProfileType": "Consumption"}]},
        "Staging environment must omit logging configuration and unapproved properties",
    )


def validate_bootstrap_logging(template):
    resources = template["resources"]
    require(
        Counter(r["type"] for r in resources) == BOOTSTRAP_TYPES
        and all("resources" not in r for r in resources),
        "Unapproved staging resources: logging sinks/additional services are forbidden",
    )
    environment = next(r for r in resources if r["type"] == "Microsoft.App/managedEnvironments")
    require(environment["apiVersion"] == "2024-03-01", "Unapproved staging environment API")
    validate_environment_request(environment["properties"])


def validate_logging_evidence(m, evidence):
    """Configuration/inventory check only; never creates resources or proves API acceptance."""
    require(isinstance(evidence, dict), "Actual staging logging readback required")
    environment = evidence.get("environment", {})
    require(isinstance(environment, dict), "Actual staging logging environment readback required")
    require(
        environment.get("id", "").lower() == m["environment_id"].lower()
        and environment.get("location", "").replace(" ", "").lower() == m["region"],
        "Wrong staging logging environment/region",
    )
    properties = environment.get("properties", {})
    require(isinstance(properties, dict), "Actual staging logging environment properties required")
    require(properties.get("provisioningState") == "Succeeded", "Staging environment not ready")
    profiles = properties.get("workloadProfiles", [])
    require(
        isinstance(profiles, list)
        and len(profiles) == 1
        and isinstance(profiles[0], dict)
        and profiles[0].get("name") == "Consumption"
        and profiles[0].get("workloadProfileType") == "Consumption",
        "Unexpected staging workload profile in logging readback",
    )
    logs = properties.get("appLogsConfiguration")
    require(logs is None or isinstance(logs, dict), "Unexpected staging logging configuration")
    if logs is not None:
        # A service may normalize an omitted request to null/empty/"none" on readback.
        # These are readback forms only, never allowed request substitutions.
        require(
            set(logs) <= {"destination", "logAnalyticsConfiguration"}
            and logs.get("destination") in (None, "none")
            and logs.get("logAnalyticsConfiguration") in (None, {}),
            "Persistent or unknown staging logging destination/configuration",
        )
    require(
        not any(
            properties.get(key)
            for key in (
                "daprAIConnectionString",
                "daprAIInstrumentationKey",
                "appInsightsConfiguration",
                "openTelemetryConfiguration",
                "logAnalyticsConfiguration",
                "azureMonitorConfiguration",
            )
        ),
        "Unapproved staging monitoring connection/configuration",
    )
    require(
        evidence.get("diagnostic_settings") == [],
        "Actual empty staging diagnostic-settings readback required",
    )
    require(
        evidence.get("resource_group_id") == m["resource_group_id"]
        and evidence.get("inventory_complete") is True
        and isinstance(evidence.get("resources"), list),
        "Complete actual staging resource inventory required for logging check",
    )
    root = m["resource_group_id"] + "/providers/"
    known = {
        m["environment_id"]: "Microsoft.App/managedEnvironments",
        m["app_id"]: "Microsoft.App/containerApps",
        m["registry_id"]: "Microsoft.ContainerRegistry/registries",
        m["table_id"]: "Microsoft.Storage/storageAccounts",
        m["table_id"] + "/tableServices/default": "Microsoft.Storage/storageAccounts/tableServices",
        m["table_id"]
        + "/tableServices/default/tables/StageSubmissions": "Microsoft.Storage/storageAccounts/tableServices/tables",
    }
    for name in ("runtime", "deploy", "janitor"):
        known[
            root + "Microsoft.ManagedIdentity/userAssignedIdentities/" + name + "-" + m["run_id"]
        ] = "Microsoft.ManagedIdentity/userAssignedIdentities"
    allowed = {(key.lower(), value.lower()) for key, value in known.items()}
    actual = set()
    for resource in evidence["resources"]:
        require(isinstance(resource, dict), "Invalid staging logging inventory entry")
        key = (resource.get("id", "").lower(), resource.get("type", "").lower())
        require(key in allowed, "Unapproved staging resource, logging sink or service in inventory")
        require(key not in actual, "Duplicate staging logging inventory entry")
        actual.add(key)
    require(
        (m["environment_id"].lower(), "microsoft.app/managedenvironments") in actual,
        "Actual staging environment missing from logging inventory",
    )
    return {
        "logging_configuration": "no_persistent_destination",
        "inventory_checked": True,
        "resource_provider_acceptance_proven_by_this_check": False,
    }
