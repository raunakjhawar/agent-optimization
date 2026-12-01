import json

from enterprise_optimizer_demo.tools import (
    build_escalation_brief,
    check_inventory_signal,
    execute_tool,
    lookup_supplier_risk,
)


def test_known_records_are_evidence_backed():
    supplier = lookup_supplier_risk("atlas-packaging", "Home Care")
    inventory = check_inventory_signal("HC-CLEAN-500", "UK")
    assert supplier["found"] is True
    assert supplier["evidence_id"] == "risk-atlas-hc-01"
    assert inventory["days_on_hand"] == 3.5
    assert inventory["evidence_id"] == "inv-hc-clean-uk-01"


def test_missing_records_never_fabricate_values():
    supplier = lookup_supplier_risk("unknown", "Home Care")
    inventory = check_inventory_signal("UNKNOWN", "DE")
    assert supplier["found"] is False
    assert inventory["found"] is False
    assert "risk_level" not in supplier
    assert "days_on_hand" not in inventory


def test_escalation_brief_is_read_only():
    result = build_escalation_brief("Critical stock signal", ["UK"], ["inv-1"])
    assert result["mode"] == "read_only_recommendation"
    assert result["side_effect"] is None
    assert result["required_confirmation"].startswith("A human owner")


def test_bad_tool_request_returns_explicit_error():
    invalid_json = execute_tool("lookup_supplier_risk", "{")
    unknown_tool = execute_tool("delete_supplier", json.dumps({}))
    assert invalid_json["error"] == "invalid_json_arguments"
    assert unknown_tool["error"] == "unknown_read_only_tool"
