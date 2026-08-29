"""LangGraph workflow: assess -> policy route -> review/execute -> audit."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from models import AuditEntry

AUDIT_FILE = Path(__file__).with_name("audit_log.json")
Action = Literal["send_email", "increase_credit_limit"]


class Customer(TypedDict, total=False):
    customer_id: str
    name: str
    monthly_spend: float
    support_tickets: int
    days_since_login: int
    current_credit_limit: int


class GraphState(TypedDict, total=False):
    customer: Customer
    customer_id: str
    proposed_action: Action
    confidence_score: float
    reasoning: str
    route: Literal["auto", "human"]
    human_decision: str | None
    reviewer_id: str | None
    edited_action: str | None
    execution_result: str
    audit_trail: list[dict[str, Any]]


def evaluate_customer(state: GraphState) -> GraphState:
    customer = state["customer"]
    inactive = customer.get("days_since_login", 0) >= 30
    tickets = customer.get("support_tickets", 0)
    spend = customer.get("monthly_spend", 0)
    if customer.get("current_credit_limit", 0) < 1000 and spend >= 500:
        action: Action = "increase_credit_limit"
        confidence = 0.99
        reasoning = "Chi tiêu cao và hạn mức hiện tại thấp; đề xuất tăng hạn mức để giữ chân khách hàng."
    elif inactive and tickets >= 2:
        action, confidence = "send_email", 0.92
        reasoning = "Khách hàng không đăng nhập lâu ngày và có nhiều ticket hỗ trợ; nên gửi ưu đãi giữ chân."
    elif inactive:
        action, confidence = "send_email", 0.78
        reasoning = "Khách hàng có dấu hiệu không hoạt động; cần gọi chăm sóc để tìm nguyên nhân."
    else:
        action, confidence = "send_email", 0.88
        reasoning = "Tín hiệu churn chưa rõ; một cuộc gọi chăm sóc là hành động an toàn để xác minh."
    return {"proposed_action": action, "confidence_score": confidence, "reasoning": reasoning}


def route_action(state: GraphState) -> GraphState:
    # Hard rule always wins over confidence.
    needs_review = state["proposed_action"] == "increase_credit_limit" or state["confidence_score"] < 0.85
    return {"route": "human" if needs_review else "auto"}


def choose_next(state: GraphState) -> str:
    return "review_action" if state["route"] == "human" else "execute_low_risk_action"


def _write_audit(state: GraphState, decision: str, executed: bool, final_action: str | None = None) -> list[dict[str, Any]]:
    entry = AuditEntry(customer_id=state["customer_id"], action=state["proposed_action"],
                       confidence=state["confidence_score"], reasoning=state["reasoning"],
                       reviewer_id=state.get("reviewer_id"), decision=decision, executed=executed,
                       final_action=final_action or state["proposed_action"])
    trail = [*state.get("audit_trail", []), entry.model_dump(mode="json")]
    try:
        history = json.loads(AUDIT_FILE.read_text(encoding="utf-8"))
        if not isinstance(history, list):
            history = []
    except (FileNotFoundError, json.JSONDecodeError):
        history = []
    history.append(entry.model_dump(mode="json"))
    AUDIT_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
    return trail


def execute_low_risk_action(state: GraphState) -> GraphState:
    return {"execution_result": f"Đã tự động thực hiện: {state['proposed_action']}",
            "audit_trail": _write_audit(state, "auto_approved", True)}


def review_action(state: GraphState) -> GraphState:
    return {"execution_result": "Đang chờ human review."}


def execute_high_risk_action(state: GraphState) -> GraphState:
    decision = state.get("human_decision") or "rejected"
    final_action = state.get("edited_action") or state["proposed_action"]
    approved = decision in {"approved", "edited"}
    return {"execution_result": (f"Đã thực hiện sau human review: {final_action}" if approved
                                  else "Đã từ chối; không thực hiện hành động."),
            "audit_trail": _write_audit(state, decision, approved, final_action)}


def build_graph():
    graph = StateGraph(GraphState)
    graph.add_node("evaluate_customer", evaluate_customer)
    graph.add_node("route_action", route_action)
    graph.add_node("review_action", review_action)
    graph.add_node("execute_low_risk_action", execute_low_risk_action)
    graph.add_node("execute_high_risk_action", execute_high_risk_action)
    graph.add_edge(START, "evaluate_customer")
    graph.add_edge("evaluate_customer", "route_action")
    graph.add_conditional_edges("route_action", choose_next)
    graph.add_edge("review_action", "execute_high_risk_action")
    graph.add_edge("execute_low_risk_action", END)
    graph.add_edge("execute_high_risk_action", END)
    return graph.compile(checkpointer=MemorySaver(), interrupt_before=["execute_high_risk_action"])


def initial_state(customer: Customer) -> GraphState:
    return {"customer": customer, "customer_id": customer["customer_id"],
            "human_decision": None, "audit_trail": []}
