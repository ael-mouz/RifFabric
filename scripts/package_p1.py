"""Package the checked-in P1 sources without relying on historical VM snapshots.

Run from any working directory: python scripts/package_p1.py
The Docker archive must already exist; rebuild it in Linux with P1/build-images.sh.
"""
import gzip
from pathlib import Path
import tarfile

P1 = Path(__file__).resolve().parents[1] / 'P1'
ITEMS = ('host', 'router', 'network', 'topology.json', 'bootstrap-p1.py',
         'images/p1-docker-images.tar.gz')


def metadata(info):
    info.uid = info.gid = info.mtime = 0
    info.uname = info.gname = ''
    info.mode = 0o755 if info.isdir() or info.name.endswith('.sh') else 0o644
    info.pax_headers = {}
    return info


def main():
    for item in ITEMS:
        if not (P1 / item).exists():
            raise FileNotFoundError(P1 / item)
    output = P1 / 'p1-payload.tar.gz'
    temporary = output.with_suffix('.tmp')
    try:
        with temporary.open('wb') as raw:
            with gzip.GzipFile(filename='', fileobj=raw, mode='wb', mtime=0) as compressed:
                with tarfile.open(fileobj=compressed, mode='w') as archive:
                    for item in ITEMS:
                        archive.add(P1 / item, arcname=item, filter=metadata)
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f'Packaged {output}')


if __name__ == '__main__':
    main()
