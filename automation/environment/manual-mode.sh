#!/usr/bin/env bash
set -Eeuo pipefail
install -d -o vagrant -g vagrant /home/vagrant/BGP/{P1,P2,P3,images/host,images/router}
chown vagrant:vagrant /home/vagrant/BGP /home/vagrant/BGP/images
if systemctl is-enabled --quiet badass-p1.service 2>/dev/null; then
  # Preserve the saved automated project, but stop its automatic startup.
  python3 - <<'PY'
import json
import time
import urllib.request

base = 'http://127.0.0.1:3080/v2'
for attempt in range(60):
    try:
        projects = json.load(urllib.request.urlopen(base + '/projects', timeout=5))
        break
    except OSError:
        time.sleep(2)
else:
    raise RuntimeError('GNS3 is not ready')
for project in projects:
    if project['project_id'] != 'be8ead13-3aca-4da9-9d2f-37f6197a02c5':
        continue
    path = base + '/projects/' + project['project_id']
    request = urllib.request.Request(path, data=json.dumps({'auto_open': False, 'auto_start': False}).encode(),
                                     method='PUT', headers={'Content-Type': 'application/json'})
    urllib.request.urlopen(request, timeout=60).close()
    if project['status'] == 'opened':
        for suffix in ('/nodes/stop', '/close'):
            urllib.request.urlopen(urllib.request.Request(path + suffix, method='POST'), timeout=60).close()
PY
  systemctl disable --now badass-p1.service
fi
echo 'MANUAL MODE: shared image sources in /home/vagrant/BGP/images; device configs in P1/P2/P3. Build images and create your own GNS3 project.'
