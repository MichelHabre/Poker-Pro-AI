# V0.4A alpha publication validation

Final owner approval covers reviewed PR #24 head
`0d0d8ee874bfecebc1069c0bd0a66d4d3cd3570d`, a separate release-alignment PR,
history-preserving merges, annotated `v0.4.0-alpha.1` and official GitHub prerelease.
Python package version is **0.4.0a1**. Deployment, registry publication and V0.4B
remain outside this approval.

## Implementation merge

PR #24 merged as `d02ee10984e91db3c3220882046d810f5c0ff2df` with all eight commits.
Approved synthetic merge6ce5b2b had the expected base/head parents and identical tree.
All eight approved-head jobs were rechecked before merging. All four implementation-
merged-main jobs passed: [Python3.11–3.13](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48655177077)
and [browser](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48655176912).
Logs confirm1,025 normal tests, exhaustive2,598,960 hands/7,462 values, strict typing,
both wheel modes,29 build checks,51 browser cases and106 native comparisons/browser.

## Release-only changes

- Align pyproject, installed version assertion, Python CI wheel glob and both smoke
  checks, including both standalone distribution-verifier invocations, to0.4.0a1.
- Browser build-regression harness now accepts stable/alpha package baselines and
  selects a distinct valid version:0.3.1 ->0.3.2 or0.4.0a1 ->0.4.0a2. Existing build
  transition/restoration,29 checks, lock/integrity and failure-preservation checks stay.
- Regenerate current native reference using installed alpha:10 cases/106 boundaries;
  changes are version provenance and derived response hashes. Historical replay
  fixtures, dependency locks and immutablev0.3.1 inventory remain unchanged.
- Update current docs and ADR0010 acceptance. No source under src/poker_pro_ai changes;
  no algorithm, optimization, frontend behavior or dependency change.

## Reproduction and evidence

Use the existing development environment and pinned browser installations:

```sh
.venv/bin/python -m pip install --no-index --no-build-isolation --no-deps -e .
.venv/bin/python -m pytest
.venv/bin/python -m pytest -m slow -s
.venv/bin/python -m mypy
.venv/bin/python -m mypy scripts/*.py
.venv/bin/python -m mypy web/prepare.py
.venv/bin/python scripts/validate_kuhn.py --output /tmp/alpha-kuhn.json
.venv/bin/python scripts/validate_game_distribution.py \
  --output /tmp/alpha-distribution.json \
  --optional-wheel web/.cache/pokerkit-0.7.8-py3-none-any.whl
.venv/bin/python -m web.native_cases
npm run typecheck --prefix web
npm run build --prefix web
npm run test:build --prefix web
BROWSERS=all PLAYWRIGHT_BROWSERS_PATH=/tmp/pp-v03f-browsers npm test --prefix web
```

Release-alignment local results are recorded below with new raw evidence. The [original independent validation](validation-v0.4a.md) and all original
[raw measurements](benchmarks/v0.4a/) remain unchanged. Original measured workload:
3.675ms,66,998bytes traced peak,21,839,872bytes process peak RSS; single instrumented
Kuhn/reference comparison plus negative budgets, not strategy or application latency.
AppleM4Max36GiB,macOS15.7.3arm64,CPython3.12.16; Node22.17.1/npm10.9.2;
Playwright1.56.1,Pyodide0.27.7/Python3.12.7,PokerKit0.7.8. Native3.11–3.13 is remote CI.

## Publication gates and preservation

The release-alignment PR needs all eight final-head push/PR jobs; then its merge
needs all four final-main jobs. Annotate/tag only that exact validated final main;
all four tag jobs must pass before official prerelease publication. The release
record holds post-commit release-alignment PR/head/synthetic/merge, final commit,
tag object/target and CI links, avoiding self-referential source hashes in commits.

Keep v0.3.1 latest regular and deployed at2f9666ff275d7cff287f6225bcf5828371b45941.
No deployment dispatch, protection/workflow/inventory change. Read-only public checks
verify all19 assets/14,340,755 logical bytes against the original inventory, not an
alpha-built wheel. Preserve12 historical annotated tags/11 releases; alpha.1 adds
one tag/release. All historical reports/screenshots/benchmarks/fixtures stay intact.

Limitations retained: generic providers must supply immutable/hashable states,
progress-sensitive equality and pure terminating callbacks; bounded traversal is not
a hostile-code or universal memory sandbox. Independent reference is separate original
code, not an external evaluator. Kuhn correctness/recall is not NLHE strategic strength
or solving readiness. No strategy utility/best response/exploitability/CFR/training.
Keep LIMITED bounded research, large-scale solving/training NOT EVALUATED, unestablished
full strategic latency, heads-up executable NLHE, scripted opponents, uncertified
physical mobile, targeted privacy checks, browser-local execution, undecided license,
nonblocking Node.js Actions warnings and deferred initial math-placeholder issue.
No V0.4B. Paid expenditure remains **$0 CAD**.


## Completed local alpha validation

Clean source `9eaa52cb6614bddbf451a65f66031044764eb819`, installed0.4.0a1:
**1,025 normal tests passed**,1 slow deselected; separate exhaustive run1 passed,
2,598,960 hands/7,462 ordered values (24.718879s enumeration,24.95s pytest wall time).
Strict mypy37 production/research modules,24 scripts,1 web helper all pass. Strict
TypeScript, clean build and all29 build regression checks pass, including actual
0.4.0a1 ->0.4.0a2 ->0.4.0a1. Stable/alpha/NaN selection probes pass. Both locks unchanged.
All51 Playwright cases pass across Chromium/Firefox/WebKit,106 native comparison
boundaries per browser; no retries or skipped cases. Source archive, rebuilt wheel,
py.typed and installed core-only/optional evaluator smoke checks pass with0.4.0a1.

[Raw local commands/logs](benchmarks/v0.4a-release/local-regression.json),
[alpha Kuhn evidence](benchmarks/v0.4a-release/kuhn.json) and
[source/wheel evidence](benchmarks/v0.4a-release/distribution.json) preserve source,
dirty state, exact environment, measurement method and outcomes. Kuhn reproduces
original result SHA256 `0f4d4c9375d90aa743f4b46b99d936a822cc999e8aac139d981eb0c019073e3a`.
The alpha run measured3.251ms/66,998bytes traced peak; this single instrumented
workload is not a speedup claim or strategic latency measurement. Failed cases:none.
Final exact-head PR/main/tag CI and commit IDs are recorded in the official release.
