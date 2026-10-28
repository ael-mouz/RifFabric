"""Read-only P2 configuration checks plus connectivity probes; run in the VM.

Example: sudo python3 p2.py --project P2-practice --mode multicast
The probes send pings and refresh host ARP entries; they do not change topology.
"""
import argparse
import json
import subprocess
import urllib.request


def api(path):
    with urllib.request.urlopen('http://127.0.0.1:3080/v2' + path, timeout=30) as response:
        return json.load(response)


def command(*args):
    result = subprocess.run(args, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f'{args}: {result.stderr or result.stdout}')
    return result.stdout


def verify(project, mode):
    projects = api('/projects')
    matches = [p for p in projects if project in (p['project_id'], p['name'])]
    if len(matches) != 1:
        raise RuntimeError('Select exactly one existing, opened project by name or UUID')
    pid = matches[0]['project_id']
    nodes = {n['name']: n for n in api('/projects/' + pid + '/nodes')}
    names = ['host_ael-mouz-1', 'host_ael-mouz-2',
             'router_ael-mouz-1', 'router_ael-mouz-2', 'switch_ael-mouz']
    assert set(nodes) == set(names), 'Expected exactly four Docker nodes and one switch'
    assert all(n['status'] == 'started' for n in nodes.values()), 'Start all nodes'

    def node(name, *args):
        return command('docker', 'exec', nodes[name]['properties']['container_id'], *args)

    def endpoint(name, adapter, port=0):
        return (nodes[name]['node_id'], adapter, port)

    expected = {
        frozenset((endpoint('host_ael-mouz-1', 0), endpoint('router_ael-mouz-1', 1))),
        frozenset((endpoint('host_ael-mouz-2', 0), endpoint('router_ael-mouz-2', 1))),
        frozenset((endpoint('router_ael-mouz-1', 0), endpoint('switch_ael-mouz', 0, 0))),
        frozenset((endpoint('router_ael-mouz-2', 0), endpoint('switch_ael-mouz', 0, 1))),
    }
    links = api('/projects/' + pid + '/links')
    actual = {frozenset((e['node_id'], e['adapter_number'], e['port_number'])
                        for e in link['nodes']) for link in links}
    assert actual == expected and len(links) == 4, 'Unexpected cables or adapters'
    report = {'project_id': pid, 'mode': mode, 'devices': {}, 'pings': {}}
    for index in (1, 2):
        for role, address in [('host', f'30.1.1.{index}'), ('router', f'10.1.1.{index}')]:
            name = f'{role}_ael-mouz-{index}'
            expected_image = 'badass-' + role + ':1.1'
            assert nodes[name]['properties']['image'] == expected_image
            addresses = json.loads(node(name, 'ip', '-j', 'address', 'show', 'eth0'))
            assert any(a.get('local') == address and a['prefixlen'] == 24
                       for a in addresses[0]['addr_info']), name + ' has wrong IPv4'
            report['devices'][name] = {'image': expected_image, 'eth0': address}
        router = f'router_ael-mouz-{index}'
        details = node(router, 'ip', '-d', 'link', 'show', 'vxlan10')
        assert 'vxlan id 10' in details and 'dstport 4789' in details
        assert 'mtu 1450' in details and 'master br0' in details
        if mode == 'multicast':
            assert 'group 239.1.1.1' in details and 'nolearning' not in details
        else:
            assert f'remote 10.1.1.{3-index}' in details and 'nolearning' in details
        assert 'master br0' in node(router, 'bridge', 'link', 'show', 'dev', 'eth1')
        # eth0 must remain a routed underlay port, outside the host/VXLAN bridge.
        underlay = json.loads(node(router, 'ip', '-j', 'link', 'show', 'eth0'))[0]
        assert 'master' not in underlay
        for daemon in ('zebra', 'bgpd', 'ospfd', 'isisd'):
            node(router, 'pgrep', '-x', daemon)
        report['devices'][router]['vxlan'] = details.strip()
    # Flush only neighbor caches, so a capture can demonstrate broadcast learning.
    for index in (1, 2):
        node(f'host_ael-mouz-{index}', 'ip', 'neigh', 'flush', 'dev', 'eth0')
    for index in (1, 2):
        for role, target in [('router', f'10.1.1.{3-index}'), ('host', f'30.1.1.{3-index}')]:
            name = f'{role}_ael-mouz-{index}'
            output = node(name, 'ping', '-c', '3', '-W', '2', target)
            assert ', 0% packet loss' in output
            report['pings'][name] = output.strip()
    report['mtu_test'] = node('host_ael-mouz-1', 'ping', '-c', '1', '-W', '2',
                              '-M', 'do', '-s', '1422', '30.1.1.2').strip()
    for index in (1, 2):
        router = f'router_ael-mouz-{index}'
        fdb = node(router, 'bridge', 'fdb', 'show', 'dev', 'vxlan10')
        report['devices'][router]['fdb'] = fdb.strip()
        if mode == 'multicast':
            mac = node(f'host_ael-mouz-{3-index}', 'cat', '/sys/class/net/eth0/address').strip()
            assert any(mac in line and f'dst 10.1.1.{3-index}' in line for line in fdb.splitlines())
    report['result'] = 'PASS'
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', default='P2-practice')
    parser.add_argument('--mode', choices=['static', 'multicast'], default='multicast')
    args = parser.parse_args()
    print(json.dumps(verify(args.project, args.mode), indent=2))
