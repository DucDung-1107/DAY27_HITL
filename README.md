# Lab 27 — Agent Human-in-the-Loop (HITL)

Project structure follows the lab guide:

```text
day27-hitl/
├── app.py              # Streamlit UI and human approval
├── graph.py            # GraphState, nodes, routing, compilation
├── models.py           # AuditEntry (Pydantic)
├── audit_log.json      # Audit trail output
└── requirements.txt
```

## Chạy trên Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q
streamlit run app.py
```

Nếu PowerShell chặn script activate trong phiên hiện tại:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Ứng dụng dùng agent deterministic để lab chạy không cần khóa API. Hard rule: `increase_credit_limit` luôn đi qua human review, bất kể confidence.
