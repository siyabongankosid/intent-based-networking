from intent_parser import parse_intent

from intent_parser import parse_intent
from policy_validator import validate_policy
from deployment_manager import dry_run
from audit_logger import log_event

import json


def main():

    print("=" * 55)
    print("       INTENT-BASED NETWORKING SYSTEM")
    print("=" * 55)

    # Initialize audit information
    user_intent = input("\nEnter a network instruction: ")

    policy = None
    validation_result = "NOT_VALIDATED"
    approval_decision = "NOT_REQUESTED"
    deployment_status = "NOT_DEPLOYED"

    if not user_intent.strip():
        print("\nERROR: No instruction provided.")
        return

    try:

        # Step 1: AI interprets administrator instruction
        print("\n[1/4] Sending instruction to AI...")

        policy = parse_intent(user_intent)

        print("\n[2/4] AI-generated policy:")
        print(json.dumps(policy, indent=4))

        # Step 2: Validate generated policy
        print("\n[3/4] Validating policy...")

        valid, messages = validate_policy(policy)

        for message in messages:
            print("-", message)

        if not valid:

            validation_result = "REJECTED"

            print("\nRESULT: POLICY REJECTED")
            print("The policy will NOT be deployed.")

            deployment_status = "REJECTED"

            return

        validation_result = "VALID"

        print("\nRESULT: POLICY APPROVED")
        print("The policy passed all validation checks.")

        # Step 3: Generate firewall commands without execution
        dry_run(policy)

        # Step 4: Request administrator approval
        print("\n=== HUMAN APPROVAL ===")

        approval = input(
            "\nDo you approve this policy for deployment? (yes/no): "
        ).strip().lower()

        if approval == "yes":

            approval_decision = "YES"
            deployment_status = "AUTHORIZED_NOT_DEPLOYED"

            print("\nHUMAN APPROVAL GRANTED")
            print("Policy is authorized for deployment.")
            print("Deployment execution is not enabled yet.")

        else:

            approval_decision = "NO"
            deployment_status = "CANCELLED"

            print("\nDEPLOYMENT CANCELLED")
            print("No network changes have been made.")

    except Exception as error:

        validation_result = (
            "ERROR" if policy is None else validation_result
        )

        deployment_status = "ERROR"

        print("\nSYSTEM ERROR:", error)
        print("No network changes have been made.")

    finally:

        # Record this execution in the audit log
        try:

            log_event(
                user_intent=user_intent,
                policy=policy,
                validation_result=validation_result,
                approval_decision=approval_decision,
                deployment_status=deployment_status
            )

        except Exception as log_error:

            print("\nAUDIT LOG ERROR:", log_error)


if __name__ == "__main__":
    main()
