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


def generate_commands(policy):

    commands = []

    if not isinstance(policy, dict):
        raise ValueError("Policy must be a dictionary.")

    rules = policy.get("rules")

    if not isinstance(rules, list) or not rules:
        raise ValueError("Policy must contain at least one rule.")

    for index, rule in enumerate(rules, start=1):

        source = rule.get("source")
        destination = rule.get("destination")
        action = rule.get("action")

        # Check that the source host exists
        if source not in ALLOWED_HOSTS:
            raise ValueError(
                f"Rule {index}: Unknown source host."
            )

        # This deployment version manages the exam server only
        if destination != "exam":
            raise ValueError(
                f"Rule {index}: Only the exam server is supported."
            )

        # Check that the firewall action is supported
        if action not in ALLOWED_ACTIONS:
            raise ValueError(
                f"Rule {index}: Unsupported firewall action."
            )

        source_ip = ALLOWED_HOSTS[source]

        firewall_action = ALLOWED_ACTIONS[action]

        # Generate the command for the exam host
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
