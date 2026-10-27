"""Package the checked-in P1 sources without relying on historical VM snapshots.

Run from any working directory: python automation/p1/package.py
The Docker archive must already exist; rebuild it with automation/p1/build-images.sh.
"""
import gzip
from pathlib import Path
import tarfile

AUTOMATION = Path(__file__).resolve().parent
P1 = AUTOMATION.parents[1] / 'P1'
ITEMS = {'host': P1 / 'host', 'router': P1 / 'router', 'network': P1 / 'network',
         'topology.json': AUTOMATION / 'topology.json',
         'bootstrap-p1.py': AUTOMATION / 'bootstrap-p1.py',
         'images/p1-docker-images.tar.gz': P1 / 'images/p1-docker-images.tar.gz'}


def metadata(info):
    info.uid = info.gid = info.mtime = 0
    info.uname = info.gname = ''
    info.mode = 0o755 if info.isdir() or info.name.endswith('.sh') else 0o644
    info.pax_headers = {}
    return info


def main():
    for source in ITEMS.values():
        if not source.exists():
            raise FileNotFoundError(source)
    output = AUTOMATION / 'p1-payload.tar.gz'
    temporary = output.with_suffix('.tmp')
    try:
        with temporary.open('wb') as raw:
            with gzip.GzipFile(filename='', fileobj=raw, mode='wb', mtime=0) as compressed:
                with tarfile.open(fileobj=compressed, mode='w') as archive:
                    for item, source in ITEMS.items():
                        archive.add(source, arcname=item, filter=metadata)
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f'Packaged {output}')


if __name__ == '__main__':
    main()
