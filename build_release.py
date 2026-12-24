"""Build an unpacked-root deterministic archive and a separately deployable pin."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent

def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args])


def build(out):
    rev=git('rev-parse','HEAD').decode().strip()
    paths=git('ls-tree','-r','--name-only',rev).decode().splitlines()
    files={}
    for path in paths:
        if path in ('VERSION','README.md','manifest.yaml') or (path.startswith(('alice/','install/','protocols/','schedules/','skills/','tests/')) and path.endswith('.md')):
            if not git('ls-tree',rev,'--',path).startswith(b'100644 '):
                raise ValueError(path)
            files[path]=git('show',rev+':'+path)
    version=files['VERSION'].decode().strip()
    if ('version: '+version) not in files['manifest.yaml'].decode().splitlines():
        raise ValueError('version mismatch')
    out.mkdir(parents=True,exist_ok=True)
    archive=out/('alice-'+version+'.zip')
    with ZipFile(archive,'w') as z:
        for path,data in files.items():
            z.writestr(ZipInfo(path),data)
    pin=dict(repository='luofs8/aios-assistant',version=version,commit=rev,archive=archive.name,
             archive_url='https://mcp.luofs.com/alice/archive/'+archive.name,
             archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
             files={p:hashlib.sha256(b).hexdigest() for p,b in files.items()})
    (out/'release.json').write_text(json.dumps(pin,indent=2,sort_keys=True)+'\n')
    print(version,rev,len(files),pin['archive_sha256'])

if __name__=='__main__':
    build(Path(sys.argv[1]))
