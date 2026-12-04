# P3 - OSPF, BGP EVPN and VXLAN

Use the two shared images from ../images. Create four routers (three adapters)
and three hosts (one adapter), with the names shown below. No switch is needed.

| Cable | Cable |
| --- | --- |
| Router 1 eth0 - Router 2 eth0 | Router 2 eth1 - Host 1 eth0 |
| Router 1 eth1 - Router 3 eth1 | Router 3 eth0 - Host 2 eth0 |
| Router 1 eth2 - Router 4 eth2 | Router 4 eth0 - Host 3 eth0 |

Names: router_ael-mouz-1/2/3/4 and host_ael-mouz-1/2/3.
Router loopbacks: 1.1.1.1/2/3/4, all /32.
Underlay links: 10.1.1.1-2/30, 10.1.1.5-6/30, 10.1.1.9-10/30.
Host addresses: 30.1.1.1/2/3, all /24, no default gateway.

## Manual configuration

1. Start only the routers. Paste _ael-mouz-1/2/3/4 into matching consoles.
   These are Linux shell commands followed by a vtysh configuration block;
   paste them in the shell, outside vtysh, once on a fresh node.
2. Wait for OSPF Full and BGP EVPN Established.
3. With hosts stopped, show the three VTEP type 3 routes and no host type 2 routes.
4. Start one host without assigning an IP. Wait for its console, run
   `ip link set eth0 up` and confirm `ip -4 addr show dev eth0` has no IPv4.
   Check for its type 2 route. If the host has not sent a frame yet, use
   `busybox arping -D -c 2 -I eth0 30.1.1.254`; show its type 2 MAC route.
5. Start all hosts and paste their matching _host files. Test all host pairs.
6. Capture a routed link: show OSPF and VXLAN VNI 10 containing host ICMP.

The RR dynamically accepts loopback peers in 1.1.1.0/29 via peer group ibgp,
AS 65000. Leaves initiate a session to 1.1.1.1. OSPF provides IP reachability;
EVPN distributes VTEP/MAC information; VXLAN transports Ethernet frames.
The RR routes outer packets but does not terminate VXLAN.
Each leaf bridges its host-facing port and vxlan10. Its routed port remains
outside br0. VNI is 10, UDP port 4789, standard interface MTUs.

## Correction commands

On routers:

```sh
vtysh -c 'show ip ospf neighbor'
vtysh -c 'show bgp l2vpn evpn summary'
vtysh -c 'show bgp l2vpn evpn route'
```

On a leaf: `ip -d link show vxlan10`, `bridge fdb show dev vxlan10`.
On the RR: `vtysh -c 'show bgp peer-group'` shows the dynamic members.
On each host: ping the other two 30.1.1.x addresses.
Wireshark filter on a routed link: `ospf || bgp || vxlan`.
After stopping hosts, learned MACs must age out before type 2 routes disappear;
for a quicker demo flush dynamic access-port FDB entries on each leaf.

## Manual export

The ZIP stores the topology and shared Docker images. There are no startup
hooks: after importing or restarting, apply the matching equipment files again.
The manual files are the submitted configuration; no automation is needed.

On another Linux compute, extract project-files/images/badass-images.tar.gz
from the export and run `gunzip -c badass-images.tar.gz | sudo docker load`
before importing. GNS3 does not automatically load Docker image archives.
