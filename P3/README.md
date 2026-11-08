# P3 - OSPF, BGP EVPN and VXLAN

P3 contains four routers, three hosts and the portable P3.gns3project export.
All nodes reuse badass-host:1.1 / badass-router:1.1 from ../images. No P3 IP,
bridge or BGP settings are baked into those shared images.

## Topology and addressing

Router 1 is the spine and EVPN route reflector (RR). Routers 2/3/4 are leaves
and VTEPs. Router adapters follow the subject's diagram; each host uses eth0:

```mermaid
flowchart TD
    RR["router_ael-mouz-1 / RR<br/>lo: 1.1.1.1/32"]
    L2["router_ael-mouz-2<br/>lo: 1.1.1.2/32"]
    L3["router_ael-mouz-3<br/>lo: 1.1.1.3/32"]
    L4["router_ael-mouz-4<br/>lo: 1.1.1.4/32"]
    H1["host_ael-mouz-1<br/>30.1.1.1/24"]
    H2["host_ael-mouz-2<br/>30.1.1.2/24"]
    H3["host_ael-mouz-3<br/>30.1.1.3/24"]
    RR ---|"eth0 - eth0 / 10.1.1.0/30"| L2
    RR ---|"eth1 - eth1 / 10.1.1.4/30"| L3
    RR ---|"eth2 - eth2 / 10.1.1.8/30"| L4
    L2 ---|"eth1 - eth0"| H1
    L3 ---|"eth0 - eth0"| H2
    L4 ---|"eth0 - eth0"| H3
```

| Equipment | Interfaces / addresses |
| --- | --- |
| Router 1 (RR) | lo 1.1.1.1/32; eth0 10.1.1.1/30; eth1 10.1.1.5/30; eth2 10.1.1.9/30 |
| Router 2 | lo 1.1.1.2/32; eth0 10.1.1.2/30; eth1 host access |
| Router 3 | lo 1.1.1.3/32; eth1 10.1.1.6/30; eth0 host access |
| Router 4 | lo 1.1.1.4/32; eth2 10.1.1.10/30; eth0 host access |
| Host 1/2/3 | eth0 30.1.1.1/24, .2/24, .3/24 respectively; no gateway |
| Each leaf | br0 bridges the host access port and vxlan10; no bridge IPv4 |
| Each vxlan10 | VNI 10, UDP 4789, local leaf loopback, no static remote/group |

OSPF area 0 advertises the underlay links and /32 loopbacks. iBGP AS 65000
establishes EVPN sessions between loopbacks: each leaf peers only with the RR.
The RR reflects EVPN updates between leaves and preserves their VTEP next hops.
It also routes the outer IP packets between leaves; it does not terminate VXLAN.

The leaves discover VNI 10 through Zebra and advertise it with advertise-all-vni.
Type 3 (IMET) routes identify the participating VTEPs and build ingress replication
for broadcast/unknown traffic. Type 2 routes advertise learned host MACs. FRR
installs remote MAC/VTEP mappings into Linux's FDB; VXLAN data-plane remote
learning is disabled. The local host access port still learns source MACs.
All overlay/access interfaces use MTU 1450, leaving room for VXLAN headers on
the 1500-byte underlay. Hosts communicate as members of the same Ethernet LAN.

## Correction files and manual setup

The seven commented files are self-contained /bin/sh device configurations:

| File | Equipment |
| --- | --- |
| _ael-mouz-1 | Router 1: routed spine, OSPF, EVPN RR |
| _ael-mouz-2 | Router 2: OSPF + EVPN VTEP, host 1 access |
| _ael-mouz-3 | Router 3: OSPF + EVPN VTEP, host 2 access |
| _ael-mouz-4 | Router 4: OSPF + EVPN VTEP, host 3 access |
| _ael-mouz-1_host | Host 1 |
| _ael-mouz-2_host | Host 2 |
| _ael-mouz-3_host | Host 3 |

1. Run make up and make ssh from Windows. Build/load the shared images inside
   Ubuntu as explained in ../images/README.md.
2. Create a separate GNS3 project with four Docker routers (three adapters each)
   and three Docker hosts (one adapter each), named as in the diagram.
3. Create the six links above. Start the routers first; copy/paste their matching
   configuration files into their own consoles. They assign Linux addresses,
   create the leaf bridges/VXLAN devices, write /etc/frr/frr.conf, and restart
   FRR if it is already running. Allow OSPF and BGP to converge.
