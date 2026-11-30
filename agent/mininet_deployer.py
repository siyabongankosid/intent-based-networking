# Mininet Deployer
# Runs validated firewall commands INSIDE the exam host namespace.
# It never touches the Ubuntu VM's own firewall.

CHAIN = "IBN_POLICY"
PREFIX = f"exam iptables -A {CHAIN} "


def deploy_commands(net, commands):
    exam = net.get("exam")

    # Refuse anything that is not a rule for our own chain
    for command in commands:
        if not command.startswith(PREFIX):
            raise ValueError(f"Refusing unexpected command: {command}")

    exam.cmd(f"iptables -N {CHAIN} 2>/dev/null")
    exam.cmd(f"iptables -F {CHAIN}")

    for command in commands:
        exam.cmd(command[len("exam "):])

    exam.cmd(
        f"iptables -C INPUT -j {CHAIN} 2>/dev/null || "
        f"iptables -I INPUT 1 -j {CHAIN}"
    )


def rollback(net):
    exam = net.get("exam")
    exam.cmd(f"iptables -D INPUT -j {CHAIN} 2>/dev/null")
    exam.cmd(f"iptables -F {CHAIN} 2>/dev/null")
    exam.cmd(f"iptables -X {CHAIN} 2>/dev/null")
