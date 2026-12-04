"""P3 configuration and live EVPN checks; run through the shared dispatcher.

Sends pings and refreshes host neighbor caches. No topology/config changes.
"""
import json
import subprocess
import time
import urllib.request


def api(path):
    with urllib.request.urlopen('http://127.0.0.1:3080/v2' + path, timeout=30) as response:
        return json.load(response)


def command(*args):
    result = subprocess.run(args, text=True, capture_output=True, timeout=30)
    if result.returncode:
        raise RuntimeError(f'{args}: {result.stderr or result.stdout}')
    return result.stdout


def route_paths(value):
    """Flatten FRR's nested RD/prefix/path JSON representation."""
    if isinstance(value, dict):
        if 'routeType' in value and value.get('valid'):
            yield value
        for child in value.values():
            yield from route_paths(child)
    elif isinstance(value, list):
        for child in value:
            yield from route_paths(child)


def verify(project, mode=None):
    matches = [p for p in api('/projects') if project in (p['name'], p['project_id'])]
    assert len(matches) == 1, 'Select exactly one existing P3 project'
    pid = matches[0]['project_id']
    path = '/projects/' + pid
    nodes = {n['name'].replace('-ael-mouz-', '_ael-mouz-'): n for n in api(path + '/nodes')}
    routers = [f'router_ael-mouz-{i}' for i in range(1, 5)]
    hosts = [f'host_ael-mouz-{i}' for i in range(1, 4)]
    assert set(nodes) == set(routers + hosts), 'Expected four routers and three hosts'
    assert all(n['status'] == 'started' for n in nodes.values()), 'Start all seven nodes'

    def run(name, *args):
        return command('docker', 'exec', nodes[name]['properties']['container_id'], *args)

    def vty(name, text):
        return json.loads(run(name, 'vtysh', '-c', text + ' json'))

    def endpoint(name, adapter):
        return (nodes[name]['node_id'], adapter, 0)

    expected = set()
    for i in range(2, 5):
        expected.add(frozenset((endpoint(routers[0], i-2), endpoint(routers[i-1], i-2))))
        expected.add(frozenset((endpoint(routers[i-1], 1 if i == 2 else 0), endpoint(hosts[i-2], 0))))
    links = api(path + '/links')
    actual = {frozenset((e['node_id'], e['adapter_number'], e['port_number']) for e in l['nodes']) for l in links}
    assert len(links) == 6 and actual == expected, 'Unexpected P3 cable/adapter mapping'
    for name in routers + hosts:
        role = 'router' if name in routers else 'host'
        assert nodes[name]['properties']['image'] == 'badass-' + role + ':1.1'

    def address(name, device, ip, prefix):
        data = json.loads(run(name, 'ip', '-j', 'addr', 'show', device))
        assert any(a.get('local') == ip and a['prefixlen'] == prefix for a in data[0]['addr_info']), (name, device, ip)

    for i, name in enumerate(routers, 1):
        address(name, 'lo', f'1.1.1.{i}', 32)
        for daemon in ('zebra', 'bgpd', 'ospfd', 'isisd'):
            run(name, 'pgrep', '-x', daemon)
        ports = [(j-2, 4*(j-2)+1) for j in range(2, 5)] if i == 1 else [(i-2, 4*(i-2)+2)]
        for port, last in ports:
            address(name, f'eth{port}', f'10.1.1.{last}', 30)
            assert 'master' not in json.loads(run(name, 'ip', '-j', 'link', 'show', f'eth{port}'))[0]
        if i > 1:
            detail = run(name, 'ip', '-d', 'link', 'show', 'vxlan10')
            assert all(s in detail for s in ('vxlan id 10', f'local 1.1.1.{i}', 'dstport 4789', 'nolearning', 'mtu 1450', 'master br0'))
            assert ' remote ' not in detail and ' group ' not in detail.split('vxlan id 10', 1)[1].split('bridge_slave')[0], 'Do not configure static or multicast remote VTEPs'
            access = 'eth1' if i == 2 else 'eth0'
            assert 'master br0' in run(name, 'bridge', 'link', 'show', 'dev', access)
            assert 'mtu 1450' in run(name, 'ip', 'link', 'show', access)
            assert 'learning off' in run(name, 'bridge', '-d', 'link', 'show', 'dev', 'vxlan10')
    for i, name in enumerate(hosts, 1):
        address(name, 'eth0', f'30.1.1.{i}', 24)
        assert 'mtu 1450' in run(name, 'ip', 'link', 'show', 'eth0')
        assert not run(name, 'ip', 'route', 'show', 'default').strip(), 'Hosts need no default route'

    report = {'part': 'p3', 'project_id': pid, 'control_plane': {}, 'pings': {}}
    deadline = time.monotonic() + 90
    while True:
        try:
            for i, name in enumerate(routers, 1):
                peers = vty(name, 'show bgp l2vpn evpn summary')['peers']
                expected_peers = {f'1.1.1.{j}' for j in ([2, 3, 4] if i == 1 else [1])}
                assert set(peers) == expected_peers and all(p['state'] == 'Established' for p in peers.values()), name + ' BGP not converged'
                ospf = vty(name, 'show ip ospf neighbor')['neighbors']
                assert set(ospf) == expected_peers and all(p['state'].startswith('Full') for group in ospf.values() for p in group), name + ' OSPF not Full'
                routes = list(route_paths(vty(name, 'show bgp l2vpn evpn route')))
                assert {p['ip'] for p in routes if p['routeType'] == 3} == {'1.1.1.2', '1.1.1.3', '1.1.1.4'}, name + ' missing type 3 routes'
                if i > 1:
                    vni = vty(name, 'show evpn vni')['10']
                    assert set(vni.get('remoteVteps', [])) == {f'1.1.1.{j}' for j in range(2, 5) if j != i}, 'VTEPs not installed'
                report['control_plane'][name] = {'bgp': 'Established', 'ospf': 'Full', 'type3': 3}
            break
        except (AssertionError, KeyError) as error:
            if time.monotonic() >= deadline:
                raise AssertionError('P3 control-plane convergence timed out: ' + str(error)) from error
            time.sleep(2)
    rr_config = run(routers[0], 'vtysh', '-c', 'show running-config')
    assert 'bgp listen range 1.1.1.0/29 peer-group ibgp' in rr_config
    assert 'neighbor ibgp route-reflector-client' in rr_config
    assert 'neighbor ibgp remote-as 65000' in rr_config
    for peer in vty(routers[0], 'show bgp l2vpn evpn summary')['peers'].values():
        assert peer.get('dynamicPeer') is True, 'RR must accept leaves dynamically'
    group = vty(routers[0], 'show bgp peer-group')['ibgp']
    assert set(group['members']) == {'1.1.1.2', '1.1.1.3', '1.1.1.4'}
    assert all(member['dynamic'] for member in group['members'].values())
    for i, name in enumerate(routers, 1):
        kernel = json.loads(run(name, 'ip', '-j', 'route'))
        for j in range(1, 5):
            if i == j:
                continue
            assert any(r['dst'].split('/')[0] == f'1.1.1.{j}' and r.get('protocol') == 'ospf' for r in kernel), 'Missing OSPF loopback route'
            run(name, 'ping', '-c', '1', '-W', '2', f'1.1.1.{j}')
    for name in hosts:
        run(name, 'ip', 'neigh', 'flush', 'dev', 'eth0')
    for i, name in enumerate(hosts, 1):
        for j in range(1, 4):
            if i != j:
                report['pings'][f'{i}->{j}'] = run(name, 'ping', '-c', '3', '-W', '2', f'30.1.1.{j}').strip()
                assert '0% packet loss' in report['pings'][f'{i}->{j}']
        run(name, 'ping', '-c', '1', '-W', '2', '-M', 'do', '-s', '1422', f'30.1.1.{i % 3 + 1}')
    macs = {i: run(name, 'cat', '/sys/class/net/eth0/address').strip() for i, name in enumerate(hosts, 1)}
    for i, name in enumerate(routers, 1):
        routes = list(route_paths(vty(name, 'show bgp l2vpn evpn route')))
        assert set(macs.values()) <= {p['mac'] for p in routes if p['routeType'] == 2}, name + ' missing host type 2 routes'
        if i > 1:
            fdb = json.loads(run(name, 'bridge', '-j', 'fdb', 'show', 'dev', 'vxlan10'))
            for host, mac in macs.items():
                leaf = host + 1
                if leaf != i:
                    assert any(e['mac'] == mac and e.get('dst') == f'1.1.1.{leaf}' and e.get('flags') and 'extern_learn' in e['flags'] for e in fdb), 'Missing EVPN-installed FDB entry'
                    assert any(p.get('mac') == mac and p.get('peerId') == '1.1.1.1' and any(n.get('ip') == f'1.1.1.{leaf}' for n in p.get('nexthops', [])) for p in routes), 'RR must preserve originating VTEP next hop'
    report['host_macs'] = macs
    report['result'] = 'PASS'
    return report
