
import json

# Hosts available in our simulated university network
ALLOWED_HOSTS = {
    "student",
    "teacher",
    "portal",
    "exam"
}

# Actions our firewall system supports
ALLOWED_ACTIONS = {
    "allow",
    "block"
}


def validate_policy(policy):

    errors = []

    # Check that the AI returned a dictionary
    if not isinstance(policy, dict):
        return False, ["Policy must be a JSON object."]

    # Check whether clarification is required
    if policy.get("needs_clarification") is True:
        question = policy.get(
            "clarification_question",
            "The instruction is unclear."
        )
        errors.append(f"Clarification required: {question}")

    # Check that rules exist
    rules = policy.get("rules")

    if not isinstance(rules, list) or not rules:
        errors.append("Policy must contain at least one rule.")
        return False, errors

    # Validate every individual rule
    for index, rule in enumerate(rules, start=1):

        if not isinstance(rule, dict):
            errors.append(f"Rule {index} must be an object.")
            continue

        source = rule.get("source")
        destination = rule.get("destination")
        action = rule.get("action")

        if source not in ALLOWED_HOSTS:
            errors.append(
                f"Rule {index}: Invalid source host '{source}'."
            )

        if destination not in ALLOWED_HOSTS:
            errors.append(
                f"Rule {index}: Invalid destination host '{destination}'."
            )

        if action not in ALLOWED_ACTIONS:
            errors.append(
                f"Rule {index}: Invalid action '{action}'."
            )

    # Check for conflicting rules (same source and destination, different action)
    seen = {}

    for index, rule in enumerate(rules, start=1):
        if not isinstance(rule, dict):
            continue

        pair = (rule.get("source"), rule.get("destination"))
        action = rule.get("action")

        if pair in seen and seen[pair] != action:
            errors.append(
                f"Rule {index}: Conflicts with an earlier rule for "
                f"{pair[0]} -> {pair[1]} (both allow and block requested)."
            )
        else:
            seen.setdefault(pair, action)

    # Policy is valid only if no errors were found
    if errors:
        return False, errors

    return True, ["All policy rules passed validation."]



if __name__ == "__main__":

    test_policies = {
        "Valid policy": {
            "rules": [
                {
                    "source": "student",
                    "destination": "exam",
                    "action": "block"
                }
            ],
            "needs_clarification": False,
            "clarification_question": ""
        },

        "Unknown host": {
            "rules": [
                {
                    "source": "hacker",
                    "destination": "exam",
                    "action": "block"
                }
            ],
            "needs_clarification": False,
            "clarification_question": ""
        },

        "Invalid action": {
            "rules": [
                {
                    "source": "student",
                    "destination": "exam",
                    "action": "redirect"
                }
            ],
            "needs_clarification": False,
            "clarification_question": ""
        },

        "Ambiguous instruction": {
            "rules": [
                {
                    "source": "student",
                    "destination": "exam",
                    "action": "block"
                }
            ],
            "needs_clarification": True,
            "clarification_question": "Which students should be blocked?"
        }
    }

    print("=== POLICY VALIDATION TESTS ===")

    for name, policy in test_policies.items():

        valid, messages = validate_policy(policy)

        print(f"\nTest: {name}")
        print("Result:", "VALID" if valid else "REJECTED")

        for message in messages:
            print("-", message)

