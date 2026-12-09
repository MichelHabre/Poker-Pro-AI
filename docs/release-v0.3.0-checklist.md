# Consolidated V0.3.0 — approved validation and publication checklist

Final technical/publication approval granted2026-12-09. PR #19 head46107b8 merged
as365782c with all four commits preserved. Approved release preparation aligns current
metadata to0.3.0 only; earlier candidate tests/measurements retain0.3.0a5 provenance.
Regular pre-1.0 release is not production certification or completed strategic AI.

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
- [x] Preserved [version-alignment inventory](version-alignment-v0.3.0.md);
      approved metadata/assertion/wheel/smoke alignment to0.3.0.
- [x] Ten historical annotated tags/targets, all nine existing release records, original production,
      tests, references, fixtures, scripts, reports and raw evidence preserved.
- [x] Record HU/history/resource/trust/evaluator/replay/license/strategic-latency
      limits; no production certification or trained-intelligence claims.

- [x] All six approved-head branch/PR checks verified: branch48366788339 and
      PR48366802891;838 normal cases per runtime, both wheels, typing/exhaustive.
- [x] Separate final technical/publication approval and history-preserving PR #19 merge.

Post-commit release-preparation head/merge, final-main CI, annotated v0.3.0 target,
tag CI3.11–3.13 and regular publication are verified in sequence. Their exact IDs and
results are recorded in the [official release](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0)
after completion, not inferred from older green checks. No package-registry publication.

V0.3A–E remain separately preserved prereleases. After approved consolidated
publication, **V0.3F Visual Simulator Playground is next**, separately gated for
scope, dependencies, hosting, implementation, numbering and deployment. V0.4 research
also needs applicable approval. No UI/API/hosting, duplicated rules, strategy/CFR/
training or next milestone implemented during consolidation. Paid services:$0.
