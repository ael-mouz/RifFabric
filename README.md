# BGP / BADASS

The three mandatory parts are kept at the repository root as required by the
subject. Each part's commented equipment configurations are directly inside
its folder, alongside its finished portable GNS3 export. The example login wil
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
|-- automation/                 # Optional environment, restore and check scripts
|-- Vagrantfile
|-- Makefile
`-- README.md
```

**Status:** P1, P2 and P3 have portable exports with the shared base images. P2 is
tested in both VXLAN modes, survives node restarts, and was reimported into a
separate test project successfully. Its saved active mode is multicast.
P3 adds the OSPF underlay, EVPN route reflector and three leaf VTEPs.
See P3/README.md for addresses, manual setup and correction demonstrations.

The subject requires the same two custom images throughout the project, with
no default interface IPs baked into them. images/ is their single source of
truth; each part reuses badass-host:1.1 and badass-router:1.1. Device-specific
addresses, bridges and tunnels stay in the appropriate part's configuration
files. _s means static VXLAN; _g means multicast group mode in P2.

The subject's tree is an example, not a ban on supporting directories. Shared
Dockerfiles and saved images are supporting material for P1, available for all
parts. Every completed part still needs its own ZIP-format portable export
including the base images; a shared external archive alone is insufficient.
All exports embed images under project-files/images/. GNS3 2.2
requires an explicit docker load step for Docker archives.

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
| Restore saved project | make setup-p1 | make setup-p2 | make setup-p3 |
| Verify running project | make verify-p1 | make verify-p2 | make verify-p3 |
| Export with shared images | make export-p1 | make export-p2 | make export-p3 |

Setup opens/starts an existing named project or
imports the saved export with its images; it never overwrites an existing project.
Defaults: BGP-P1, P2-practice and BGP-P3. Override with PROJECT=your-project-name.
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
dynamic RR peers, and optional environment/startup/verification tools.
