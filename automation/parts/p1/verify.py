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
    assert len(nodes) == 2 and len(api(path + '/links')) == 1, 'Expected two nodes and one link'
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
    for role, address, peer in [('host', '192.0.2.1', '192.0.2.2'), ('router', '192.0.2.2', '192.0.2.1')]:
        addresses = json.loads(run(role, 'ip', '-j', 'addr', 'show', 'eth0'))
        assert any(a.get('local') == address and a['prefixlen'] == 30 for a in addresses[0]['addr_info'])
        run(role, 'ping', '-c', '3', '-W', '2', peer)
    link = api(path + '/links')[0]['nodes']
    assert {e['node_id'] for e in link} == {n['node_id'] for n in nodes}
    assert all(e['adapter_number'] == 0 and e['port_number'] == 0 for e in link)
    for daemon in ('zebra', 'bgpd', 'ospfd', 'isisd'):
        run('router', 'pgrep', '-x', daemon)
    return {'result': 'PASS', 'project': project, 'part': 'p1'}
