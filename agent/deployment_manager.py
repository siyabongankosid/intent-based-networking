import json


# Deployment Manager
# Converts validated policies into safe firewall commands.
# DRY-RUN ONLY: No commands are executed.

ALLOWED_HOSTS = {
    "student": "10.0.0.10",
    "teacher": "10.0.0.20",
    "portal": "10.0.0.30",
    "exam": "10.0.0.40"
}

ALLOWED_ACTIONS = {
    "block": "DROP",
    "allow": "ACCEPT"
}

REQUIRED_RULE_FIELDS = {
    "source",
    "destination",
    "action"
}


def validate_policy(policy):
    """
    Independently validates a policy before command generation.

    Raises ValueError if the policy is unsafe or malformed.
    """

    # 1. Check policy structure
    if not isinstance(policy, dict):
        raise ValueError("Policy must be a dictionary.")

    # 2. Check clarification status
    needs_clarification = policy.get("needs_clarification", False)

    if not isinstance(needs_clarification, bool):
        raise ValueError(
            "The needs_clarification field must be a boolean."
        )

    if needs_clarification:
        raise ValueError(
            "Policy requires clarification and cannot be deployed."
        )

    # 3. Check rules
    rules = policy.get("rules")

    if not isinstance(rules, list) or not rules:
        raise ValueError(
            "Policy must contain at least one rule."
        )

    # Store validated rules before generating commands.
    validated_rules = []

    # Track actions to detect contradictions.
    seen_actions = {}

    for index, rule in enumerate(rules, start=1):

        # 4. Check rule structure
        if not isinstance(rule, dict):
            raise ValueError(
                f"Rule {index}: Rule must be a dictionary."
            )

        # 5. Check required fields
        if set(rule.keys()) != REQUIRED_RULE_FIELDS:
            raise ValueError(
                f"Rule {index}: Rule must contain exactly "
                "source, destination and action."
            )

        source = rule["source"]
        destination = rule["destination"]
        action = rule["action"]

        # 6. Check field data types
        if not isinstance(source, str):
            raise ValueError(
                f"Rule {index}: Source must be a string."
            )

        if not isinstance(destination, str):
            raise ValueError(
                f"Rule {index}: Destination must be a string."
            )

        if not isinstance(action, str):
            raise ValueError(
                f"Rule {index}: Action must be a string."
            )

        # 7. Check source host
        if source not in ALLOWED_HOSTS:
            raise ValueError(
                f"Rule {index}: Unknown source host '{source}'."
            )

        # 8. Check destination host
        if destination not in ALLOWED_HOSTS:
            raise ValueError(
                f"Rule {index}: Unknown destination host "
                f"'{destination}'."
            )

        # 9. Restrict deployment to examination server
        if destination != "exam":
            raise ValueError(
                f"Rule {index}: Only the exam server is supported."
            )

        # 10. Check firewall action
        if action not in ALLOWED_ACTIONS:
            raise ValueError(
                f"Rule {index}: Unsupported firewall action "
                f"'{action}'."
            )

        # 11. Detect contradictory rules
        rule_key = (source, destination)

        if rule_key in seen_actions:

            previous_action = seen_actions[rule_key]

            if previous_action != action:
                raise ValueError(
                    f"Rule {index}: Contradictory policy detected. "
                    f"{source} cannot be both "
                    f"{previous_action} and {action} for {destination}."
                )

        else:
            seen_actions[rule_key] = action

        validated_rules.append({
            "source": source,
            "destination": destination,
            "action": action
        })

    return validated_rules


def generate_commands(policy):
    """
    Validates the entire policy before generating commands.

    Does not execute firewall commands.
    """

    validated_rules = validate_policy(policy)

    # Commands are generated only after every rule passes.
    commands = []

    for rule in validated_rules:

        source_ip = ALLOWED_HOSTS[rule["source"]]

        firewall_action = ALLOWED_ACTIONS[rule["action"]]

        command = (
            f"exam iptables -A IBN_POLICY "
            f"-s {source_ip} "
            f"-j {firewall_action}"
        )

        commands.append(command)

    return commands


def dry_run(policy):

    print("\n=== DEPLOYMENT DRY-RUN ===")

    try:

        commands = generate_commands(policy)

        print("\nThe following commands WOULD be executed:\n")

        for command in commands:
            print(command)

        print("\nDRY-RUN COMPLETE")
        print("No firewall rules have been applied.")

    except ValueError as error:

        print("\nDEPLOYMENT PLAN REJECTED")
        print(error)

        return False

    return True


if __name__ == "__main__":

    example_policy = {
        "rules": [
            {
                "source": "student",
                "destination": "exam",
                "action": "block"
            },
            {
                "source": "teacher",
                "destination": "exam",
                "action": "allow"
            },
            {
                "source": "portal",
                "destination": "exam",
                "action": "allow"
            }
        ]
    }

    dry_run(example_policy)
