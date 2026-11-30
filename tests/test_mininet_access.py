import sys
sys.path.insert(0, "network")

from mininet.net import Mininet
from mininet.node import OVSBridge
from university_topology import UniversityTopology

net = Mininet(topo=UniversityTopology(), switch=OVSBridge, controller=None)

try:
    net.start()

    exam = net.get("exam")
    teacher = net.get("teacher")

    print("\n--- hostname inside exam ---")
    print(exam.cmd("hostname").strip())

    print("\n--- IP address inside exam ---")
    print(exam.cmd("ip -4 addr show exam-eth0").strip())

    print("\n--- ping teacher -> exam ---")
    print(teacher.cmd("ping -c 2 10.0.0.40").strip())

finally:
    net.stop()

