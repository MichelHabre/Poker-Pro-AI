# V0.3.0 future release-preparation version inventory

Consolidation candidate metadata remains **0.3.0a5**. Intended separately approved
regular release is **v0.3.0 — Poker Simulation Engine**, Python **0.3.0**.
This inventory authorizes no bump, merge, tag, registry publication or release.

| File / declaration | Candidate value | Separately approved preparation |
| --- | --- | --- |
| pyproject.toml project.version | 0.3.0a5 (one declaration) | 0.3.0 |
| tests/test_architecture.py installed metadata assertion | 0.3.0a5 (one assertion) | 0.3.0 |
| .github/workflows/ci.yml wheel filename | poker_pro_ai-0.3.0a5-*.whl | poker_pro_ai-0.3.0-*.whl |
| .github/workflows/ci.yml both smoke expected-version arguments | 0.3.0a5 (two arguments) | 0.3.0 |
| scripts/smoke_distribution.py example | 0.3.0a5 (one example) | 0.3.0 |
| README.md current badge/status | Published alpha.5; consolidation candidate | Published regular v0.3.0 only after validation/publication |
| CHANGELOG.md Unreleased consolidation | Candidate, package0.3.0a5 | Dated approved v0.3.0 entry; retain all historical entries |
| AGENTS.md scope | Consolidation review, stop before merge/bump/tag | Approved publication instructions; next milestone remains gated |
| docs/architecture.md and docs/roadmap.md current status | Candidate and separate publication gate | Approved/published consolidation accurately distinguished |
| docs/release-notes-v0.3.0.md | Draft release summary | Approved notes plus exact PR/commit/main/tag CI record |
| docs/release-v0.3.0-checklist.md | Development evidence; remaining approval/publication boxes | Fill only gates actually completed |
| docs/github-workflow.md | Permanent validated history-preserving workflow | Add approved consolidation publication record if needed |

There is **no separate __version__ declaration**: consumers use installed
importlib.metadata distribution metadata, whose source is pyproject.toml. Package
initializers remain free of execution/reexports. Wheel/sdist build outputs are
regenerated, not edited/committed. All source imports stay version independent.

Keep Python>=3.11, matrix3.11/3.12/3.13, PokerKit0.7.8 optional pin, rules and every
contract schema unchanged. Do not mass-replace historical alpha.1–alpha.5 or V0.2
versions, reports, fixture metadata, benchmark source/runtime fields, existing tags
or release notes. Current validation artifacts also retain the version/source under
which they were measured. Unchanged production/evaluator semantics preserve replay
compatibility; package-version alignment is not a replay-schema migration.

After explicit final technical/publication approval: separate release-preparation
PR, validate current head, history-preserving merge, final-main CI, annotated v0.3.0,
tag CI3.11–3.13 and regular GitHub release. No PyPI publication, implicit project
license selection, V0.3F or V0.4 authority follows automatically.
