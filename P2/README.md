# P2 - static and multicast VXLAN

Use badass-host:1.1 and badass-router:1.1. Each host eth0 connects to its
router eth1; each router eth0 connects to the built-in Ethernet switch.

## Manual setup

1. Paste each _host file into its matching host console.
2. Paste each _s file into its matching router console; test and capture.
3. On BOTH routers, clear the previous mode before applying _g:

   ```sh
   ip link delete vxlan10
   ip link delete br0
   ip -4 addr flush dev eth0
   ```

4. Paste each _g file into its matching router console; test and capture again.

_s is static unicast, _g is multicast learning. Both use VNI 10, UDP 4789,
br0 and MTU 1450. The manual files are applied once on fresh interfaces. Use the cleanup above
when switching modes. Only eth1 and vxlan10 belong to br0; eth0 remains the underlay.

| Device | eth0 |
| --- | --- |
| Router 1/2 | 10.1.1.1/24, 10.1.1.2/24 |
| Host 1/2 | 30.1.1.1/24, 30.1.1.2/24 |

Multicast group: 239.1.1.1. No host gateway or switch IP is needed.

## Correction checks

Host 1: `ping -c 3 30.1.1.2`; host 2: `ping -c 3 30.1.1.1`.
On routers: `ip -d link show vxlan10`, `bridge link show`,
`bridge fdb show dev vxlan10`.
Capture a router-to-switch link in GNS3/Wireshark; filter `vxlan`.
Flush host ARP with `ip neigh flush dev eth0` to show multicast discovery.
Explain outer underlay IP/UDP/VXLAN and the inner host Ethernet/IP packet.

## Optional startup and automation

The manual configs change running nodes. The completed export separately stores
copies under /etc/network and an interfaces hook to restore them at startup.
For the completed export, run `echo static > /etc/network/p2-mode` (or multicast)
and then `sh /etc/network/p2-start.sh` on BOTH routers. This optional wrapper
cleans the previous mode and applies the selected manual file.
New manual projects do not automatically have these optional hooks.

Windows helpers: `make setup-p2`, `make verify-p2 MODE=static`,
`make verify-p2 MODE=multicast`, `make export-p2`. PROJECT=name selects a project.
Setup never applies edited configs to an existing project. Sync node copies first.

For another Linux compute, extract project-files/images/badass-images.tar.gz
from the export and run `gunzip -c badass-images.tar.gz | sudo docker load`
before importing. GNS3 does not automatically bundle or load Docker images.
