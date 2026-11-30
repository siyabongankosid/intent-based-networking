import subprocess
import sys
sys.path.insert(0, "network")

from mininet.net import Mininet
from mininet.node import OVSBridge
from university_topology import UniversityTopology

net = Mininet(topo=UniversityTopology(), switch=OVSBridge, controller=None)

try:
    net.start()
    exam = net.get("exam")

    print("\n--- iptables rules INSIDE exam ---")
    print(exam.cmd("iptables -S").strip())

    print("\n--- iptables rules on the UBUNTU VM ---")
    result = subprocess.run(["iptables", "-S"], capture_output=True, text=True)
    print(result.stdout.strip())

finally:
    net.stop()
