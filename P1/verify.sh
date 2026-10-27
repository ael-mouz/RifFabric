#!/usr/bin/env bash
set -Eeuo pipefail
host=$(docker ps --filter name=GNS3.ael-mouz-1_host. --format '{{.ID}}')
router=$(docker ps --filter name=GNS3.ael-mouz-2_router. --format '{{.ID}}')
for daemon in zebra bgpd ospfd isisd; do
  docker exec "$router" pgrep -x "$daemon"
done
docker exec "$host" ip -br address
docker exec "$router" ip -br address
docker exec "$router" vtysh -c 'show running-config'
docker exec "$host" ping -c 3 -W 2 192.0.2.2
docker exec "$router" ping -c 3 -W 2 192.0.2.1
