"""Export a configured P1, P2 or P3 project with shared images.

Run on Windows: python automation/export.py --part p2 --project P2-ael-mouz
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
    expected_nodes, expected_links = {'p1': (2, 0), 'p2': (5, 4), 'p3': (7, 6)}[args.part]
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
            project = json.loads(source.read('project.gns3'))
            project['name'] = args.part.upper() + '-ael-mouz'
            for node in project['topology']['nodes']:
                if 'ael-mouz' not in node['name']:
                    raise ValueError('Missing ael-mouz in ' + node['name'])
                node['console'] = None
                if node['node_type'] == 'docker':
                    node['properties'].update(container_id=None, aux=None)
            if args.part == 'p1':
                project['topology']['links'] = []
            target.writestr('project.gns3', json.dumps(project, indent=4))
            for node in project['topology']['nodes']:
                if node['node_type'] == 'docker':
                    prefix = 'project-files/docker/' + node['node_id'] + '/etc/network/'
                    target.writestr(prefix + 'interfaces', '# Apply equipment configs manually.\n')
                    target.writestr(prefix + '.gns3_perms', '')
            # GNS3 2.2 does not bundle Docker images automatically.
            target.write(image, IMAGE_MEMBER, compress_type=zipfile.ZIP_STORED)
        with zipfile.ZipFile(packed) as archive:
            assert archive.testzip() is None, 'ZIP integrity check failed'
            topology = json.loads(archive.read('project.gns3'))['topology']
            for node in topology['nodes']:
                if node['node_type'] != 'docker':
                    continue
                assert node['properties']['image'] in ('badass-host:1.1', 'badass-router:1.1')
        packed.replace(output)
        print(f'Exported and validated {output}')
        print('Includes the manual topology and shared Docker archive; apply equipment configs after starting.')
        print('A manual importer must explicitly docker load the embedded image archive.')
    finally:
        downloaded.unlink(missing_ok=True)
        packed.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
