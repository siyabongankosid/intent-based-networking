# Drift Detector
# Compares the deployed policy with the real iptables rules inside exam.

CHAIN = "IBN_POLICY"


def expected_rules(commands):
    # "exam iptables -A IBN_POLICY -s 10.0.0.10 -j DROP" -> ("10.0.0.10", "DROP")
    rules = []
    for command in commands:
        parts = command.split()
        source = parts[parts.index("-s") + 1]
        action = parts[parts.index("-j") + 1]
        rules.append((source, action))
    return rules


def actual_rules(net):
    exam = net.get("exam")
    output = exam.cmd(f"iptables -S {CHAIN}")
    rules = []
    for line in output.splitlines():
        if line.startswith(f"-A {CHAIN} "):
            parts = line.split()
            if "-s" in parts and "-j" in parts:
                source = parts[parts.index("-s") + 1].split("/")[0]
                action = parts[parts.index("-j") + 1]
                rules.append((source, action))
            else:
                rules.append((line, "UNPARSED"))
    return rules


def jump_present(net):
    exam = net.get("exam")
    output = exam.cmd(f"iptables -S INPUT")
    return f"-A INPUT -j {CHAIN}" in output


def detect_drift(net, commands):
    expected = expected_rules(commands)
    actual = actual_rules(net)

    expected_actions = dict(expected)
    actual_actions = dict(actual)

    missing, unexpected, modified = [], [], []

    for source, action in expected:
        if source not in actual_actions:
            missing.append((source, action))
        elif actual_actions[source] != action:
            modified.append((source, action, actual_actions[source]))

    for source, action in actual:
        if source not in expected_actions:
            unexpected.append((source, action))

    jump_ok = jump_present(net)
    drifted = bool(missing or unexpected or modified or not jump_ok)

    return {
        "drifted": drifted,
        "missing": missing,
        "unexpected": unexpected,
        "modified": modified,
        "jump_present": jump_ok,
    }
