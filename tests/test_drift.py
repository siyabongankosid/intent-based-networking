import sys
sys.path.insert(0, "network")
sys.path.insert(0, "agent")

from mininet.net import Mininet
from mininet.node import OVSBridge
from university_topology import UniversityTopology
from deployment_manager import generate_commands
from mininet_deployer import deploy_commands
from drift_detector import detect_drift

POLICY = {"rules": [
    {"source": "student", "destination": "exam", "action": "block"},
    {"source": "teacher", "destination": "exam", "action": "allow"},
    {"source": "portal", "destination": "exam", "action": "allow"},
]}

net = Mininet(topo=UniversityTopology(), switch=OVSBridge, controller=None)

try:
    net.start()
    exam = net.get("exam")
    commands = generate_commands(POLICY)

    def show(title):
        print(f"\n--- {title} ---")
        print(detect_drift(net, commands))

    deploy_commands(net, commands)
    show("1. clean deployment (expect drifted False)")

    exam.cmd("iptables -D IBN_POLICY -s 10.0.0.10 -j DROP")
    show("2. student DROP rule deleted (expect missing)")
    deploy_commands(net, commands)

    exam.cmd("iptables -A IBN_POLICY -s 10.0.0.99 -j ACCEPT")
    show("3. extra rule added (expect unexpected)")
    deploy_commands(net, commands)

    exam.cmd("iptables -R IBN_POLICY 1 -s 10.0.0.10 -j ACCEPT")
    show("4. student rule changed to ACCEPT (expect modified)")
    deploy_commands(net, commands)

    exam.cmd("iptables -D INPUT -j IBN_POLICY")
    show("5. jump removed (expect jump_present False)")
    deploy_commands(net, commands)

    show("6. redeployed (expect drifted False)")

finally:
    net.stop()
