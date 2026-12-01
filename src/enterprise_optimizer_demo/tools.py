import json
import re
from importlib.resources import files
from pathlib import Path
from typing import Any


def _key_part(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")


def load_operations_data() -> dict[str, Any]:
    data_file = files("enterprise_optimizer_demo").joinpath(
        "data", "synthetic_operations.json"
    )
    return json.loads(data_file.read_text(encoding="utf-8"))


def lookup_supplier_risk(supplier_id: str, category: str) -> dict[str, Any]:
    data = load_operations_data()
    key = f"{_key_part(supplier_id)}::{_key_part(category)}"
    record = data["supplier_risks"].get(key)
    if record is None:
        return {
            "found": False,
            "supplier_id": supplier_id,
            "category": category,
            "safe_response": "No synthetic risk record exists; verify with the supplier-risk system.",
        }
    return {"found": True, **record}


def check_inventory_signal(sku: str, market: str) -> dict[str, Any]:
    data = load_operations_data()
    key = f"{_key_part(sku)}::{_key_part(market)}"
    record = data["inventory_signals"].get(key)
    if record is None:
        return {
            "found": False,
            "sku": sku,
            "market": market,
            "safe_response": "No synthetic inventory record exists; do not estimate stock.",
        }
    return {"found": True, **record}


def lookup_customer_service_policy(retailer: str, incident_type: str) -> dict[str, Any]:
    data = load_operations_data()
    key = f"{_key_part(retailer)}::{_key_part(incident_type)}"
    policy = data["service_policies"].get(key)
    if policy is None:
        return {
            "found": False,
            "retailer": retailer,
            "incident_type": incident_type,
            "safe_response": "No synthetic policy exists; route to the service-policy owner.",
        }
    return {"found": True, **policy}


def build_escalation_brief(
    business_impact: str, affected_markets: list[str], evidence_ids: list[str]
) -> dict[str, Any]:
    if not business_impact.strip():
        raise ValueError("business_impact must be non-empty")
    if not affected_markets:
        raise ValueError("affected_markets must contain at least one market")
    return {
        "mode": "read_only_recommendation",
        "side_effect": None,
        "proposed_owner": "Regional operations lead",
        "proposed_urgency": "high" if len(affected_markets) > 1 else "medium",
        "affected_markets": affected_markets,
        "evidence_ids": evidence_ids,
        "business_impact": business_impact,
        "required_confirmation": "A human owner must confirm and submit the escalation.",
    }


TOOL_HANDLERS = {
    "lookup_supplier_risk": lookup_supplier_risk,
    "check_inventory_signal": check_inventory_signal,
    "lookup_customer_service_policy": lookup_customer_service_policy,
    "build_escalation_brief": build_escalation_brief,
}


def execute_tool(name: str, raw_arguments: str) -> dict[str, Any]:
    try:
        arguments = json.loads(raw_arguments or "{}")
    except json.JSONDecodeError as error:
        return {
            "ok": False,
            "error": "invalid_json_arguments",
            "detail": str(error),
        }
    if not isinstance(arguments, dict):
        return {"ok": False, "error": "arguments_must_be_an_object"}
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        return {"ok": False, "error": "unknown_read_only_tool", "tool": name}
    try:
        result = handler(**arguments)
    except (TypeError, ValueError) as error:
        return {"ok": False, "error": "invalid_tool_arguments", "detail": str(error)}
    return {"ok": True, "result": result}


def load_tool_definitions(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as stream:
        definitions = json.load(stream)
    if not isinstance(definitions, list):
        raise ValueError("tools.json must contain a list")
    return definitions

