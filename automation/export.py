"""Export a configured P1, P2 or P3 project with shared images.

Run on Windows: python automation/export.py --part p2 --project P2-practice
Stops the selected project briefly and restarts only nodes that were running.
It does not configure the network or modify the Docker images.
"""
import argparse
import copy
import json
import os
from pathlib import Path
import shutil
import urllib.error
import urllib.request
import zipfile

from persistence import files as startup_files

ROOT = Path(__file__).resolve().parents[1]
IMAGE_MEMBER = 'project-files/images/badass-images.tar.gz'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--part', required=True, choices=['p1', 'p2', 'p3'])
    parser.add_argument('--project', required=True)
    parser.add_argument('--url', default='http://127.0.0.1:' + os.environ.get('BGP_GNS3_PORT', '13080'))
    args = parser.parse_args()
    base = args.url.rstrip('/') + '/v2'

    def api(path, method='GET'):
        request = urllib.request.Request(base + path, method=method)
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                raw = response.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as error:
            raise RuntimeError(error.read().decode()) from error

    projects = [p for p in api('/projects') if args.project in (p['name'], p['project_id'])]
    if len(projects) != 1:
        raise RuntimeError('Select exactly one opened project by name or UUID')
    path = '/projects/' + projects[0]['project_id']
    nodes = api(path + '/nodes')
    expected_nodes, expected_links = {'p1': (2, 1), 'p2': (5, 4), 'p3': (7, 6)}[args.part]
    if len(nodes) != expected_nodes or len(api(path + '/links')) != expected_links:
        raise RuntimeError('Unexpected node/link count for the selected part')
    image = ROOT / 'images/badass-images.tar.gz'
    if not image.is_file():
        raise FileNotFoundError(image)
    output = ROOT / args.part.upper() / (args.part.upper() + '.gns3project')
    downloaded = output.with_suffix('.download.tmp')
    packed = output.with_suffix('.package.tmp')
    running = [n['node_id'] for n in nodes if n['status'] == 'started']
    try:
        api(path + '/nodes/stop', 'POST')
        try:
            with urllib.request.urlopen(base + path + '/export?include_images=yes', timeout=180) as source:
                with downloaded.open('wb') as target:
                    shutil.copyfileobj(source, target, 1024 * 1024)
        finally:
            for node_id in running:
                api(path + '/nodes/' + node_id + '/start', 'POST')
        with zipfile.ZipFile(downloaded) as source, zipfile.ZipFile(packed, 'w') as target:
            for entry in source.infolist():
                if entry.filename == IMAGE_MEMBER:
                    continue
                if entry.is_dir():
                    target.writestr(copy.copy(entry), b'')
                else:
                    with source.open(entry) as src, target.open(copy.copy(entry), 'w') as dst:
                        shutil.copyfileobj(src, dst, 1024 * 1024)
            # GNS3 2.2 does not bundle Docker images automatically.
            target.write(image, IMAGE_MEMBER, compress_type=zipfile.ZIP_STORED)
        with zipfile.ZipFile(packed) as archive:
            assert archive.testzip() is None, 'ZIP integrity check failed'
            topology = json.loads(archive.read('project.gns3'))['topology']
            for node in topology['nodes']:
                if node['node_type'] != 'docker':
                    continue
                assert node['properties']['image'] in ('badass-host:1.1', 'badass-router:1.1')
                prefix = 'project-files/docker/' + node['node_id'] + '/etc/network/'
                assert prefix + 'interfaces' in archive.namelist()
                configs = {p.name: p.read_text() for p in (ROOT / args.part.upper()).glob('_ael*')}
                expected = startup_files(args.part, node['name'], configs)
                for filename, text in expected.items():
                    assert archive.read(prefix + filename) == text.encode(), 'Sync startup hook: ' + filename

                if args.part == 'p1':
                    continue
                if args.part == 'p3':
                    index = int(node['name'].rsplit('-', 1)[1])
                    suffix = '_host' if node['name'].startswith('host') else ''
                    config = ROOT / 'P3' / f'_ael-mouz-{index}{suffix}'
                    assert archive.read(prefix + 'p3-start.sh') == config.read_bytes(), 'Sync P3 startup configs before exporting'
                    continue
                assert prefix + 'p2-start.sh' in archive.namelist()
                if node['name'].startswith('router'):
                    index = 1 if node['name'].endswith('-1') else 2
                    for name in ('p2-static.sh', 'p2-multicast.sh', 'p2-mode'):
                        assert prefix + name in archive.namelist()
                    assert archive.read(prefix + 'p2-mode').strip() == b'multicast'
                    for suffix, startup in (('s', 'p2-static.sh'), ('g', 'p2-multicast.sh')):
                        source = ROOT / 'P2' / f'_ael-mouz-{index}_{suffix}'
                        assert archive.read(prefix + startup) == source.read_bytes(), 'Sync node configs before exporting'
                else:
                    index = 1 if node['name'].endswith('-1') else 2
                    source = ROOT / 'P2' / f'_ael-mouz-{index}_host'
                    assert archive.read(prefix + 'p2-start.sh') == source.read_bytes(), 'Sync host config before exporting'
        packed.replace(output)
        print(f'Exported and validated {output}')
        print('Includes per-node persistent network files and the shared Docker archive.')
        print('A manual importer must explicitly docker load the embedded image archive.')
    finally:
        downloaded.unlink(missing_ok=True)
        packed.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
