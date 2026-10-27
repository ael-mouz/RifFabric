# Optional automation

The correction material is in ../P1. This directory contains the convenience
scripts; they are not the Dockerfiles or the router configuration to explain
during correction. P1/router/start.sh remains essential because it starts FRR
inside your custom image.

| Directory | Role |
| --- | --- |
| environment/ | Install the VM tools; copy basic files; switch to manual mode |
| p1/ | Build/package images, define the saved topology, and restore it |
| checks/ | Infrastructure, console, daemon and clean-restore checks |

Default: `vagrant up` or `make up`. This installs/starts the tools and copies
basic sources to /home/vagrant/BGP/P1 without building images or a topology.
If the old automatic boot service is enabled, it is disabled; the saved P1
project is stopped and closed, and its auto-open/auto-start flags are removed.
The saved project, images and portable export are preserved.

Opt in to the previous completed lab:

```sh
make auto-p1
```

Without GNU Make, run from the repository root:

```sh
vagrant up
vagrant provision --provision-with p1-payload,p1-restore
```

The restore enables badass-p1.service for subsequent VM boots. Running the
default vagrant up again returns to manual mode and disables that service.

After changing the source files or p1/topology.json:

```sh
python automation/p1/package.py
```

The package uses P1/host, P1/router, P1/network and P1/images as inputs, and
writes automation/p1/p1-payload.tar.gz. Rebuild changed Docker images first
with automation/p1/build-images.sh from a Linux checkout and save the updated
archive in P1/images. It does not automatically export a new GNS3 project.

environment.ps1 and check-consoles.py are Windows-side checks in checks/.
verify.sh runs inside the compute VM. test-clean-restore.py also runs inside
that VM, using the installed /opt/badass/P1 restore files after automation
has been installed. The historical verification record is checks/VERIFICATION.md.
