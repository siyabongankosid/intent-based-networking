
import sys
import re

sys.path.insert(0, "network")

from mininet.net import Mininet
from mininet.node import OVSBridge
from university_topology import UniversityTopology


net = Mininet(topo=UniversityTopology(), switch=OVSBridge, controller=None)

try:
    net.start()

    exam = net.get("exam")
    teacher = net.get("teacher")

    print("\n--- Exam IP address ---")
    ip_output = exam.cmd("ip -4 addr show exam-eth0")
    print(ip_output.strip())

    assert re.search(r"\binet 10\.0\.0\.40/24\b", ip_output), (
        "FAIL: Exam host does not have the expected IP address."
    )
    print("PASS: Exam IP address is correct.")

    print("\n--- Teacher -> Exam connectivity ---")
    ping_output = teacher.cmd("ping -c 2 -W 2 10.0.0.40")
    print(ping_output.strip())

    assert "2 received" in ping_output and "0% packet loss" in ping_output, (
        "FAIL: Teacher cannot successfully reach exam."
    )
    print("PASS: Teacher can reach exam.")

    print("\nALL MININET ACCESS TESTS PASSED.")

finally:
    net.stop()
