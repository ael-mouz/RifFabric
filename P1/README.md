# P1 - GNS3 configuration with Docker

## Correction files

- P1.gns3project: portable GNS3 project using ZIP compression, including both
  custom images in a single Docker archive.
- _ael-mouz-1_host: commented configuration for ael-mouz-1_host.
- _ael-mouz-2: commented configuration for ael-mouz-2_router.

The files are directly in P1, following the subject's example. The sample login
wil is replaced by ael-mouz. Read Dockerfile.host and Dockerfile.router
for how the two images were created. The image definitions belong to P1's work
and are shared by all parts; no duplicate host/router source trees are needed.

The subject requires BusyBox (or equivalent), packet routing through zebra,
active/configured BGP and OSPF, an IS-IS engine, working GNS3 consoles, and no
preset interface IPs in the images. The shared router uses FRRouting's zebra,
bgpd, ospfd and isisd. One router has no routing-protocol peers in this topology.

## Manual setup

From Windows at the repository root:

```powershell
make up
make ssh
```

Inside Ubuntu, build the two images from the self-contained P1 Dockerfiles:

```sh
cd /home/vagrant/BGP/P1
sudo docker build -f Dockerfile.host -t badass-host:1.1 .
sudo docker build -f Dockerfile.router -t badass-router:1.1 .
```

Open http://localhost:13080 and create P1-practice. Use Docker templates for
those exact tags: host with one adapter and /bin/sh, router with two adapters
and an empty start command (image CMD), both with telnet consoles. Name nodes ael-mouz-1_host and
ael-mouz-2_router; connect host eth0 to router eth0. Router eth1 is unused.

Start both nodes. Read and apply _ael-mouz-1_host and _ael-mouz-2 in their
respective consoles. These add the per-device ping-test addresses outside the
images; they do not alter the image defaults. Inspect Dockerfile.router for the routing-service setup; it has no
external configuration-file dependencies.

The default host port mappings cover console ports 5000, 5002, 5004 and 5006.
Use the actual console port assigned by GNS3; add another mapping to Vagrantfile
and vagrant reload if a practice node gets a different port. GNS3 WebClient
handles browser console links.

## Verify

Host console:

```sh
busybox echo OK
ip -br address
ping -c 3 192.0.2.2
```

Router console:

```sh
busybox echo OK
ip -br address
pgrep -x zebra
pgrep -x bgpd
pgrep -x ospfd
pgrep -x isisd
vtysh -c "show running-config"
ping -c 3 192.0.2.1
```

Both optional pings should pass; each pgrep prints a process ID. The image keeps
FRR's packaged configuration and enables the routing daemons. Protocol-specific
settings are supplied by the equipment configs. The saved export contains per-node network
configuration; console ip commands in a new practice project are runtime-only.

## Export

Export your verified project as P1.gns3project with ZIP compression and include
the required base images. Save the exact custom tags from the VM:

```sh
sudo docker save badass-host:1.1 badass-router:1.1 | gzip > badass-images.tar.gz
```

Copy the archive back to the repository's shared images/ directory. GNS3 2.2
does not automatically bundle Docker images; the saved P1 export embeds it
under project-files/images/badass-images.tar.gz. Load the archive with docker
load in the compute VM before manually importing the project.

No new project is created by make up. Optional restoration and checks are
separate under ../automation; make setup-p1 explicitly restores the saved lab.

The subject diagram shows two separate nodes. The cable and direct-link ping
are optional checks in this repository, not P1 correction requirements.
