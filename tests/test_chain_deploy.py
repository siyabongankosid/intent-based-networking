import sys
sys.path.insert(0, "network")

from mininet.net import Mininet
from mininet.node import OVSBridge
from university_topology import UniversityTopology

RULES = [
    "iptables -A IBN_POLICY -s 10.0.0.10 -j DROP",
    "iptables -A IBN_POLICY -s 10.0.0.20 -j ACCEPT",
    "iptables -A IBN_POLICY -s 10.0.0.30 -j ACCEPT",
]


def deploy(exam):
    exam.cmd("iptables -N IBN_POLICY 2>/dev/null")
    exam.cmd("iptables -F IBN_POLICY")
    for rule in RULES:
        exam.cmd(rule)
    # Add the jump from INPUT only if it is not already there
    exam.cmd("iptables -C INPUT -j IBN_POLICY 2>/dev/null || iptables -I INPUT 1 -j IBN_POLICY")


net = Mininet(topo=UniversityTopology(), switch=OVSBridge, controller=None)

def loss_line(host, ip):
    output = host.cmd(f"ping -c 2 -W 1 {ip}")
    for line in output.splitlines():
        if "packet loss" in line:
            return line.strip()
    return "NO RESULT: " + output.strip()

try:
    net.start()
    exam = net.get("exam")

    deploy(exam)
    deploy(exam)  # second run on purpose: must not create duplicates

    print("\n--- iptables rules inside exam ---")
    print(exam.cmd("iptables -S").strip())

    print("\n--- student -> exam (expect 100% loss) ---")
    print(loss_line(net.get("student"), "10.0.0.40"))

    print("\n--- teacher -> exam (expect 0% loss) ---")
    print(loss_line(net.get("teacher"), "10.0.0.40"))

    print("\n--- portal -> exam (expect 0% loss) ---")
    print(loss_line(net.get("portal"), "10.0.0.40"))
finally:
    net.stop()
