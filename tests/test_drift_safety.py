import sys
from unittest.mock import patch

sys.path.insert(0, "agent")
sys.path.insert(0, "network")

import ibn_graph


result = {
    "deployment_commands": ["test command"],
    "user_intent": "Block unauthorized access to exam.",
    "policy": {"rules": []}
}

unexpected_report = {
    "drifted": True,
    "missing": [],
    "unexpected": [("10.0.0.99", "ACCEPT")],
    "modified": [],
    "jump_present": True
}

audit_events = []

def fake_log_event(**kwargs):
    audit_events.append(kwargs)


with patch.object(ibn_graph, "detect_drift", return_value=unexpected_report), \
     patch.object(ibn_graph, "log_event", side_effect=fake_log_event), \
     patch.object(ibn_graph, "deploy_commands") as mock_deploy, \
     patch("builtins.input", side_effect=["fix", "quit"]):

     ibn_graph.drift_loop(
         net=type("FakeNet", (), {"get": lambda self, name: object()})(),
         result=result
     )
assert mock_deploy.call_count == 0, "Unexpected rules must prevent deployment."

assert len(audit_events) == 1, "A blocked repair must be audited."

assert audit_events[0]["deployment_status"] == "REPAIR_BLOCKED_UNEXPECTED_RULE"

assert audit_events[0]["approval_decision"] == "no"

assert audit_events[0]["verification_results"] == []

print("PASS: Unexpected rules prevent automatic redeployment.")
print("PASS: Blocked repair is recorded in the audit log.")
print("PASS: No deployment was attempted.")
