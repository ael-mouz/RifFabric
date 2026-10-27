# P1 saved configuration

This folder contains the custom image sources and archive,
and the automatic restore definition. See ../README.md for the one-command setup.

Names and link: ael-mouz-1_host eth0 <-> eth0 ael-mouz-2_router.
Saved lab IPs: host 192.0.2.1/30, router 192.0.2.2/30.
These addresses are configured per GNS3 node in network/, not in the reusable images.

The canonical restore manifest is topology.json. bootstrap-p1.py reconstructs
missing nodes and links and checks the running daemons and ping in both directions.
install-p1.sh installs the boot service. p1-payload.tar.gz is uploaded by Vagrant.
To regenerate it after edits, run python scripts/package_p1.py from the BGP root.

For a manual image build inside Linux, run bash build-images.sh.
For a manual portable import, first load the image archive in the compute VM:

    gunzip -c images/p1-docker-images.tar.gz | docker load

Then import P1.gns3project. GNS3 2.2 does not automatically load Docker archives;
the same archive is bundled under project-files/images/ in the portable project.

Run sudo bash verify.sh inside the compute VM for a non-mutating verification.
Run check-consoles.py on Windows to check console ports 5004 and 5006.
GNS3 WebClient handles console links and may be needed for packet captures.

Historical VM snapshots are retained only locally and are excluded from Git.
