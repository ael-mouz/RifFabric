#!/bin/sh
set -e

/usr/lib/frr/frrinit.sh start

# Keep an interactive shell attached to the GNS3 console.
exec /bin/bash
