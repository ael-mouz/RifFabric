# Verification - 2026-10-08

Passed:
- Infrastructure provisioning from the root Vagrantfile.
- Existing P1 restored without duplicate projects, nodes or links.
- Clean restoration into a disposable empty GNS3 project: nodes created,
  Ethernet link created, all four FRR daemons running, bidirectional ping passed.
- VM restart with --no-provision: boot service restored P1 and both pings passed.
- Saved IPs: 192.0.2.1/30 and 192.0.2.2/30, kept in per-node configuration.
- Both saved Docker image tags verified in the archive manifest.

The existing VM was preserved. A destroy-and-create of the entire VM was not
performed; clean project reconstruction and reboot restoration were tested.
