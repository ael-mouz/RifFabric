"""One host entry point for optional setup, verification and export."""
import argparse
from pathlib import Path
import subprocess
import sys
import re
import shlex
ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['setup', 'verify', 'export'])
    parser.add_argument('part', choices=['p1', 'p2', 'p3'])
    parser.add_argument('--project', help='GNS3 project name (default P1-ael-mouz / P2-ael-mouz / P3-ael-mouz)')
    parser.add_argument('--mode', default='multicast', choices=['static', 'multicast'])
    args = parser.parse_args()
    project = args.project or {'p1': 'P1-ael-mouz', 'p2': 'P2-ael-mouz', 'p3': 'P3-ael-mouz'}[args.part]
    if args.action == 'export':
        subprocess.run([sys.executable, str(ROOT/'automation/export.py'), '--part', args.part, '--project', project], check=True)
        return
    def vagrant(*command, capture=False):
        return subprocess.run(['vagrant', *command], cwd=ROOT, check=True,
                              text=True, capture_output=capture)
    # Each invocation owns its upload directory, including concurrent runs.
    work = vagrant('ssh', '-c', 'mktemp -d /tmp/bgp-automation.XXXXXXXXXX', capture=True).stdout.strip()
    if not re.fullmatch(r'/tmp/bgp-automation\.[A-Za-z0-9]{10}', work):
        raise RuntimeError('Unexpected guest temporary directory: ' + repr(work))
    try:
        vagrant('upload', 'automation/guest.py', work + '/guest.py')
        if args.action == 'setup':
            archive = args.part.upper() + '/' + args.part.upper() + '.gns3project'
            vagrant('upload', archive, work + '/' + args.part.upper() + '.gns3project')
        else:
            vagrant('upload', 'automation/parts/' + args.part + '/verify.py', work + '/verify.py')
        command = ['sudo', 'python3', '-B', work + '/guest.py', args.action, args.part,
                   '--project', project, '--mode', args.mode]
        vagrant('ssh', '-c', shlex.join(command))
    finally:
        try:
            vagrant('ssh', '-c', 'sudo rm -rf -- ' + shlex.quote(work))
        except subprocess.CalledProcessError:
            print('Could not remove temporary uploads: ' + work, file=sys.stderr)

if __name__ == '__main__':
    main()
