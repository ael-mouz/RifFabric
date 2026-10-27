# BGP / BADASS

The default workflow is now **manual practice**. `vagrant up` prepares a
headless Ubuntu VM with GNS3, Docker, uBridge, Portainer and networking tools.
It copies the basic P1 sources into the VM without building the images or
creating/starting a completed topology for you.

## Files for correction

```text
P1/
|-- host/Dockerfile        # Your host image recipe
|-- router/
|   |-- Dockerfile        # Your router image recipe
|   |-- daemons           # Enable zebra, BGP, OSPF and IS-IS
|   |-- frr.conf          # Routing protocol configuration
|   `-- start.sh          # Required in-image startup of FRR and console shell
|-- network/              # Commented per-device interface configuration examples
|-- images/               # Saved custom Docker images for portable use
|-- P1.gns3project        # Saved portable GNS3 export, including the image archive
`-- README.md             # Manual setup and verification instructions
```

The subject requires root-level P1, P2 and P3 folders, commented equipment
configuration, names containing the school login, and portable ZIP-format
GNS3 exports including base images. P1 contains the saved implementation.
P2 and P3 remain unfinished. Re-export your project after changing it.

## Automation and environment files

```text
automation/
|-- environment/          # Install tools, copy sources, switch to manual mode
|-- p1/                   # Optional saved topology restoration and packaging
|-- checks/               # Verification scripts and current validation notes
`-- README.md
Vagrantfile               # VM definition and manual-first provisioning
Makefile                  # Shortcuts; does not replace the configuration files
```

No automatic topology scripts are mixed into P1. The router start.sh is kept
there because it is part of the Docker image, not VM/topology automation.
Only the current setup is kept. Superseded local setup folders, snapshots and
ZIP bundles have been removed. Credentials and VM state are excluded from Git.

## Start and work manually

Install VirtualBox and Vagrant, then run from the repository root:

```powershell
vagrant up
vagrant ssh
```

Inside Ubuntu:

```sh
cd /home/vagrant/BGP/P1
ls -R
```

Follow P1/README.md to build the images, create your GNS3 project, connect the
nodes, configure interfaces and verify the daemons yourself. The network/
files are copied as examples; default startup does not apply their IPs.

Open GNS3 at http://localhost:13080 and Portainer at https://localhost:9443.
GNS3 still listens on port 3080 inside Ubuntu. Windows reserves that port on
this PC, so Vagrant forwards host 13080 to guest 3080. Set BGP_GNS3_PORT before
startup if you need another available host port.
Portainer uses a self-signed certificate; username is admin. Retrieve its
password from Windows with:

```powershell
vagrant ssh -c "sudo cat /etc/badass/portainer-admin-password"
```

The optional automated P1 project is preserved. When switching to manual mode,
its boot automation is disabled and that project is stopped and closed.
Create a separate practice project so the saved reference remains available.
On subsequent manual runs, your own practice project is left alone.

Basic sources are refreshed from Windows on vagrant up. Before editing them
in the VM, keep copies under a separate practice directory so later startup
cannot overwrite your experiments. There is no automatic VM-to-Windows sync.

## Makefile

Use GNU Make with the Makefile on Windows, Linux or macOS. On Windows, install
it once with `winget install --id ezwinports.make --exact --source winget` and
open a new terminal so PATH is refreshed. Run `make` for help or `make up` to
start the manual environment. Direct Vagrant commands also work without Make.

| Command | Action |
| --- | --- |
| make up | Start the tools and copy basic files for manual practice |
| make ssh | Open the Ubuntu terminal |
| make halt | Shut down Ubuntu |
| make provision | Reinstall tools and refresh basic sources |
| make auto-p1 | Explicitly restore the saved completed P1 setup |
| make package | Regenerate the optional payload (requires Python 3) |
| make check | Validate Vagrant and check GNS3/Docker service state |
| make status | Display VM status |

Without Make, the optional completed setup can be restored explicitly:

```powershell
vagrant up
vagrant provision --provision-with p1-payload,p1-restore
```

The next default vagrant up switches back to manual mode. See automation/README.md
for packaging and check details. The current validation notes are in
automation/checks/VERIFICATION.md; a full VM destroy/recreate has not been tested.
