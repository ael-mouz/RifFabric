# BGP / BADASS

The three mandatory parts are kept at the repository root as required by the
subject. Each part's commented equipment configurations are directly inside
its folder, alongside its manual portable GNS3 export. The example login wil
is replaced by ael-mouz. The example's inconsistent underscores are not new
requirements: equipment names must be correct, consistent and contain the login.

## Repository structure

```text
BGP/
|-- P1/
|   |-- Dockerfile.host, Dockerfile.router
|   |-- P1.gns3project
|   |-- _ael-mouz-1_host
|   |-- _ael-mouz-2
|   `-- README.md
|-- P2/
|   |-- P2.gns3project
|   |-- _ael-mouz-1_host
|   |-- _ael-mouz-1_s
|   |-- _ael-mouz-1_g
|   |-- _ael-mouz-2_host
|   |-- _ael-mouz-2_s
|   |-- _ael-mouz-2_g
|   `-- README.md
|-- P3/
|   |-- P3.gns3project
|   |-- _ael-mouz-1, _ael-mouz-2, _ael-mouz-3, _ael-mouz-4
|   |-- _ael-mouz-1_host, _ael-mouz-2_host, _ael-mouz-3_host
|   `-- README.md
|-- images/
|   |-- badass-images.tar.gz
|   `-- README.md
|-- automation/                 # Environment and helper scripts
|-- Vagrantfile
|-- Makefile
`-- README.md
```

**Status:** the equipment files contain the required manual configurations.
Exports include both Docker images and the annotated topology for each part.
For P3, setup starts the routers first so you can observe EVPN before starting hosts.
Reapply equipment configs after starting/importing a lab.

## Manual environment

Install VirtualBox, Vagrant, native GNU Make, and Python 3 for the optional
automation commands. On Windows, install Python with:

```powershell
winget install --id Python.Python.3.14 --exact --source winget --scope user
```

Enable Python's PATH option during installation, then reopen PowerShell and
check `python --version` before using setup/verify/export commands.

Install native GNU Make. On Windows Make can be
installed with winget install --id ezwinports.make --exact --source winget.
Open a fresh terminal after installation so PATH is refreshed.

From this repository root:

```powershell
make up
make ssh
```

The default startup installs/starts Ubuntu's tools and copies only small basic
sources to /home/vagrant/BGP/images and per-device files to its P1/P2/P3 folders.
It does not build the images, apply the device configurations or create a
completed topology. Save experiments in a separate practice directory: the
copied basic files are refreshed on make up, and no VM-to-Windows sync occurs.
Existing independent practice files and projects are not deleted.

Start with P1/README.md, then follow P2/README.md. Build the shared pair once
inside Linux, then instantiate as many independent GNS3 containers as needed.

GNS3: http://localhost:13080
Portainer: https://localhost:9443 (self-signed certificate, username admin).
Windows reserves port 3080 on this PC; host 13080 forwards to Ubuntu's 3080.
Set BGP_GNS3_PORT before startup to use another available host port.

```powershell
vagrant ssh -c "sudo cat /etc/badass/portainer-admin-password"
```

The optional saved P1 project is preserved but closed when entering manual mode;
its automatic boot service is disabled. Create separate practice projects.

## Optional automation and verification

`make up` remains manual. Python 3 is required only for the optional commands.

| Action | P1 | P2 | P3 |
| --- | --- | --- | --- |
| Import manual topology | make setup-p1 | make setup-p2 | make setup-p3 |
| Verify running project | make verify-p1 | make verify-p2 | make verify-p3 |
| Export with shared images | make export-p1 | make export-p2 | make export-p3 |

Setup opens/starts an existing named project or
imports the saved export with its images; it never overwrites an existing project.
Defaults: P1-ael-mouz, P2-ael-mouz and P3-ael-mouz. Override with PROJECT=your-project-name.
P2 verification defaults to multicast; use MODE=static for the static stage.
Run make up before setup. Console ports allocated on import are shown in GNS3;
additional VM forwards may be needed if other projects occupy the forwarded console ports.

Correction files belong in P1/P2/P3; shared image definitions belong in P1/Dockerfile.host and P1/Dockerfile.router.
Optional scripts live only in automation/. Generated reports/captures are not
kept in the repository. See automation/README.md for details.
No full VM destroy/recreate test has been performed. Preserve unexported work.

Windows SSH forwarding uses localhost:22222 (guest port 22), because Windows
can reserve the usual port 2222. Vagrant/Make detect it automatically. Set
BGP_SSH_PORT before startup to choose another available port.

The simplified configurations adapt the commented manual examples from
https://github.com/mouadd55/Bgp-At-Doors-of-Autonomous-Systems-is-Simple
(commit 3e1b56d). This project keeps its own login, port mapping, shared images,
dynamic RR peers and separate environment/verification tools.

## Defense walkthrough

GNS3 runs the virtual links and consoles. Docker supplies the Linux hosts and
routers. Layer 2 forwards frames by MAC address within a segment. Layer 3
forwards packets between IP networks. BGP distributes reachability and lets
operators apply routing policy. In P3 its EVPN address family advertises
overlay information within AS 65000.

### P1

Load the images as described in P1/README.md. Import the portable project in
GNS3, start both nodes and open each console. Use _ael-mouz-1_host on the
host and _ael-mouz-2 on router_ael-mouz-1. Run `ip -4 addr show scope global`
on both before configuring addresses. Expect no output. BusyBox supplies
small command-line utilities. Zebra coordinates routes with the Linux kernel.
bgpd exchanges BGP routes, ospfd discovers the IP topology and computes
shortest paths, and isisd provides another link-state routing protocol.
IS-IS runs in the image while OSPF carries the P3 underlay.

### P2

A VLAN identifies a local Ethernet segment with a 12-bit tag. VXLAN carries
Ethernet over UDP across IP networks and uses a 24-bit segment ID (VNI).
The switch connects the underlay ports. Each Linux bridge joins a host port
to vxlan10. The tunnel endpoint (VTEP) adds and removes the outer headers.

Follow P2/README.md in order. Capture router 1 eth0 while pinging 30.1.1.2
from host 1. In Wireshark expand UDP port 4789, VXLAN VNI 10, inner Ethernet
and ICMP. Static mode sends to 10.1.1.2. In group mode clear the host neighbor
cache and look for ARP inside packets to 239.1.1.1. An Ethernet broadcast
reaches the entire segment. The multicast group delivers the encapsulated
frame to subscribed VTEPs. Learned MACs allow subsequent unicast forwarding.

### P3

Follow P3/README.md starting with hosts stopped. OSPF makes the loopbacks
reachable. The route reflector distributes EVPN updates between leaves,
preserving the originating tunnel endpoint. Type 3 advertises membership
for broadcast, unknown unicast and multicast traffic. Type 2 advertises a
learned MAC and optionally an IP. Compare the route table before and after
host 1 sends its first frame. Then assign the three host addresses, ping in
all six directions and inspect the routed link with `ospf || vxlan.vni == 10`.
