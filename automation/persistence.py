"""Optional export startup hooks, kept outside the manual equipment configs."""

def files(part, name, configs):
    """Return /etc/network files for one node; configs maps source names to text."""
    header = '#!/bin/sh\nset -e\nexport PATH=/usr/sbin:/usr/bin:/sbin:/bin\n'
    host = 'host' in name
    index = name[-1] if part != 'p1' else ('1' if host else '2')
    if part == 'p1':
        source = configs['_ael-mouz-1_host' if host else '_ael-mouz-2']
        result = {'p1-start.sh': source, 'restore.sh': header + 'exec sh /etc/network/p1-start.sh\n'}
    elif part == 'p2' and not host:
        result = {'p2-static.sh': configs[f'_ael-mouz-{index}_s'],
                  'p2-multicast.sh': configs[f'_ael-mouz-{index}_g'], 'p2-mode': 'multicast\n'}
        result['p2-start.sh'] = header + ("ip link delete vxlan10 2>/dev/null || true\n"
            "ip link delete br0 2>/dev/null || true\nip -4 addr flush dev eth0\n"
            "exec sh /etc/network/p2-$(cat /etc/network/p2-mode).sh\n")
        result['restore.sh'] = header + 'exec sh /etc/network/p2-start.sh\n'
    else:
        source = configs[f'_ael-mouz-{index}' + ('_host' if host else '')]
        result = {part + '-start.sh': source}
        if part == 'p3' and not host:
            linux, frr = source.split("vtysh <<'EOF'\n", 1)
            frr = frr.rsplit('\nEOF', 1)[0]
            frr = '\n'.join(line for line in frr.splitlines() if line not in ('configure terminal', 'end'))
            result['restore.sh'] = (header + linux + "cat > /etc/frr/frr.conf <<'FRR'\n"
                'frr defaults traditional\nservice integrated-vtysh-config\n' + frr + "\nFRR\n"
                'chown frr:frr /etc/frr/frr.conf\nchmod 640 /etc/frr/frr.conf\n')
        else:
            result['restore.sh'] = header + 'exec sh /etc/network/' + part + '-start.sh\n'
    result['interfaces'] = 'auto eth0\niface eth0 inet manual\n    up /bin/sh /etc/network/restore.sh\n'
    return result
