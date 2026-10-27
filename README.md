# BGP / BADASS

GNS3 and Docker network lab for **BGP At Doors of Autonomous Systems is Simple**.
The network runs inside a headless Ubuntu 24.04 VirtualBox VM.

## Subject layout and progress

| Directory | Subject part | Status |
| --- | --- | --- |
| P1/ | GNS3 and two custom Docker images | Implemented; validation recorded in P1/VERIFICATION.md |
| P2/ | Static and multicast VXLAN, VNI 10 | Not implemented |
| P3/ | OSPF, BGP EVPN and route reflection | Not implemented |

The subject requires each part at the repository root, commented configuration
files, equipment names containing the school login, and a portable GNS3 export
using ZIP compression with its base images. P1/P1.gns3project is included. P2
and P3 contain requirements notes until their actual deliverables are built.

```text
BGP/
|-- Vagrantfile                 # One-command VM and P1 setup
|-- scripts/                    # Infrastructure provisioning and packaging
|-- P1/
|   |-- host/Dockerfile         # Alpine, BusyBox and network tools
|   |-- router/                 # Dockerfile, FRR settings and startup script
|   |-- network/                # Saved per-node IP configuration
|   |-- topology.json           # Device names, console ports and Ethernet link
|   |-- P1.gns3project          # Portable ZIP-format GNS3 project
|   |-- images/                 # Saved custom Docker images
|   |-- p1-payload.tar.gz        # Provisioning payload for vagrant up
|   `-- *.py, *.sh              # Restore and verification scripts
|-- P2/README.md
`-- P3/README.md
```

## Start the lab

Install VirtualBox and Vagrant on Windows, clone this repository, and run:

```powershell
git clone https://github.com/ael-mouz/BGP.git
cd BGP
vagrant up
```

Internet is required for the Ubuntu box, GNS3 packages, Docker and Portainer.
No Linux desktop is installed. Defaults are 6 GB RAM and 4 CPUs. Override
BGP_RAM and BGP_CPUS before starting if necessary.

- GNS3: http://localhost:3080
- P1 project: http://localhost:3080/static/web-ui/server/1/project/be8ead13-3aca-4da9-9d2f-37f6197a02c5
- Portainer: https://localhost:9443 (self-signed certificate)

Portainer username: admin. Read the generated password locally:

```powershell
vagrant ssh -c "sudo cat /etc/badass/portainer-admin-password"
```

Management ports bind to Windows loopback. VM state, SSH configuration,
passwords, historical snapshots and old setup ZIPs are excluded from Git.
The saved archives are ordinary Git files; Git LFS is not required.

## P1 topology

```mermaid
flowchart LR
    H["ael-mouz-1_host<br/>eth0: 192.0.2.1/30"]
    R["ael-mouz-2_router<br/>eth0: 192.0.2.2/30"]
    H <-->|Ethernet| R
```

The reusable images contain no preset Ethernet IP addresses. The saved P1 node
configuration assigns the addresses above; router eth1 is unused. FRRouting
runs zebra, bgpd, ospfd and isisd, with BGP AS 65000, router ID 1.1.1.1, OSPF,
and IS-IS LAB. This one-router topology has no routing protocol neighbors.
Interactive consoles use localhost:5004 (host) and localhost:5006 (router).
GNS3 WebClient is needed to handle browser console links; packet capture may
also require Wireshark on Windows.

## Restore and update

Provisioning loads the saved Docker images and installs badass-p1.service.
That boot service creates missing P1 nodes and the link, writes persistent
per-node networking, starts the devices, and checks daemons and both pings.
The P1 provisioners run on every vagrant up without duplicating the topology.

```powershell
vagrant halt
vagrant up
```

To deliberately rebuild the VM from the saved files:

```powershell
vagrant destroy -f
vagrant up
```

Destroy removes anything saved only inside the VM, including unexported P2/P3
work. The P1 sources and archives remain in this repository. Portainer receives
a new password on a fresh VM.

After editing P1 sources or topology.json, regenerate its payload with Python 3:

```powershell
python scripts/package_p1.py
vagrant provision
```

Changing a Dockerfile also requires rebuilding the image archive in the Linux
VM with P1/build-images.sh and copying that archive back to P1/images before
packaging. Edits made only inside the VM are not automatically exported.

## Verify and submit

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check.ps1
python P1/check-consoles.py
vagrant ssh -c "sudo journalctl -u badass-p1 -n 80 --no-pager"
```

P1/verify.sh checks the saved addresses, running FRR configuration and traffic
when run as root inside the compute VM. P1/VERIFICATION.md records earlier
successful clean-project reconstruction and reboot tests; an entire VM
destroy/recreate was not performed.

For a manual portable import on another compute VM, first load the Docker
archive, then import P1/P1.gns3project:

```sh
gunzip -c P1/images/p1-docker-images.tar.gz | docker load
```

The same archive is bundled under project-files/images/ inside the portable
project. GNS3 2.2 does not automatically load Docker archives.

Complete and export P2/P2.gns3project and P3/P3.gns3project before submitting
the full assignment. Retain the required base images and commented configs.
