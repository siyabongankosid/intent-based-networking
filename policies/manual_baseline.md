
# Manual University Network Security Policy

## Objective
Prevent students from directly accessing the examination server.

## Network Devices
- Student: 10.0.0.10
- Teacher: 10.0.0.20
- University Portal: 10.0.0.30
- Examination Server: 10.0.0.40

## Firewall Rules
1. Block student traffic to the examination server.
2. Allow teacher traffic to the examination server.
3. Allow university portal traffic to the examination server.

## Enforcement
Linux iptables firewall rules.

## Verification
Test connectivity using ping and TCP connections.
