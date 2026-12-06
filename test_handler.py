import pytest
from decimal import Decimal
from handler import execute_action, handle_webhook

def test_reconcile_meter_events_default_payload():
    """Verifies primary reconciliation logic with standard payload."""
    payload = {
        "meter_id": "mtr_123456789",
        "billing_cycle_start": 1714521600,
        "billing_cycle_end": 1717200000,
        "tolerance_threshold_pct": 0.005,
        "raw_events": 10000,
        "stripe_reported": 9900
    }
    tenant_ctx = {"tenant_id": "org_abc"}
    result = execute_action("reconcile_meter_events", payload, tenant_ctx)
    
    assert result["status"] == "success"
    assert result["meter_id"] == "mtr_123456789"
    assert result["discrepancy_detected"] is True
    assert result["leakage_pct"] == 0.01
    assert len(result["reconciliation_checksum"]) == 64

def test_secondary_actions_edge_cases():
    """Tests secondary actions with B2B edge case values."""
    tenant_ctx = {"tenant_id": "org_xyz"}
    
    # Test billing leakage audit
    leakage = execute_action("detect_billing_leakage", {}, tenant_ctx)
    assert leakage["action"] == "billing_leakage_audit"
    assert leakage["risk_score"] == 0.12
    
    # Test sync usage threshold
    sync = execute_action("sync_usage_threshold_alerts", {}, tenant_ctx)
    assert sync["status"] == "synced"
    assert sync["alerts_active"] is True

def test_handle_webhook_stripe_event():
    """Verifies webhook classification for payment failure and meter events."""
    tenant_ctx = {"tenant_id": "org_123"}
    
    # Test payment failed with insufficient funds
    payload_fail = {
        "data": {"object": {"last_payment_error": {"decline_code": "insufficient_funds"}}}
    }
    res1 = handle_webhook("invoice.payment_failed", payload_fail, tenant_ctx)
    assert res1["handled"] is True
    assert res1["details"]["window_hours"] == 24
    
    # Test meter summary finalized
    payload_meter = {"meter_id": "mtr_999", "raw_events": 100, "stripe_reported": 100}
    res2 = handle_webhook("meter.event_summary_finalized", payload_meter, tenant_ctx)
    assert res2["handled"] is True
    assert res2["details"]["discrepancy_detected"] is False

def test_boundary_and_invalid_resilience():
    """Tests resilience against zero values and unknown actions."""
    tenant_ctx = {"tenant_id": "org_000"}
    
    # Zero raw events (division by zero protection)
    payload_zero = {"raw_events": 0, "stripe_reported": 0}
    res_zero = execute_action("reconcile_meter_events", payload_zero, tenant_ctx)
    assert res_zero["leakage_pct"] == 0.0
    
    # Unknown action
    res_unknown = execute_action("unknown_action_type", {}, tenant_ctx)
    assert res_unknown["status"] == "unknown_action"
    
    # Invalid payload type
    with pytest.raises(ValueError, match="Invalid payload format"):
        execute_action("reconcile_meter_events", "not_a_dict", tenant_ctx)

def test_reconciliation_precision():
    """Verifies precision handling in reconciliation logic."""
    payload = {
        "meter_id": "mtr_prec",
        "raw_events": 1000,
        "stripe_reported": 1005,
        "tolerance_threshold_pct": 0.004
    }
    result = execute_action("reconcile_meter_events", payload, {})
    # 5/1000 = 0.005. 0.005 > 0.004 threshold
    assert result["discrepancy_detected"] is True
    assert result["leakage_pct"] == 0.005