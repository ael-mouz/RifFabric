"""Shared VM setup/verification dispatcher. Invoked by automation/run.py."""
import argparse
import gzip
import importlib.util
import json
import shutil
import subprocess
import tempfile
import urllib.request
import uuid
import zipfile
from pathlib import Path

BASE = 'http://127.0.0.1:3080/v2'
def api(path, method='GET', data=None):
    request = urllib.request.Request(BASE + path, method=method, data=data,
                                    headers={'Content-Type': 'application/octet-stream'})
    with urllib.request.urlopen(request, timeout=180) as response:
        raw = response.read()
        return json.loads(raw) if raw else None

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['setup', 'verify'])
    parser.add_argument('part', choices=['p1', 'p2', 'p3'])
    parser.add_argument('--project', required=True)
    parser.add_argument('--mode', default='multicast', choices=['static', 'multicast'])
    args = parser.parse_args()
    if args.action == 'setup':
        # Never overwrite an existing project: verify it instead.
        matches = [p for p in api('/projects') if p['name'] == args.project]
        if len(matches) > 1:
            raise RuntimeError('Duplicate project names; select a unique name')
        if matches:
            pid = matches[0]['project_id']
        else:
            archive = Path(__file__).resolve().parent / (args.part.upper() + '.gns3project')
            with zipfile.ZipFile(archive) as source, tempfile.TemporaryFile() as images:
                with source.open('project-files/images/badass-images.tar.gz') as packed:
                    with gzip.GzipFile(fileobj=packed) as unpacked:
                        shutil.copyfileobj(unpacked, images)
                images.seek(0)
                subprocess.run(['docker', 'load'], stdin=images, check=True)
                project = json.loads(source.read('project.gns3'))
                project['name'] = args.project
                # Let GNS3 allocate ports; other running projects keep their consoles.
                for node in project['topology']['nodes']:
                    node['console'] = None
                    if node['node_type'] == 'docker':
                        node['properties']['aux'] = None
                with tempfile.TemporaryFile() as portable:
                    with zipfile.ZipFile(portable, 'w') as target:
                        for entry in source.infolist():
                            if entry.filename == 'project.gns3':
                                target.writestr(entry, json.dumps(project))
                            else:
                                with source.open(entry) as src, target.open(entry, 'w') as dst:
                                    shutil.copyfileobj(src, dst)
                    portable.seek(0)
                    pid = str(uuid.uuid4())
                    api('/projects/' + pid + '/import', 'POST', portable.read())
        api('/projects/' + pid + '/open', 'POST')
        path = '/projects/' + pid + '/nodes'
        if args.part == 'p3':
            for node in api(path):
                if node['properties'].get('image') == 'badass-router:1.1' and node['status'] != 'started':
                    api(path + '/' + node['node_id'] + '/start', 'POST')
            print('P3 routers started. Stop any running hosts before checking type 3 routes.')
        else:
            api(path + '/start', 'POST')
        print('Apply the equipment configs manually before verification.')
    else:
        spec = importlib.util.spec_from_file_location('part_check', str(Path(__file__).resolve().parent / 'verify.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        print(json.dumps(module.verify(args.project, args.mode), indent=2))

if __name__ == '__main__':
    main()
