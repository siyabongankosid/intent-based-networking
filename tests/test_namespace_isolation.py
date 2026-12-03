
import subprocess
import sys

sys.path.insert(0, "network")
sys.path.insert(0, "agent")

from mininet.net import Mininet
from mininet.node import OVSBridge
from university_topology import UniversityTopology
from deployment_manager import generate_commands
from mininet_deployer import deploy_commands, rollback


POLICY = {
    "rules": [
        {"source": "student", "destination": "exam", "action": "block"},
        {"source": "teacher", "destination": "exam", "action": "allow"},
        {"source": "portal", "destination": "exam", "action": "allow"},
    ]
}


def get_host_firewall(host):
    return host.cmd("iptables -S").strip()


def get_ubuntu_firewall():
    result = subprocess.run(
        ["iptables", "-S"],
        capture_output=True,
        text=True,
        check=True
    )
    return result.stdout.strip()


net = Mininet(topo=UniversityTopology(), switch=OVSBridge, controller=None)

try:
    net.start()

    exam = net.get("exam")

    # Save Ubuntu firewall rules before deployment.
    ubuntu_before = get_ubuntu_firewall()

    print("\n--- Deploying IBN policy inside exam ---")

    commands = generate_commands(POLICY)
    deploy_commands(net, commands)

    exam_rules = get_host_firewall(exam)
    ubuntu_after = get_ubuntu_firewall()

    print("\n--- Firewall isolation checks ---")

    assert "IBN_POLICY" in exam_rules, (
        "FAIL: IBN_POLICY was not created inside exam."
    )
    print("PASS: IBN_POLICY exists inside exam.")

    assert "IBN_POLICY" not in ubuntu_after, (
        "FAIL: IBN_POLICY unexpectedly appeared on Ubuntu."
    )
    print("PASS: IBN_POLICY does not exist on Ubuntu.")

    assert ubuntu_before == ubuntu_after, (
        "FAIL: Ubuntu firewall rules changed during deployment."
    )
    print("PASS: Ubuntu firewall rules remained unchanged.")

    # Roll back the IBN policy.
    print("\n--- Rolling back IBN policy ---")

    rollback(net)

    exam_after_rollback = get_host_firewall(exam)
    ubuntu_after_rollback = get_ubuntu_firewall()

    assert "IBN_POLICY" not in exam_after_rollback, (
        "FAIL: IBN_POLICY still exists inside exam after rollback."
    )
    print("PASS: IBN_POLICY removed from exam.")

    assert ubuntu_before == ubuntu_after_rollback, (
        "FAIL: Ubuntu firewall rules changed after rollback."
    )
    print("PASS: Ubuntu firewall rules remained unchanged after rollback.")

    print("\nALL NAMESPACE ISOLATION TESTS PASSED.")

finally:
    net.stop()
