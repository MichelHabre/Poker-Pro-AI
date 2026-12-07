# Proposed consolidated v0.2.0 release checklist

Status: candidate development/validation and PR publication authorized after alpha.3.
Local consolidation checks below are complete; final-head remote CI is a separate
gate. **Do not merge, create/push a v0.2.0 tag/release or begin V0.3 without final
owner approval.** See [consolidated validation](validation-v0.2.0.md).

Initial mathematical foundation is complete in three separate prereleases:

| Milestone | Scope | Preserved prerelease |
| --- | --- | --- |
| V0.2A | Cards, Decks and Hand Evaluation | [v0.2.0-alpha.1](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1) |
| V0.2B | Probability and Equity Intelligence | [v0.2.0-alpha.2](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.2) |
| V0.2C | Expected Value and Decision Mathematics | [v0.2.0-alpha.3](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.3) |

- [x] Obtain candidate-scope approval; use release/v0.2.0-mathematical-foundation,
  preserving prior prereleases, annotated tags, commits, PRs and raw evidence.
  Final-publication approval remains separate.
- [x] Run complete normal regression on Python 3.11.18/3.12.16/3.13.18:
  **305 passed each** (297 retained plus eight integration cases), strict production
  typing (16 modules), all five research/validation scripts and dependency consistency.
- [x] Re-execute exhaustive five-card validation on all three local interpreters:
  2,598,960 hands, exact category counts and 7,462 values/order. Retain independent
  sampled seven-card, equity/calibration, EV/payoff/uncertainty and incomplete checks.
- [x] Critically review cross-module cards/decks/blockers -> ranges -> evaluators ->
  fractional equity -> net EV. Independently checked end-to-end regressions cover
  exact/estimated provenance, joint conditioning, chip units/sunk costs, common-pot
  assumptions, uncertainty and incomplete samples. No production defect found.
- [x] Prepare PEP 440 package 0.2.0 / proposed semantic Git v0.2.0; installed-version
  assertion aligned. Public production contracts and optional PokerKit 0.7.8 unchanged.
  Validate core-only and optional clean wheels on all three interpreters and rebuild
  from the source archive; preserve tests/references/docs/notices via MANIFEST.in.
- [x] Update README, changelog, AGENTS, roadmap, architecture, workflow and candidate
  report/notes for consistent pending-publication status. Preserve prior reports,
  derivations, references, benchmark artifacts and separate prerelease history.
- [x] Audit historical source/script fingerprints, methodology, environments/counts,
  timings and derivations. Separate primitive mathematics, precomputed integration
  (**excluding equity computation**) and actual equity computation. No new benchmark.
- [x] Record terminal/common-pot and simulator/strategy limits, unmeasured behavioral
  uncertainty, float reports, sampled seven-card validation, enumeration/sampling
  scalability, historical ~95% evaluator bottleneck, unestablished decision latency,
  undecided project license and nonblocking Node.js warnings.
- [x] Publish the candidate as [PR #7](https://github.com/MichelHabre/Poker-Pro-AI/pull/7)
  and configure Python 3.11/3.12/3.13 push/PR checks, core-only wheel smoke and
  exhaustive validation on 3.12. Verify live [final-head CI results](https://github.com/MichelHabre/Poker-Pro-AI/pull/7/checks)
  before final review; the PR validation follow-up records exact run IDs/outcomes.
  Configuring/publishing jobs is not a claim of their success or final approval.
- [ ] Obtain final approval after review and final-head CI; merge with a merge
  commit, verify merged-main CI, then publish an annotated v0.2.0 tag and release
  only within that separate authorization. Verify tag CI/metadata/synchronization
  and clean tree; report paid-service expenditure. V0.3 remains a separate gate.

This checklist does not authorize new mathematics, performance optimizations, new
dependencies, paid services, simulator work, final merge or consolidated publication.
