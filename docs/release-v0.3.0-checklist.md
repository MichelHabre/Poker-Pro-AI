# Consolidated V0.3.0 candidate — validation and publication checklist

Development/validation scope approved2026-12-09 from alpha.5 c3d43df. The candidate
keeps Python0.3.0a5; intended regular v0.3.0/Python0.3.0 requires separate final
technical/publication approval. No merge, bump, tag or release authorized yet.

- [x] Separate consolidation scope approval; feature/v0.3.0-consolidation.
- [x] Cross-module architecture/integration review: V0.2 mathematics plus contracts,
      betting, settlement, lifecycle, both execution paths, information and replay.
      [Critical findings](review-v0.3.0.md), [validation](validation-v0.3.0.md).
- [x] All822 existing normal tests retained plus16 focused integration cases:
      **838 passed** locally on Python3.11/3.12/3.13.
- [x] Retained exhaustive **2,598,960 five-card hands /7,462 fully ordered values**
      rerun on3.12; independent seven-card/equity/math/per-chip references retained.
- [x] Audited/trusted complete state/view/error/accounting/evidence equivalence:
      bounded1,000-state/100-completed-hand rerun; expanded historical10,000-node/
      1,000-hand evidence retained distinctly, including five historical frontier nodes.
- [x] Both durable alpha.4 replay fixtures unchanged; actual all-state/final-only
      replay, canonical serialization/schema/rules/bindings/events/evaluator semantics
      pass on supported runtimes. Distinct retained outputs documented.
- [x] Strict mypy30 production modules/22 scripts and dependency consistency.
- [x] Fresh core-only and optional installed-wheel modes on3.11–3.13; source archive
      inclusion/rebuild, marker/docs/fixtures/references/notices checks.
- [x] Bounded sequential performance regression check with unchanged harness, actual
      evaluation and equivalent configuration; separate raw artifacts, no optimization.
- [x] Current README/changelog/instructions/architecture/roadmap consistency; preserve
      historical reports/specifications and LIMITED / NOT EVALUATED readiness.
- [x] Future [version-alignment inventory](version-alignment-v0.3.0.md); no bump yet.
- [x] Ten historical annotated tags/targets, all nine existing release records, original production,
      tests, references, fixtures, scripts, reports and raw evidence preserved.
- [x] Record HU/history/resource/trust/evaluator/replay/license/strategic-latency
      limits; no production certification or trained-intelligence claims.

Final-head CI is a dynamic post-commit gate: verify all six branch/PR jobs before
review completion. Exact head, run links and results are recorded in the PR after
the final commit, rather than claiming those future results inside that commit.

- [ ] Obtain separate final technical and publication approval.
- [ ] Separately approved release-preparation PR: align current version references,
      validate, history-preserving merge and final-main CI.
- [ ] Annotated v0.3.0 tag at validated main; Python3.11–3.13 tag CI; regular GitHub
      release with exact evidence. No package-registry publication.

V0.3A–E remain separately preserved prereleases. After approved consolidated
publication, **V0.3F Visual Simulator Playground is next**, separately gated for
scope, dependencies, hosting, implementation, numbering and deployment. V0.4 research
also needs applicable approval. No UI/API/hosting, duplicated rules, strategy/CFR/
training or next milestone implemented during consolidation. Paid services:$0.
