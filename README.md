# RifFabric

**A miniature data center built with GNS3, Docker and FRRouting.** Three Linux hosts share one Ethernet segment across a routed network. Follow a frame from one host to another, then inspect the OSPF routes, BGP EVPN advertisements and VXLAN packets that made the trip possible.

[Run the lab](#run-the-lab) · [Verification record](docs/results.md) · [Lab manual](docs/lab.md) · [Automation](automation/README.md)

![RifFabric topology with one route reflector, three leaves and three hosts on VNI 10](docs/fabric.svg)

## What changes when the network grows?

A static VXLAN tunnel is easy to understand with two endpoints. Add a third and each leaf needs a way to discover its peers and locate remote hosts. RifFabric explores three ways to answer that question while keeping VNI 10 constant.

| Lab | How a leaf finds a destination | What to inspect |
|---|---|---|
| [P1 · Build the appliances](P1/README.md) | Start with a clean host and an FRR router | GNS3 consoles, BusyBox, routing daemons and empty IPv4 configuration |
| [P2 · Static VXLAN](P2/README.md) | Send frames to a configured remote endpoint | Outer destination 10.1.1.1 or 10.1.1.2 |
| [P2 · Multicast VXLAN](P2/README.md) | Flood discovery traffic to 239.1.1.1 and learn source MACs | ARP inside VXLAN and the bridge forwarding database |
| [P3 · BGP EVPN](P3/README.md) | Exchange tunnel membership and MAC reachability through a route reflector | Type 3 and type 2 routes, EVPN-installed MACs and encapsulated ICMP |

## Follow a packet from H1 to H3

H1 (30.1.1.1) and H3 (30.1.1.3) share a /24. Neither needs a default gateway to reach the other. The routers between them carry IP packets across three separate /30 links.

1. **Build the underlay.** OSPF advertises the router loopbacks. R2 can now reach R4 at 1.1.1.4 through R1.
2. **Discover the segment.** Each leaf opens an iBGP session to 1.1.1.1 in AS 65000. R1 accepts dynamic peers from 1.1.1.0/29 and reflects EVPN routes. Type 3 routes identify the leaves participating in VNI 10.
3. **Learn the hosts.** When H1 sends an ARP request, R2 learns its source MAC on the access port. EVPN distributes that location as a type 2 route. H3's reply lets R4 advertise its MAC in turn.
4. **Forward known unicast.** R2 looks up H3's MAC, wraps the original Ethernet frame in VXLAN and sends it to R4. R1 forwards the outer IP packet. R4 removes the tunnel headers and bridges the frame to H3.

~~~mermaid
sequenceDiagram
    participant H1
    participant R2 as R2 · ingress
    participant R1 as R1 · transit
    participant R4 as R4 · egress
    participant H3
    H1->>R2: Ethernet frame carrying ICMP
    R2->>R1: VXLAN VNI 10, UDP 4789
    R1->>R4: Outer destination 1.1.1.4
    R4->>H3: Original Ethernet frame
    H3-->>H1: Echo reply via reverse tunnel
~~~

### Port map

| Leaf | Uplink to R1 | Leaf loopback | Host access |
|---|---|---|---|
| R2 | eth0 ↔ eth0 · 10.1.1.2/30 ↔ .1 | 1.1.1.2/32 | eth1 ↔ H1 eth0 |
| R3 | eth1 ↔ eth1 · 10.1.1.6/30 ↔ .5 | 1.1.1.3/32 | eth0 ↔ H2 eth0 |
| R4 | eth2 ↔ eth2 · 10.1.1.10/30 ↔ .9 | 1.1.1.4/32 | eth0 ↔ H3 eth0 |

R1 combines transit routing and route reflection. This keeps the topology small enough for one VM and makes R1 a single point of failure. The lab covers one Layer 2 segment. It does not demonstrate redundant spines, multitenancy or inter-VNI routing.

## Run the lab

The reference environment uses VirtualBox, Vagrant, Ubuntu 24.04, Python 3 and GNU Make. The VM defaults to 4 vCPUs and 6 GiB of RAM. Use a compatible GNS3 desktop client for consoles and Wireshark for packet inspection.

~~~sh
git clone git@github.com:ael-mouz/RifFabric.git
cd RifFabric
make up
make check
make setup-p1
make verify-p1
~~~

Connect the GNS3 client to the server at **127.0.0.1:13080**. Setup loads the bundled images on first import. Open the corresponding project in GNS3 and apply the commented equipment files in the Linux consoles. The configs are intentionally manual and must be reapplied after restarting containers.

| Stage | Import | Configure | Verify |
|---|---|---|---|
| Appliances | `make setup-p1` | [Check both consoles](P1/README.md) | `make verify-p1` |
| Static | `make setup-p2` | [Hosts and both _s files](P2/README.md) | `make verify-p2 MODE=static` |
| Multicast | Reuse P2 | [Clear static mode and apply _g](P2/README.md) | `make verify-p2 MODE=multicast` |
| EVPN | `make setup-p3` | [Routers first, then one host, then all three](P3/README.md) | `make verify-p3` |

For a manual import, extract `project-files/images/badass-images.tar.gz` from a portable project and run `sudo docker load -i badass-images.tar.gz` on the Linux compute before importing. The three archives contain the same image pair.

[Download P1](P1/P1.gns3project) · [Download P2](P2/P2.gns3project) · [Download P3](P3/P3.gns3project)

## What passed in the lab

The December 2026 run delivered **42 of 42 ICMP echo requests** across 14 directional checks. Each block below represents one three-packet check. P2 covers both routers and hosts. P3 covers every ordered host pair.

~~~text
                         Checks passed     Echo replies
Static VXLAN             ████     4 / 4      12 / 12
Multicast VXLAN          ████     4 / 4      12 / 12
BGP EVPN                 ██████   6 / 6      18 / 18
~~~

All four P3 routers reached OSPF Full and BGP Established. The reflector saw three type 3 origins with hosts stopped, then learned the first host MAC before IPv4 assignment. [See the per-direction results and capture checks](docs/results.md).

## Project background

Built by **ael-mouz** for the 42 BGP / BADASS networking project. The original P1, P2 and P3 directories remain independently importable. The [lab manual](docs/lab.md) includes setup details, console commands and attribution for the adapted configuration examples.
