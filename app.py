import json

import streamlit as st
from langgraph.types import Command

from graph import build_graph, initial_state


st.set_page_config(page_title="Lab 27 - HITL", page_icon="🧑‍⚖️", layout="wide")
st.title("🧑‍⚖️ Churn Risk Agent — Human-in-the-Loop")
st.caption("Agent đề xuất → policy routing → human approval → execute → audit trail")

if "graph" not in st.session_state:
    st.session_state.graph = build_graph()
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

with st.sidebar:
    st.header("Customer data")
    customer_id = st.text_input("Customer ID", "CUST-001")
    name = st.text_input("Tên", "Nguyễn An")
    monthly_spend = st.number_input("Monthly spend", min_value=0.0, value=750.0)
    tickets = st.number_input("Support tickets", min_value=0, value=3, step=1)
    inactive_days = st.number_input("Days since login", min_value=0, value=45, step=1)
    credit_limit = st.number_input("Credit limit", min_value=0, value=500, step=100)
    run = st.button("▶ Chạy agent", type="primary", use_container_width=True)

config = {"configurable": {"thread_id": st.session_state.thread_id}} if st.session_state.thread_id else None
if run:
    from uuid import uuid4
    st.session_state.thread_id = str(uuid4())
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    customer = {"customer_id": customer_id, "name": name, "monthly_spend": monthly_spend,
                "support_tickets": tickets, "days_since_login": inactive_days,
                "current_credit_limit": credit_limit}
    st.session_state.graph.invoke(initial_state(customer), config)
    st.rerun()

if not st.session_state.thread_id:
    st.info("Nhập dữ liệu ở thanh bên rồi bấm **Chạy agent**.")
    st.stop()

config = {"configurable": {"thread_id": st.session_state.thread_id}}
state = st.session_state.graph.get_state(config)
values = state.values

left, right = st.columns(2)
with left:
    st.subheader("Agent proposal")
    st.metric("Confidence", f"{values.get('confidence_score', 0):.0%}")
    st.write("**Action:**", values.get("proposed_action", "—"))
    st.write("**Reasoning:**", values.get("reasoning", "—"))
    st.write("**Route:**", "Human review" if values.get("route") == "human" else "Auto-execute")
with right:
    st.subheader("Execution")
    st.write(values.get("execution_result", "Workflow đang xử lý…"))
    if values.get("route") == "human" and not values.get("human_decision"):
        reviewer = st.text_input("Reviewer ID", "reviewer-001")
        edited = st.text_input("Edit action (để trống nếu approve)", "")
        c1, c2, c3 = st.columns(3)
        if c1.button("✅ Approve"):
            st.session_state.graph.update_state(config, {"human_decision": "approved", "reviewer_id": reviewer})
            st.session_state.graph.invoke(None, config)
            st.rerun()
        if c2.button("✏️ Edit & approve"):
            action = edited.strip() or values["proposed_action"]
            st.session_state.graph.update_state(config, {"human_decision": "edited", "edited_action": action, "reviewer_id": reviewer})
            st.session_state.graph.invoke(None, config)
            st.rerun()
        if c3.button("❌ Reject"):
            st.session_state.graph.update_state(config, {"human_decision": "rejected", "reviewer_id": reviewer})
            st.session_state.graph.invoke(None, config)
            st.rerun()

st.subheader("Audit trail")
st.json(values.get("audit_trail", []))
if values.get("audit_trail"):
    st.download_button("Tải audit JSON", json.dumps(values["audit_trail"], ensure_ascii=False, indent=2), "audit.json", "application/json")
