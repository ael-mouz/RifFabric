#!/usr/bin/env bash
set -Eeuo pipefail
install -d /opt/badass/P1
tar -xzf /tmp/p1-payload.tar.gz -C /opt/badass/P1
for image in badass-host:1.1 badass-router:1.1; do
  if ! docker image inspect "$image" >/dev/null 2>&1; then
    gzip -dc /opt/badass/P1/images/p1-docker-images.tar.gz | docker load
    break
  fi
done
cat > /etc/systemd/system/badass-p1.service <<'UNIT'
[Unit]
Description=Restore and verify BADASS Part 1
Requires=gns3.service docker.service
After=gns3.service docker.service

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /opt/badass/P1/bootstrap-p1.py
TimeoutStartSec=240

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable badass-p1.service
systemctl restart badass-p1.service || { journalctl -u badass-p1 -n 100 --no-pager; exit 1; }
journalctl -u badass-p1 -n 12 --no-pager
echo 'P1 READY: http://localhost:13080/static/web-ui/server/1/project/be8ead13-3aca-4da9-9d2f-37f6197a02c5'
