"""Test restoration with no existing project; remove only the disposable project."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import urllib.request
import uuid

root = Path(os.environ.get('BGP_P1_ROOT', '/opt/badass/P1'))
spec = json.loads((root / 'topology.json').read_text())
spec['project_id'] = str(uuid.uuid4())
spec['name'] = 'P1-RESTORE-TEST'
mapping = {node['node_id']: str(uuid.uuid4()) for node in spec['nodes']}
for index, node in enumerate(spec['nodes']):
    node['node_id'] = mapping[node['node_id']]
    node['console'] = 5014 + index * 2
    node['properties']['aux'] = 5015 + index * 2
for link in spec['links']:
    for endpoint in link['nodes']:
        endpoint['node_id'] = mapping[endpoint['node_id']]
project_url = 'http://127.0.0.1:3080/v2/projects/' + spec['project_id']
with tempfile.TemporaryDirectory() as temp:
    manifest = Path(temp) / 'test.json'
    manifest.write_text(json.dumps(spec))
    try:
        subprocess.run(['python3', str(root / 'bootstrap-p1.py')], check=True,
                       env={**os.environ, 'BGP_P1_SPEC': str(manifest)})
        print('PASS: P1 recreated from no project, nodes, or links.')
    finally:
        for suffix, method in [('/nodes/stop', 'POST'), ('', 'DELETE')]:
            request = urllib.request.Request(project_url + suffix, method=method)
            with urllib.request.urlopen(request, timeout=60) as response:
                response.read()
