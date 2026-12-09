# V0.3.0 release-preparation validation

Date: 2026-12-09. Owner final technical/publication approval covers consolidated
PR #19 head46107b8967f8842fcaec5a531249f2dfd3aeca1a, merged as
365782c764872b765a3a576c52c6a5e5c2d7ae4e, preserving all four commits.
This report supplements, never rewrites, original validation-v0.3.0.md and artifacts
measured under0.3.0a5. No production/rule/schema/evaluator/dependency optimization.

## Release-preparation scope and local validation

Following preserved version-alignment-v0.3.0.md, only current metadata, installed
assertion, CI filename/both expected-version arguments and smoke usage example align
from0.3.0a5 to **0.3.0**. Installed distribution metadata is the sole version source.
README/changelog/instructions/architecture/roadmap/checklist/release summary record
final approval, supported scope, unchanged limitations and separately gated V0.3F.

On Apple M4 Max36GiB/macOS15.7.3 arm64, CPython3.12.16/PokerKit0.7.8,
pytest8.4.2/mypy1.18.2:

- Editable installed metadata0.3.0 verified by retained installed-distribution test.
- Full normal suite: **838 passed,1 slow deselected in22.56s**. All approved tests
  remain unchanged except the installed version assertion.
- Retained slow suite: **1 passed,838 normal deselected in24.10s**. Exhaustive exact
  distribution2,598,960 five-card hands and7,462 fully ordered comparison values.
- Strict mypy: **30 production modules /22 scripts** passed; pip check passed.
- Retained durable alpha.4 replay fixtures execute actual audited all-state and
  trusted final-only replay/canonical serialization in the normal suite. Original
  fixture bytes/metadata, evaluator identity and representative semantics unchanged.
- Source archive/rebuilt-wheel and clean core-only/optional smoke checks at0.3.0:
  [raw release packaging evidence](benchmarks/v0.3.0-release-packaging-validation.json).
  Exact package discovery, all30 Python modules/PEP561 marker, empty mandatory
  requirements, Python>=3.11 and unchanged notices/no implicit license are checked.

## Preservation and evidence boundaries

All src/ production files are byte-identical to approved46107b8. Historical reports,
ADRs, specifications, original test references/fixtures and all raw artifacts remain
byte-identical. Four configuration/assertion/example files differ only by exact
version substitution. No performance, expanded tree/random/resource/concurrency or
calibration experiments were rerun during publication. Consolidation's1,000-node/
100-hand results and historical V0.3E10,000-node/1,000-hand/resource evidence retain
their original sources, qualifiers and timings. Ten historical annotated tags/targets
and nine GitHub release records are preserved; V0.1 remains tag-only.

## Verified remote publication gates

All six approved-head checks passed:
[branch48366788339](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48366788339),
[PR48366802891](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48366802891).
Post-commit consolidation-main, release-preparation head/merge, final-main and tag
CI must be verified at their exact revisions on Python3.11–3.13:838 normal cases,
strict typing30/22, both installed-wheel modes and3.12 exhaustive distribution.
The [official regular release](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0)
records exact final commit, annotated object/target, PRs and successful CI run IDs
once completed, avoiding stale-head or future-result assertions in committed docs.

Readiness remains small-game preparation LIMITED, bounded HU NLHE LIMITED,
large-scale solving/neural training NOT EVALUATED / NOT READY. Supported-interface
trust is not hostile-Python sandboxing; replay is not authentication; caller IDs/
metadata and compatible evaluator are obligations. Histories/resources/concurrency,
heads-up execution/no mutable external bankroll, strategic-latency/strength and
undecided-license limits remain. Actions Node.js warnings remain nonblocking.
No PyPI, UI/API/hosting, V0.3F/V0.4 or training. Paid-service expenditure:**$0**.
