"""Build local PP wheel and vendor only pinned Pyodide packages with SHA256 checks."""
from pathlib import Path
import hashlib,json,subprocess,sys,urllib.request,os
root=Path(__file__).resolve().parent
out=root/'dist';(out/'wheels').mkdir(parents=True,exist_ok=True)
env={**os.environ,'SOURCE_DATE_EPOCH':'1735689600'}
subprocess.run([sys.executable,'-m','pip','wheel','--no-index','--no-deps','--no-build-isolation','--wheel-dir',str(out/'wheels'),str(root.parent)],check=True,env=env,stdout=subprocess.DEVNULL)
cache=root/'.cache';cache.mkdir(exist_ok=True)
metadata=json.load(urllib.request.urlopen('https://pypi.org/pypi/pokerkit/0.7.8/json',timeout=30))
entry=next(p for p in metadata['urls'] if p['filename'].endswith('py3-none-any.whl'))
lockfile=root/'vendor-lock.json'
lock=json.loads(lockfile.read_text()) if lockfile.exists() else {}
assert not lock.get('pokerkit') or lock['pokerkit']==entry['digests']['sha256']
lock['pokerkit']=entry['digests']['sha256']
def download(url,destination,expected):
 if not destination.exists():destination.write_bytes(urllib.request.urlopen(url,timeout=30).read())
 assert hashlib.sha256(destination.read_bytes()).hexdigest()==expected,destination
 return destination
p=download(entry['url'],cache/entry['filename'],lock['pokerkit']);(out/'wheels'/p.name).write_bytes(p.read_bytes())
packages=json.loads((root/'node_modules/pyodide/pyodide-lock.json').read_text())['packages']
for name in ('packaging','micropip'):
 p=packages[name];destination=download('https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'+p['file_name'],cache/p['file_name'],p['sha256'])
 (out/'runtime'/p['file_name']).write_bytes(destination.read_bytes());lock[name]=p['sha256']
lockfile.write_text(json.dumps(lock,indent=2)+'\n')

# Unmodified upstream license texts travel with the static runtime distribution.
licenses={
 'PYODIDE_LICENSE.txt':'https://raw.githubusercontent.com/pyodide/pyodide/0.27.7/LICENSE',
 'CPYTHON_LICENSE.txt':'https://raw.githubusercontent.com/python/cpython/v3.12.7/LICENSE',
 'EMSCRIPTEN_LICENSE.txt':'https://raw.githubusercontent.com/emscripten-core/emscripten/3.1.58/LICENSE',
}
for name,url in licenses.items():
 destination=cache/name
 if not destination.exists():destination.write_bytes(urllib.request.urlopen(url,timeout=30).read())
 digest=hashlib.sha256(destination.read_bytes()).hexdigest()
 assert not lock.get(name) or lock[name]==digest
 lock[name]=digest;(out/'runtime'/name).write_bytes(destination.read_bytes())
lockfile.write_text(json.dumps(lock,indent=2)+'\n')
