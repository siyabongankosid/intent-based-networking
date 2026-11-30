
from mininet.topo import Topo


class UniversityTopology(Topo):

    def build(self):

        # Create the university network switch
        switch = self.addSwitch('s1')

        # Create university devices
        student = self.addHost(
            'student',
            ip='10.0.0.10/24'
        )

        teacher = self.addHost(
            'teacher',
            ip='10.0.0.20/24'
        )

        portal = self.addHost(
            'portal',
            ip='10.0.0.30/24'
        )

        exam = self.addHost(
            'exam',
            ip='10.0.0.40/24'
        )

        # Connect every device to the switch
        self.addLink(student, switch)
        self.addLink(teacher, switch)
        self.addLink(portal, switch)
        self.addLink(exam, switch)


topos = {
    'university': lambda: UniversityTopology()
}
