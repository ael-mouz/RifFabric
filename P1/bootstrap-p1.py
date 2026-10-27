"""Restore P1 from the extracted manifest without duplicating nodes or projects."""
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent
spec = json.loads(Path(os.environ.get('BGP_P1_SPEC', ROOT / 'topology.json')).read_text())
BASE = 'http://127.0.0.1:3080/v2'
PID = spec['project_id']

def api(path, method='GET', data=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=None if data is None else json.dumps(data).encode(),
        headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            body = response.read()
            return json.loads(body) if body else None
    except urllib.error.HTTPError as error:
        raise RuntimeError(f'{method} {path}: {error.read().decode()}') from error

def docker(node, *command):
    return subprocess.run(['docker', 'exec', node['properties']['container_id'], *command],
                          check=True, text=True, capture_output=True).stdout

for attempt in range(60):
    try:
        api('/version')
        break
    except (OSError, RuntimeError):
        time.sleep(2)
else:
    raise RuntimeError('GNS3 did not become ready')

projects = api('/projects')
if not any(p['project_id'] == PID for p in projects):
    api('/projects', 'POST', {'project_id': PID, 'name': spec['name']})
path = '/projects/' + PID
api(path + '/open', 'POST')
api(path, 'PUT', {'auto_open': True, 'auto_start': True})
current = {n['node_id']: n for n in api(path + '/nodes')}
for desired in spec['nodes']:
    nid = desired['node_id']
    if nid not in current:
        current[nid] = api(path + '/nodes', 'POST', desired)
    node = current[nid]
    if node['name'] != desired['name'] or node['properties']['image'] != desired['properties']['image']:
        raise RuntimeError(f'Existing node {nid} differs from the saved manifest')
    interfaces = Path(node['node_directory']) / 'etc/network/interfaces'
    interfaces.parent.mkdir(parents=True, exist_ok=True)
    # Node-specific configuration: the reusable images retain no preset IPs.
    text = (ROOT / 'network' / (desired['name'] + '.interfaces')).read_text()
    interfaces.write_text(text)
    parent_stat = interfaces.parent.stat()
    os.chown(interfaces, parent_stat.st_uid, parent_stat.st_gid)

def endpoints(link):
    return sorted((n['node_id'], n['adapter_number'], n['port_number']) for n in link['nodes'])

links = api(path + '/links')
for desired in spec['links']:
    if not any(endpoints(link) == endpoints(desired) for link in links):
        api(path + '/links', 'POST', desired)
api(path + '/nodes/start', 'POST')
nodes = {n['name']: n for n in api(path + '/nodes')}
for name, address in spec['addresses'].items():
    # Also restore manually configured addresses on already-running containers.
    docker(nodes[name], 'ip', 'link', 'set', 'eth0', 'up')
    docker(nodes[name], 'ip', 'addr', 'replace', address, 'dev', 'eth0')
router = nodes['ael-mouz-2_router']
for attempt in range(30):
    try:
        for daemon in ('zebra', 'bgpd', 'ospfd', 'isisd'):
            docker(router, 'pgrep', '-x', daemon)
        break
    except subprocess.CalledProcessError:
        time.sleep(1)
else:
    raise RuntimeError('Required FRR daemons failed to start')
for source, target in [('ael-mouz-1_host', '192.0.2.2'), ('ael-mouz-2_router', '192.0.2.1')]:
    result = docker(nodes[source], 'ping', '-c', '3', '-W', '2', target)
    print(result, flush=True)
print('P1 restored: 2 running nodes, eth0 link, saved IPv4s, all FRR daemons, bidirectional ping.', flush=True)
