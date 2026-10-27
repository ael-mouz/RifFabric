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

## Manual-first workflow - 2026-10-27

- Vagrant configuration and shell/Python syntax validated after moving automation.
- Default vagrant up copied eight basic source/config files without restoring P1.
- The old restore service was disabled, its saved project stopped and closed,
  and its auto-open/auto-start flags removed; the project was not deleted.
- Source files under /home/vagrant/BGP/P1 are writable by vagrant.
- Explicit p1-payload,p1-restore provisioning still restored all daemons and
  passed bidirectional ping with zero packet loss.
- Switched back to manual mode after the optional restore check.
- GNU Make is not installed on this Windows host; direct Vagrant equivalents
  were executed. The Makefile shortcuts require GNU Make in the calling terminal.
- VM reloaded with manual mode; the saved automatic project stayed closed.
- Windows port 3080 is reserved on this host. Forwarding host 13080 to guest
  3080 restored browser/API access; the Vagrant configuration validates.
