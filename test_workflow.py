import json

from graph import AUDIT_FILE, build_graph, initial_state


def config(thread_id):
    return {"configurable": {"thread_id": thread_id}}


def test_low_risk_auto_executes():
    graph = build_graph()
    result = graph.invoke(initial_state({"customer_id": "low", "days_since_login": 0, "support_tickets": 0, "monthly_spend": 100}), config("low"))
    assert "Đã tự động thực hiện" in result["execution_result"]
    assert result["audit_trail"][0]["decision"] == "auto_approved"
    assert result["audit_trail"][0]["action"] == "send_email"


def test_high_risk_pauses_then_approves():
    graph = build_graph()
    cfg = config("high")
    graph.invoke(initial_state({"customer_id": "high", "days_since_login": 2, "support_tickets": 0, "monthly_spend": 900, "current_credit_limit": 500}), cfg)
    paused = graph.get_state(cfg).values
    assert paused["route"] == "human"
    graph.update_state(cfg, {"human_decision": "approved", "reviewer_id": "qa"})
    result = graph.invoke(None, cfg)
    assert "Đã thực hiện sau human review" in result["execution_result"]
    assert result["audit_trail"][0]["reviewer_id"] == "qa"


def test_audit_file_appends_entries(tmp_path, monkeypatch):
    monkeypatch.setattr("graph.AUDIT_FILE", tmp_path / "audit_log.json")
    graph = build_graph()
    for thread_id in ("first", "second"):
        cfg = config(thread_id)
        graph.invoke(initial_state({"customer_id": thread_id, "days_since_login": 0, "support_tickets": 0, "monthly_spend": 100}), cfg)
    assert len(json.loads((tmp_path / "audit_log.json").read_text(encoding="utf-8"))) == 2


def test_low_confidence_requires_human():
    graph = build_graph()
    cfg = config("medium")
    graph.invoke(initial_state({"customer_id": "medium", "days_since_login": 60, "support_tickets": 0, "monthly_spend": 100}), cfg)
    assert graph.get_state(cfg).values["route"] == "human"
