# Environment and helper tools

These tools are separate from the manual equipment configs in P1/P2/P3.
The existing Vagrant environment is retained. `make up` starts the VM/tools
and copies sources; it does not configure a completed network.

- `make setup-p1`, `setup-p2`, `setup-p3`: import/start a blank part topology.
- Apply that part's equipment files manually in GNS3 consoles.
- `make verify-p1`, `verify-p2 MODE=static`, `verify-p2 MODE=multicast`,
  `verify-p3`: check required topology, protocols and connectivity.
- `make export-p1`, `export-p2`, `export-p3`: save a manual topology with images.
- `PROJECT=name` selects the existing live project.

Exports preserve diagram annotations and omit startup configurations and captures.
The helper briefly stops/restarts running nodes to export; those nodes then
need their manual configs reapplied. Export is best run after finishing tests.
There is no startup recovery helper. Windows needs Python only for these tools.
Image definitions are P1/Dockerfile.host and P1/Dockerfile.router.
