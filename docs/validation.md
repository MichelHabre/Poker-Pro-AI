# V0.1 validation record

Date: 2026-12-06. Local platform: macOS arm64, Python 3.12.16 in `.venv`,
pytest 8.4.2, mypy 1.18.2. The interpreter came from the local bundled runtime;
it is not a project dependency. Standard setup uses any available Python 3.11+.

| Executed command | Result |
| --- | --- |
| `python -m pip install --no-build-isolation --no-deps --no-index -e .` | Editable package built and installed successfully |
| `python -m pytest` | 11 passed; no skips or expected failures |
| `python -m mypy` | Success, no issues in 6 source files |
| `python -m pip check` | No broken requirements |

The first development dependency download failed under sandbox DNS restrictions.
A network-enabled retry succeeded. Dependencies were pinned in
`requirements-dev.txt` from that successful environment before installing PP.

The tests check static layer imports, standard-library-only core dependencies,
package importability, installed version/Python metadata, the typing marker,
and absence of runtime dependencies. They do not prove poker correctness or
solver strength. No rules or mathematical algorithms exist yet. Strict typing
currently checks package scaffolding, not a functional engine.

GitHub Actions is configured for Python 3.11 and 3.13 on Linux; those jobs have not
been executed here. This record does not claim cross-version or Linux validation.
The static import guard is a maintenance check, not a security sandbox; dynamic
imports and dependency injection still need human review. PokerKit has not been
installed, executed, benchmarked or independently validated. No external publication,
training, strategy evaluation, or interactive deployment occurred.
