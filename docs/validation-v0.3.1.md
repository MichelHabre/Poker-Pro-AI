# v0.3.1 release alignment and validation

Scope: approved PR21 head be7bdc2572acf4f2d567b361a101b102dbc1bfb1,
merged c81438eb14979f3f27ed939681794ebfcd5aa63f. Preserve14 development commits.
Separate preparation aligns metadata/assertions/CI/UI to0.3.1, derives build-test
baseline from actual pyproject and regenerates106 native response digests from
actual execution. Core/evaluator, mandatory dependencies, dependency locks,
private durable alpha.4 replay fixtures and historical evidence are unchanged.
Private npm tooling0.0.0 is not an engine/package-registry release.

## Local validation

macOS15.7.3, AppleM4Max36GiB, CPython3.12.16, Node22.17.1/npm10.9.2;
Pyodide0.27.7/Python3.12.7 and PokerKit0.7.8 in actual browsers.

- `.venv/bin/python -m pytest`:908 passed,1 slow deselected,23.96s.
- `.venv/bin/python -m pytest -m slow -s`:1 passed,908 deselected,24.54s;
  all2,598,960 category counts and7,462 ordered values verified.
- Strict mypy:32 production modules,22 scripts,1 build helper passed.
- Source archive inventory250 members at initial build: authored web/tests/docs
  and original fixtures retained, node_modules/dist/cache excluded. Additional
  release documentation is included by existing manifest rules. A clean rebuilt
  source-archive wheel installed in an independent venv passed both core-only
  and optional-PokerKit0.7.8 smoke modes at0.3.1. CI checks both modes on3.11–3.13.
- Strict TypeScript and static build passed;29 isolated build regressions passed.
- Browser suite passed51 actual cases in5.1min (17 each engine),106 native equivalence
  boundaries per browser, retained replay and all correction regressions. Final
  successful exact-head/main/tag outcomes and immutable run URLs are recorded
  in the official release record, not predicted here before completion.

## Clean artifacts and preservation

[Version-aligned inventory](static-inventory-v0.3.1.json) records all19 asset names,
bytes and SHA256, excluding manifest self-reference. Manifest additionally contains
engine0.3.1, exact wheel identity, Pyodide/PokerKit versions and source revision/
dirty status. Release artifact must have clean final-source provenance. No stale
0.3.0 wheel. Normal builds do not alter package-lock.json or vendor-lock.json.
Clean repeated builds matched inventory bytes and manifest, and the initial
version-aligned Linux PR artifact matched all19 macOS assets exactly; final-head
CI rechecks this after final README consistency corrections. The
isolated29-case suite also verifies failed-build preservation, missing11 required
lock keys, bad hashes/cached inputs, stale output and next-version/restoration.

Historical19-asset macOS/Linux byte-identity evidence and original performance/
screenshots remain separate. New version-aligned artifact sizes are not performance
measurements. Core, evaluator, historical fixtures/reports/benchmarks and original
screenshots are checked byte-identical against reviewed be7bdc2; all11 prior
annotated tags and10 release records are checked object/record-identical before
publication and after adding exactly one version. PR/commit history is never
rewritten. Source archive is rebuilt once all final docs are present.

## CI/publication gates

PR21 final-head eight jobs were successful. Its merged-main Python matrix:
https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48438345340
and browser:
https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48438345503
must finish successfully before release preparation is merged.
Preparation requires both push and PR Python/browser CI, then successful final-main
Python/browser CI, annotatedv0.3.1 tag and successful tag Python/browser CI before
regular release publication. Both workflows already run on unfiltered push,
including tags; browser workflow now explicitly documents this behavior.

No public deployment, Pages configuration or dispatch. Owner handoff is in
[deployment guide](playground-local-and-deployment.md). Release approval is distinct
from website redistribution authorization. Upstream license texts/notices retained;
project license undecided. Existing action deprecations are nonblocking. No V0.4,
new optimization, strategy, paid service or package registry publication. **$0**.
