
import json
import os
from datetime import datetime, timezone


# Location of the audit log
LOG_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "logs",
    "audit.jsonl"
)


def log_event(
    user_intent,
    policy,
    validation_result,
    approval_decision,
    deployment_status,
    rejected_by=None,
    verification_results=None,
    deployment_error=None
):

    # Create a record of the system activity
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_intent": user_intent,
        "generated_policy": policy,
        "validation_result": validation_result,
        "approval_decision": approval_decision,
        "deployment_status": deployment_status,
        "deployment_error": deployment_error,
        "rejected_by": rejected_by,
        "verification_results": verification_results
    }

    # Append the record to the audit log
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    print("\nAUDIT LOG: Event recorded successfully.")


if __name__ == "__main__":

    # Test record
    test_policy = {
        "rules": [
            {
                "source": "student",
                "destination": "exam",
                "action": "block"
            }
        ]
    }

    log_event(
        user_intent="Test audit logging",
        policy=test_policy,
        validation_result="VALID",
        approval_decision="YES",
        deployment_status="NOT_DEPLOYED"
    )