4. Start each host and apply its matching _host configuration. Ping the other
   two hosts. Do not add host routes or manually configure remote VTEPs/MACs.

For example, to apply a file from the VM instead of pasting in a console:

```sh
sudo docker cp /home/vagrant/BGP/P3/_ael-mouz-2 ROUTER2_CONTAINER_ID:/tmp/p3-config.sh
sudo docker exec ROUTER2_CONTAINER_ID /bin/sh /tmp/p3-config.sh
```

A new practice project's runtime changes are not automatically persistent.
The completed export contains /etc/network/p3-start.sh and an interfaces hook
for every node. GNS3 runs the hook before the shared image starts FRR/the shell,
so a stop/start or reimport rebuilds the configuration without changing images.

## Optional setup, verification and export

```powershell
make up
make setup-p3
make verify-p3
make export-p3
```

These are the same entry points as P1/P2. The default project is BGP-P3;
PROJECT=another-name selects a separate import/project. setup opens/starts an
existing named project, or imports the saved portable export and loads its
embedded images. It never overwrites an existing project. make up remains manual.
Verification waits up to 90 seconds for control-plane convergence, checks exact
cables/images/addresses/bridge membership, then probes all ordered host pairs,
loopback reachability, maximum overlay MTU, reflected MAC routes and installed FDBs.
It sends traffic and refreshes host neighbor caches; it does not configure devices.

Export briefly stops/restarts previously running nodes, embeds the shared image
archive and checks the seven saved startup scripts against these source files.
After editing a source, update the matching node's /etc/network/p3-start.sh,
apply it, verify, and re-export. Editing a Windows file alone does not update
an already running container. Generated captures/reports stay outside this repo.

The current project's consoles use ports 5010/5012/5014/5016 for routers 1-4
and 5018/5020/5022 for hosts 1-3. Vagrant forwards these ports to Windows.
Imported projects may receive different ports; use GNS3's listed ports or web
consoles and update forwards when needed.

To import manually on another compute VM, extract
project-files/images/badass-images.tar.gz from P3.gns3project, load it with
`gunzip -c badass-images.tar.gz | sudo docker load`, then import the project.
GNS3 2.2 does not automatically load embedded Docker archives.

## Explain and demonstrate during correction

On each router:

```sh
vtysh -c 'show ip ospf neighbor'
vtysh -c 'show ip route ospf'
vtysh -c 'show bgp l2vpn evpn summary'
vtysh -c 'show bgp l2vpn evpn route'
```

On a leaf:

```sh
vtysh -c 'show evpn vni'
ip -d link show vxlan10
bridge fdb show dev vxlan10
```

With hosts stopped, dynamic host MACs eventually age out and type 2 routes
withdraw; the three VTEP type 3 routes remain. For a faster demonstration,
flush only learned access-port entries on each leaf:

```sh
# Router 2; use eth0 on routers 3 and 4.
bridge fdb flush dev eth1 master dynamic
```

Start one host and let it send Ethernet traffic. Its MAC should appear as a
type 2 route on its leaf, the RR and remote leaves, even before giving that host
an IP. For a console demonstration, remove its IPv4 address and send an ARP probe:

```sh
# Host 1 (restore its address afterward using its _host configuration).
ip -4 addr flush dev eth0
busybox arping -D -c 2 -I eth0 30.1.1.254
```

Then apply all host configurations and ping each other host. Capture the routed
spine link with `tcpdump -ni eth0 -vv 'ip proto 89 or udp port 4789'` or GNS3/Wireshark.
You should see OSPF and VXLAN VNI 10 with inner host ICMP, outer leaf loopback IPs.
Control traffic (BGP TCP 179) distributes routes; UDP 4789 carries host frames.

## Validation scope

Validated on November 9, 2026: OSPF Full and EVPN Established on all peers;
three type 3 routes with hosts stopped and no type 2 routes; a host MAC
propagated with no host IPv4/IPv6 address; six ordered host-pair ping tests
with zero loss; maximum MTU probes; EVPN-installed remote FDBs; complete node
stop/start recovery; a live OSPF/VXLAN/ICMP capture; and a separate portable
import using make setup-p3 followed by make verify-p3. The disposable import
was removed after checking it. A full VM destroy/rebuild was not tested.

Sources: supplied BGP subject, Part IV.3; [FRR EVPN documentation](https://docs.frrouting.org/en/latest/evpn.html)
and [FRR 8.4 BGP manual](https://docs.frrouting.org/en/stable-8.4/bgp.html).
