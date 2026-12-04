"""P1 checks inside the VM; selected project only."""
import json
import subprocess
import urllib.request

def verify(project, mode=None):
    def api(path):
        with urllib.request.urlopen('http://127.0.0.1:3080/v2' + path, timeout=30) as response:
            return json.load(response)
    matches = [p for p in api('/projects') if project in (p['name'], p['project_id'])]
    if len(matches) != 1:
        raise RuntimeError('Select exactly one existing P1 project')
    path = '/projects/' + matches[0]['project_id']
    nodes = api(path + '/nodes')
    assert len(nodes) == 2 and len(api(path + '/links')) == 0, 'Expected two nodes; no cable required'
    found = {}
    for n in nodes:
        assert n['status'] == 'started', 'Start both nodes'
        assert 'ael-mouz' in n['name'], 'Missing login in device name'
        role = 'host' if n['properties']['image'] == 'badass-host:1.1' else 'router'
        assert n['properties']['image'] == 'badass-' + role + ':1.1'
        assert role not in found
        found[role] = n
    def run(role, *args):
        return subprocess.check_output(['docker', 'exec', found[role]['properties']['container_id'], *args], text=True)
    run('host', 'busybox', 'echo', 'HOST_OK')
    for daemon in ('zebra', 'bgpd', 'ospfd', 'isisd'):
        run('router', 'pgrep', '-x', daemon)
    return {'result': 'PASS', 'project': project, 'part': 'p1'}
