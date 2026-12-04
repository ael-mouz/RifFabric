#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/../../P1"
docker build -f Dockerfile.host -t badass-host:1.1 .
docker build -f Dockerfile.router -t badass-router:1.1 .
# GNS3 2.2 does not bundle Docker images automatically in portable exports.
docker save badass-host:1.1 badass-router:1.1 | gzip > ../images/badass-images.tar.gz
