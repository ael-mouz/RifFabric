#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/../../images"
docker build -t badass-host:1.1 host
docker build -t badass-router:1.1 router
# GNS3 2.2 does not bundle Docker images automatically in portable exports.
docker save badass-host:1.1 badass-router:1.1 | gzip > badass-images.tar.gz
