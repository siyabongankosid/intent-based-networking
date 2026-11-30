import sys
sys.path.insert(0, "network")
sys.path.insert(0, "agent")

from mininet.net import Mininet
from mininet.node import OVSBridge
from university_topology import UniversityTopology
from deployment_manager import generate_commands
from mininet_deployer import deploy_commands, rollback

POLICY = {"rules": [
    {"source": "student", "destination": "exam", "action": "block"},
    {"source": "teacher", "destination": "exam", "action": "allow"},
    {"source": "portal", "destination": "exam", "action": "allow"},
]}


def loss_line(host, ip):
    output = host.cmd(f"ping -c 2 -W 1 {ip}")
    for line in output.splitlines():
        if "packet loss" in line:
            return line.strip()
    return "NO RESULT: " + output.strip()


net = Mininet(topo=UniversityTopology(), switch=OVSBridge, controller=None)

try:
    net.start()
    commands = generate_commands(POLICY)

    deploy_commands(net, commands)
    deploy_commands(net, commands)

    print("\n--- rules inside exam after 2 deployments ---")
    print(net.get("exam").cmd("iptables -S").strip())

    print("\n--- student -> exam (expect 100% loss) ---")
    print(loss_line(net.get("student"), "10.0.0.40"))
    print("--- teacher -> exam (expect 0% loss) ---")
    print(loss_line(net.get("teacher"), "10.0.0.40"))

    rollback(net)

    print("\n--- rules inside exam after rollback ---")
    print(net.get("exam").cmd("iptables -S").strip())
    print("--- student -> exam after rollback (expect 0% loss) ---")
    print(loss_line(net.get("student"), "10.0.0.40"))

finally:
    net.stop()
