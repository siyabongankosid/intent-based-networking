import sys
sys.path.insert(0, "network")
sys.path.insert(0, "agent")

from mininet.net import Mininet
from mininet.node import OVSBridge
from university_topology import UniversityTopology
from deployment_manager import generate_commands
from mininet_deployer import deploy_commands, rollback
from verifier import verify_policy

POLICY = {"rules": [
    {"source": "student", "destination": "exam", "action": "block"},
    {"source": "teacher", "destination": "exam", "action": "allow"},
    {"source": "portal", "destination": "exam", "action": "allow"},
]}

net = Mininet(topo=UniversityTopology(), switch=OVSBridge, controller=None)

try:
    net.start()

    deploy_commands(net, generate_commands(POLICY))
    ok, results = verify_policy(net, POLICY)
    print("\n--- after deployment (expect all passed) ---")
    for r in results:
        print(r)
    print("Overall:", ok)

    rollback(net)
    ok, results = verify_policy(net, POLICY)
    print("\n--- after rollback (expect the student rule to fail) ---")
    for r in results:
        print(r)
    print("Overall:", ok)

finally:
    net.stop()
