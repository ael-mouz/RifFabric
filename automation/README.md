# Optional automation

Default `make up` installs the work environment and copies basic sources.
It does not create or configure a completed lab.

All parts use `run.py` as the Windows/host entry point and `guest.py` inside
Ubuntu. Setup imports the part's saved portable export and loads its embedded
shared images. An existing named project is opened/started, never overwritten.
Verification runs the selected part's checks. Export uses one shared exporter.

```powershell
make up
make setup-p1
make verify-p1
make export-p1
make setup-p2
make verify-p2
make verify-p2 MODE=static
make export-p2
make setup-p3
make verify-p3
make export-p3
```

Setup does not switch P2 modes: select static/multicast in both router consoles
as explained in P2/README.md, then verify that mode. Final P2 export requires
multicast mode and matching saved startup configs. Setup does not enable any
boot service. P3 uses the same command names and restores the completed OSPF/EVPN lab.
Python 3 must be installed on the host; PYTHON can select its executable.
PROJECT overrides the project name (defaults BGP-P1, P2-practice and BGP-P3).

| Path | Purpose |
| --- | --- |
| run.py | Common setup/verify/export command dispatch |
| guest.py | Common VM import/start and check dispatch |
| export.py | Common portable exporter with embedded images |
| parts/p1/verify.py | P1 addresses, cable, FRR processes and pings |
| parts/p2/verify.py | P2 topology, IPs, VXLAN, bridges, MTU, FRR, pings and FDB |
| parts/p3/verify.py | P3 OSPF, RR sessions, EVPN types 2/3, dynamic FDBs and all host pairs |
| environment/ | VM provisioning, manual mode and shared image build helper |

Checks send traffic; P2/P3 refresh host neighbor caches. They do not configure
or create topology. Export briefly stops the selected project and restarts
previously running nodes. Setup/import may allocate different console ports;
check GNS3 and add VM forwards if needed. Existing manual work is preserved.

Run environment/build-images.sh in a Linux checkout to build/save the shared
images. All three finished exports embed these images. No duplicate payload archive,
generated captures, checksums or historical verification reports are maintained.
No command commits or pushes Git changes.

Each setup/verify invocation uploads to its own temporary VM directory and
removes those uploads afterward, avoiding stale file ownership conflicts.

The manual equipment files are kept short. persistence.py separately derives
startup hooks from them; export.py checks those hooks and the original sources.
Image definitions are only P1/Dockerfile.host and P1/Dockerfile.router.
