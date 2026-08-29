"""Produce concise, reproducible terminal evidence for Lab 27."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding="utf-8")
from graph import build_graph, initial_state

def cfg(thread_id):
    return {"configurable": {"thread_id": thread_id}}

graph = build_graph()
low_cfg = cfg("evidence-low")
low = graph.invoke(initial_state({"customer_id": "EVIDENCE-LOW", "monthly_spend": 100, "days_since_login": 0, "support_tickets": 0}), low_cfg)
print("[AUTO-EXECUTE]")
print(json.dumps({"action": low["proposed_action"], "confidence": low["confidence_score"], "route": low["route"], "result": low["execution_result"]}, ensure_ascii=False, indent=2))

high_cfg = cfg("evidence-high")
graph.invoke(initial_state({"customer_id": "EVIDENCE-HIGH", "monthly_spend": 900, "current_credit_limit": 500, "days_since_login": 2, "support_tickets": 0}), high_cfg)
pending = graph.get_state(high_cfg).values
print("[HITL-PENDING]")
print(json.dumps({"action": pending["proposed_action"], "confidence": pending["confidence_score"], "route": pending["route"], "human_decision": pending["human_decision"], "customer_id": pending["customer_id"], "execution_result": pending["execution_result"]}, ensure_ascii=False, indent=2))

graph.update_state(high_cfg, {"human_decision": "approved", "reviewer_id": "evidence-reviewer"})
done = graph.invoke(None, high_cfg)
print("[HITL-RESUMED]")
print(json.dumps({"decision": done["human_decision"], "reviewer_id": done["reviewer_id"], "result": done["execution_result"], "audit": done["audit_trail"][-1]}, ensure_ascii=False, indent=2))
