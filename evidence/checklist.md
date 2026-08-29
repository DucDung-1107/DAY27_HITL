# Evidence checklist

| Hạng mục | Bằng chứng | Kết quả |
|---|---|---|
| State xuyên suốt/interrupted | `terminal_demo.txt` | Customer ID còn lại ở pending/resume |
| Agent reasoning | `terminal_demo.txt` | Có action, confidence, route, result |
| Hard rule | `terminal_demo.txt` | `increase_credit_limit` vào HITL dù 0.99 |
| Auto-execute | `terminal_demo.txt` | `send_email` route `auto` |
| Interrupt trước high-risk | `terminal_demo.txt` | Pending trước execution |
| Approve/resume | `terminal_demo.txt` | Có reviewer và execution result |
| Streamlit UI | `streamlit_ui_evidence.svg` | Proposal + Approve/Reject/Edit |
| Audit schema/append | `terminal_demo.txt`, `terminal_pytest.txt` | Đủ field, append history pass |
