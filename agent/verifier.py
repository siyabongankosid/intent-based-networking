# Verifier
# Checks real connectivity inside Mininet against the intended policy.

HOST_IPS = {
    "student": "10.0.0.10",
    "teacher": "10.0.0.20",
    "portal": "10.0.0.30",
    "exam": "10.0.0.40",
}


def ping_succeeds(net, source, destination):
    host = net.get(source)
    output = host.cmd(f"ping -c 2 -W 1 {HOST_IPS[destination]}")

    for line in output.splitlines():
        if "packet loss" in line:
            return "100% packet loss" not in line

    # No readable result: treat as unreachable
    return False


def verify_policy(net, policy):
    results = []

    for rule in policy["rules"]:
        expected = "reachable" if rule["action"] == "allow" else "blocked"
        reachable = ping_succeeds(net, rule["source"], rule["destination"])
        actual = "reachable" if reachable else "blocked"

        results.append({
            "source": rule["source"],
            "destination": rule["destination"],
            "expected": expected,
            "actual": actual,
            "passed": expected == actual,
        })

    return all(r["passed"] for r in results), results
