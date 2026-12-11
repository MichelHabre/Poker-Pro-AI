"""Rebuild an sdist wheel and exercise core-only/optional installed game validation.

Run with the development interpreter (setuptools available). All generated packages
and isolated environments live in a temporary directory, never in the source tree.
"""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from typing import Any
import zipfile


def main() -> None:
    """Validate shipped source/typing/new research and durable wheel smoke boundaries."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--optional-wheel', required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    optional = args.optional_wheel.resolve()
    evidence: dict[str, Any] = {
        'source_sha': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        'source_dirty': bool(subprocess.check_output(['git', 'status', '--porcelain'], text=True)),
        'command': [sys.executable, *sys.argv], 'steps': [], 'failed_cases': [],
    }

    def run(command: list[str], cwd: Path) -> str:
        completed = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
        evidence['steps'].append({'command': command, 'returncode': completed.returncode,
                                  'stdout': completed.stdout, 'stderr': completed.stderr})
        if completed.returncode:
            raise RuntimeError('distribution validation command failed')
        return completed.stdout

    try:
        with tempfile.TemporaryDirectory(prefix='pp-v04a-distribution-') as temporary:
            base = Path(temporary).resolve()
            run([sys.executable, '-c',
                 'from setuptools.build_meta import build_sdist; build_sdist(' + repr(str(base)) + ')'], root)
            archive = next(base.glob('*.tar.gz'))
            evidence['source_archive_sha256'] = hashlib.sha256(archive.read_bytes()).hexdigest()
            extracted = base / 'source'
            extracted.mkdir()
            with tarfile.open(archive) as source:
                for member in source.getmembers():
                    target = (extracted / member.name).resolve()
                    if not target.is_relative_to(extracted) or not (member.isfile() or member.isdir()):
                        raise ValueError('unsafe source archive member')
                for member in source.getmembers():
                    target = extracted / member.name
                    if member.isdir():
                        target.mkdir(parents=True, exist_ok=True)
                    else:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        stream = source.extractfile(member)
                        if stream is None:
                            raise ValueError('missing archive payload')
                        with stream:
                            target.write_bytes(stream.read())
            project = next(extracted.iterdir())
            required = ['src/poker_pro_ai/core/extensive_game.py',
                        'src/poker_pro_ai/research/kuhn.py',
                        'src/poker_pro_ai/research/kuhn_reference.py',
                        'src/poker_pro_ai/research/kuhn_validation.py',
                        'src/poker_pro_ai/core/strategy_evaluation.py',
                        'src/poker_pro_ai/research/kuhn_profiles.py',
                        'src/poker_pro_ai/research/kuhn_strategy_reference.py',
                        'src/poker_pro_ai/research/kuhn_strategy_validation.py',
                        'src/poker_pro_ai/py.typed', 'tests/test_kuhn.py',
                        'tests/test_strategy_evaluation.py',
                        'docs/decisions/0010-finite-game-foundation.md',
                        'docs/decisions/0011-exact-strategy-evaluation.md',
                        'docs/strategy-evaluation-v1.md']
            for path in required:
                if not (project / path).is_file():
                    raise ValueError('source archive missing ' + path)
            evidence['source_archive_required_entries'] = required
            wheels = base / 'wheels'
            run([sys.executable, '-m', 'pip', 'wheel', '--no-build-isolation', '--no-deps',
                 '--no-index', '--wheel-dir', str(wheels), str(project)], base)
            wheel = next(wheels.glob('*.whl'))
            evidence['rebuilt_wheel_sha256'] = hashlib.sha256(wheel.read_bytes()).hexdigest()
            with zipfile.ZipFile(wheel) as package:
                for path in (p for p in required if p.startswith('src/')):
                    if path.removeprefix('src/') not in package.namelist():
                        raise ValueError('wheel missing ' + path)
            environment = base / 'installed'
            run([sys.executable, '-m', 'venv', str(environment)], base)
            python = str(environment / 'bin/python')
            run([python, '-m', 'pip', 'install', '--no-deps', '--no-index', str(wheel)], base)
            smoke = str(project / 'scripts/smoke_distribution.py')
            run([python, '-I', smoke, '--expected-version', '0.4.0a1'], base)
            run([python, '-m', 'pip', 'install', '--no-deps', '--no-index', str(optional)], base)
            run([python, '-I', smoke, '--expected-version', '0.4.0a1', '--evaluation'], base)
            evidence['core_only_and_optional'] = 'passed'
    except Exception as error:
        evidence['failed_cases'].append(str(error))
        raise
    finally:
        args.output.write_text(json.dumps(evidence, indent=2) + '\n')
    print('Source archive, rebuilt wheel, py.typed, core-only and optional validation passed')


if __name__ == '__main__':
    main()
