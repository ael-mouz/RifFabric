# Verification record

[Showcase](../README.md) · [Reproduction steps](lab.md)

On 16 December 2026, the three portable projects were imported into the existing Ubuntu VM. The checks used the bundled Docker images and the equipment files in this repository. Each project was closed after testing. This run did not rebuild the VM or Docker images from scratch.

## Packet delivery

Each row is a separate ping command. P2 targets the other device of the same role. P3 numbers identify hosts. These small samples describe reachability during the run. They do not measure sustained throughput or availability.

| Stage | Source or direction | Sent | Received |
|---|---|---:|---:|
| static | router_ael-mouz-1 | 3 | 3 |
| static | host_ael-mouz-1 | 3 | 3 |
| static | router_ael-mouz-2 | 3 | 3 |
| static | host_ael-mouz-2 | 3 | 3 |
| multicast | router_ael-mouz-1 | 3 | 3 |
| multicast | host_ael-mouz-1 | 3 | 3 |
| multicast | router_ael-mouz-2 | 3 | 3 |
| multicast | host_ael-mouz-2 | 3 | 3 |
| EVPN | 1->2 | 3 | 3 |
| EVPN | 1->3 | 3 | 3 |
| EVPN | 2->1 | 3 | 3 |
| EVPN | 2->3 | 3 | 3 |
| EVPN | 3->1 | 3 | 3 |
| EVPN | 3->2 | 3 | 3 |

## What the checks established

- **P1** — Both forwarded Telnet consoles returned an echo. Both containers ran BusyBox and had no global IPv4 configured. Zebra, bgpd, ospfd and isisd were running on the router.
- **P2** — tcpdump decoded ICMP inside UDP/4789 with VNI 10 in both modes. Static traffic used the peer address. Multicast traffic reached 239.1.1.1 and both bridges learned the remote host MAC.
- **P3** — All four routers reported Full OSPF adjacencies, Established EVPN sessions and three distinct type 3 origins. With hosts stopped the reflector had no type 2 routes. Host 1's MAC appeared before IPv4 assignment, even though the optional arping probe ran before eth0 was ready. The final checks matched all three MACs on each router and verified remote entries in each leaf's forwarding database. The routed-link capture contained OSPF and VXLAN VNI 10 with ICMP.

## Repeat the checks

After applying the corresponding configs, run each command at its indicated stage. The verification scripts send probes and refresh neighbor caches. For independent packet inspection, start a GNS3 capture on router 1 eth0 in P2 or router 2 eth0 in P3. Use the Wireshark display filter `ospf || vxlan.vni == 10`.

```sh
make verify-p1
make verify-p2 MODE=static
# Change both routers to multicast using the P2 instructions.
make verify-p2 MODE=multicast
# Complete the host learning sequence before the final P3 check.
make verify-p3
```
