# P2 - VXLAN (finished reference project)

**Status: implemented, tested and exported.** P2.gns3project is a ZIP-format
portable GNS3 project containing the shared custom images and persistent
per-device startup files. The saved active mode is **multicast**. Both static
and multicast modes have been tested, including stop/start recovery.
No P2 topology is automatically created by make up; manual practice stays the default.

## Subject requirements

This follows IV.2 of the supplied BGP.pdf, printed pages 8-10: two hosts,
two routers and a switch; VXLAN VNI 10; bridge br0; static endpoints followed
by dynamic multicast learning; commented per-device configs; names containing
ael-mouz; and a portable ZIP-compressed project with its base images.

```text
                    switch_ael-mouz
                    e0            e1
                    |             |
                   eth0          eth0
          router_ael-mouz-1   router_ael-mouz-2
                   eth1          eth1
                    |             |
                   eth0          eth0
            host_ael-mouz-1   host_ael-mouz-2
```

| Device | Interface | Saved configuration |
| --- | --- | --- |
| Router 1 | eth0 | 10.1.1.1/24, underlay to switch |
| Router 2 | eth0 | 10.1.1.2/24, underlay to switch |
| Each router | eth1 | Local host access port, bridge member, MTU 1450 |
| Each router | br0 | Bridge eth1 and vxlan10; no IPv4 address |
| Each router | vxlan10 | VNI 10, UDP 4789, MTU 1450, bridge member |
| Host 1 | eth0 | 30.1.1.1/24, MTU 1450 |
| Host 2 | eth0 | 30.1.1.2/24, MTU 1450 |

Router eth0 stays OUTSIDE br0. The underlay carries encapsulated UDP packets;
the overlay bridges the hosts' Ethernet frames. Hosts need no default gateway
because they share one overlay subnet. P2 needs no BGP/OSPF adjacency.

## Files for correction

| File | Equipment and purpose |
| --- | --- |
| _ael-mouz-1_host | Host 1 configuration |
| _ael-mouz-2_host | Host 2 configuration |
| _ael-mouz-1_s | Router 1, static unicast VTEP |
| _ael-mouz-2_s | Router 2, static unicast VTEP |
| _ael-mouz-1_g | Router 1, multicast group/learning mode |
| _ael-mouz-2_g | Router 2, multicast group/learning mode |
| P2.gns3project | Finished portable export, active mode multicast |

The six equipment files are commented, self-contained configurations and safe
to reapply. _s explicitly configures the remote 10.1.1.x endpoint and nolearning.
_g uses group 239.1.1.1 and enables dynamic remote-MAC learning. br0 still learns
ordinary Ethernet MACs in either mode; the nolearning switch applies to VXLAN.

The same badass-host:1.1 and badass-router:1.1 images are defined once under
../images and reused by P1/P2/P3. No Ethernet IPs or P2 settings were baked into
them. The saved GNS3 templates were corrected to use these interactive-shell images.

## Open or import the completed project

On the current VM, open http://localhost:13080 and choose P2-practice. Start
the nodes if needed. The already installed persistent configuration restores
the selected mode automatically whenever the Docker nodes start.

On another Linux GNS3 compute VM:

1. Extract project-files/images/badass-images.tar.gz from P2.gns3project.
2. Load it inside that compute VM:

   ```sh
   gunzip -c badass-images.tar.gz | sudo docker load
   ```

3. Import P2.gns3project through GNS3 and start the nodes.
4. Check the actual console ports assigned on import and forward them if the
   server is inside another VM. Ports may change to avoid conflicts.

Dynamips and uBridge must be installed for the built-in Ethernet switch and
Docker links. The current environment provisioner includes both. The standard
make up prepares the tools and source files, not an automatic completed P2.

GNS3 2.2 does not automatically bundle or load Docker archives. The export
explicitly embeds both images as a single archive; loading it is a documented
manual prerequisite. The portable export was reimported successfully into a
separate test project after loading its embedded images.

## Persistence and choosing a mode

The exported /etc/network directory is persisted separately for every node.
GNS3's init.sh runs ifup -a -f before the image startup command. Our interfaces
file invokes /bin/sh /etc/network/p2-start.sh, so addresses, MTUs, br0 and VXLAN
are recreated inside that node without changing the shared image.

Hosts' p2-start.sh copies match their equipment config files. Each router has
p2-static.sh, p2-multicast.sh and a p2-mode selector (static or multicast).
The start hook reads that selector and executes the corresponding config.

To demonstrate STATIC mode, run this in BOTH ROUTER consoles:

```sh
/bin/sh /etc/network/p2-static.sh
```

To return to MULTICAST mode, run this in BOTH ROUTER consoles:

```sh
/bin/sh /etc/network/p2-multicast.sh
```

These scripts update the saved mode only after successful configuration.
Hosts and cables stay the same. Connectivity briefly drops until both routers
use the same mode. Stop/start preserves the selected mode. Keep the final
submission/export in multicast mode, with static configs retained.

To build a separate practice project yourself, reuse the shared images,
recreate the cables above, and apply the six equipment configs in the matching
consoles, static first and multicast second. A new manual project does not gain
the completed export's persistence automatically.

## Verify and capture

Host 1 and host 2 respectively:

```sh
ping -c 3 30.1.1.2
ping -c 3 30.1.1.1
```

On both routers:

```sh
ip -d link show vxlan10
bridge link show
bridge fdb show dev vxlan10
```

Expect VNI 10, UDP 4789, MTU 1450 and both eth1/vxlan10 attached to br0.
In static mode, check the explicit remote VTEP and nolearning. In multicast
mode, check group 239.1.1.1 and learned host MACs with the remote 10.1.1.x IP.
The permanent all-zero MAC entry is the flooding destination, not a learned host.

Capture on a router, then flush host ARP caches and repeat the pings:

```sh
# Router console
tcpdump -ni eth0 -vv 'udp port 4789'
# Each host console
ip neigh flush dev eth0
```

Unknown/broadcast frames use the multicast group; after learning, normal unicast
traffic can go directly to the remote VTEP. Ctrl+C stops the capture. Wireshark
can capture the links live; filter with vxlan. Captures are not stored in the repository.

Optional repeatable checks from Windows:

```powershell
make verify-p2
```

This uploads the check script, probes both directions and validates the live
multicast topology. It flushes only host neighbor caches to exercise learning;
it does not create nodes or reconfigure the topology.

## Update and re-export after future changes

The root equipment files and the embedded node startup copies must match.
Editing the Windows file alone does not update an existing node. Copy the changed
file into that node's /etc/network/p2-static.sh, p2-multicast.sh or p2-start.sh,
reapply it, then retest. For example, from the VM, using the correct router ID:

```sh
sudo docker cp /home/vagrant/BGP/P2/_ael-mouz-1_s ROUTER1_CONTAINER_ID:/etc/network/p2-static.sh
```

After both routers are back in multicast mode, export from Windows (Python 3):

```powershell
make export-p2
```

The optional exporter briefly stops the project, restores the previously running
nodes, embeds the shared Docker archive, and validates persistent startup and
source-config consistency. Repeat verification after future changes.
The resulting file is P2/P2.gns3project; no Git commits or pushes are performed.

References: supplied subject IV.2; Linux VXLAN documentation at
https://kernel.org/doc/html/v6.6/networking/vxlan.html and the iproute2 reference
https://github.com/iproute2/iproute2/blob/main/man/man8/ip-link.8.in.
