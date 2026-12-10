"""Prepare reviewed pinned inputs. Ordinary builds never generate or edit locks."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tomllib
import urllib.request
import zipfile
from email.parser import BytesParser

ROOT = Path(__file__).resolve().parent
REQUIRED = {'pokerkit', 'packaging', 'micropip', 'PYODIDE_LICENSE.txt',
            'CPYTHON_LICENSE.txt', 'EMSCRIPTEN_LICENSE.txt', 'pyodide.js', 'pyodide.asm.js',
            'pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json'}


def prepare(out: Path) -> None:
    """Fail closed on missing/incorrect locks and validate exact wheel identities."""
    lock = json.loads((ROOT / 'vendor-lock.json').read_text())
    if set(lock) != REQUIRED or any(not isinstance(v, str) or len(v) != 64
                                   or any(c not in '0123456789abcdef' for c in v) for v in lock.values()):
        raise ValueError('Required reviewed vendor lock entries are missing or invalid')
    for name in ('pyodide.js', 'pyodide.asm.js', 'pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json'):
        if hashlib.sha256((out / 'runtime' / name).read_bytes()).hexdigest() != lock[name]:
            raise ValueError('Runtime input differs from reviewed lock')
    (out / 'wheels').mkdir(parents=True)
    cache = ROOT / '.cache'
    cache.mkdir(exist_ok=True)
    env = {**os.environ, 'SOURCE_DATE_EPOCH': '1735689600'}
    subprocess.run([sys.executable, '-m', 'pip', 'wheel', '--no-index', '--no-deps',
                    '--no-build-isolation', '--wheel-dir', str(out / 'wheels'), str(ROOT.parent)],
                   check=True, env=env, stdout=subprocess.DEVNULL)
    version = tomllib.loads((ROOT.parent / 'pyproject.toml').read_text())['project']['version']
    expected = f'poker_pro_ai-{version}-py3-none-any.whl'
    if sorted(p.name for p in (out / 'wheels').iterdir()) != [expected]:
        raise ValueError('Unexpected engine wheel inventory')
    verify_wheel(out / 'wheels' / expected, 'poker-pro-ai', version)

    def download(url: str, name: str, digest: str) -> Path:
        destination = cache / name
        if not destination.exists():
            # A failed integrity check is never retained as an authorized cache entry.
            data = urllib.request.urlopen(url, timeout=30).read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError('Downloaded input integrity mismatch')
            destination.write_bytes(data)
        if hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
            raise ValueError('Cached input integrity mismatch')
        return destination

    metadata = json.load(urllib.request.urlopen('https://pypi.org/pypi/pokerkit/0.7.8/json', timeout=30))
    entry = next(p for p in metadata['urls'] if p['filename'] == 'pokerkit-0.7.8-py3-none-any.whl')
    if entry['digests']['sha256'] != lock['pokerkit']:
        raise ValueError('Upstream PokerKit digest differs from reviewed lock')
    p = download(entry['url'], entry['filename'], lock['pokerkit'])
    verify_wheel(p, 'pokerkit', '0.7.8')
    (out / 'wheels' / p.name).write_bytes(p.read_bytes())
    packages = json.loads((ROOT / 'node_modules/pyodide/pyodide-lock.json').read_text())['packages']
    for name in ('packaging', 'micropip'):
        package = packages[name]
        if package['sha256'] != lock[name]:
            raise ValueError('Runtime package differs from reviewed lock')
        p = download('https://cdn.jsdelivr.net/pyodide/v0.27.7/full/' + package['file_name'],
                     package['file_name'], lock[name])
        (out / 'runtime' / p.name).write_bytes(p.read_bytes())
    licenses = {
        'PYODIDE_LICENSE.txt': 'https://raw.githubusercontent.com/pyodide/pyodide/0.27.7/LICENSE',
        'CPYTHON_LICENSE.txt': 'https://raw.githubusercontent.com/python/cpython/v3.12.7/LICENSE',
        'EMSCRIPTEN_LICENSE.txt': 'https://raw.githubusercontent.com/emscripten-core/emscripten/3.1.58/LICENSE',
    }
    for name, url in licenses.items():
        p = download(url, name, lock[name])
        (out / 'runtime' / name).write_bytes(p.read_bytes())


def verify_wheel(path: Path, name: str, version: str) -> None:
    """Read distribution metadata rather than trusting a filename prefix."""
    with zipfile.ZipFile(path) as archive:
        entries = [n for n in archive.namelist() if n.endswith('.dist-info/METADATA')]
        if len(entries) != 1:
            raise ValueError('Unexpected distribution metadata inventory')
        metadata = BytesParser().parsebytes(archive.read(entries[0]))
        if metadata['Name'] != name or metadata['Version'] != version:
            raise ValueError('Unexpected distribution identity/version')


if __name__ == '__main__':
    prepare(Path(sys.argv[1]).resolve())
