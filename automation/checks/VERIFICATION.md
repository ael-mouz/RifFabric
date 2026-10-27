# Current validation - 2026-10-27

- Default vagrant up prepares the manual work environment and copies the eight
  basic source/config files to /home/vagrant/BGP/P1, writable by vagrant.
- Manual mode disables the optional P1 boot service, stops/closes its saved
  project, and clears that project's auto-open/auto-start flags without deleting it.
- The explicit p1-payload,p1-restore provisioners restore both nodes, their link,
  configured addresses and FRR services; both pings passed with zero packet loss.
- VM reload was tested, and the final working environment is in manual mode.
- GNS3 browser/API access was verified on Windows host port 13080, forwarded to
  Ubuntu port 3080. Windows reserves host port 3080 on this PC.
- Vagrant validation, shell/Python syntax and optional payload contents passed.
- Native GNU Make 4.4.1 is installed on Windows and available through user PATH.
  make, make -n auto-p1, and make status were tested with the real make.exe.
- The custom Windows make.cmd/PowerShell launcher has been removed.

The complete VM destroy-and-recreate workflow has not been tested. P2 and P3
remain unimplemented. Re-export P1 after making changes to the practice lab.
