# Proposed consolidated v0.2.0 release checklist

Status: proposal only, recorded during approved V0.2C publication. **Do not create
a v0.2.0 tag/release or begin V0.3 without separate owner approval.** No validation
below is represented as already completed for a future consolidated release.

Initial mathematical foundation is complete in three separate prereleases:

| Milestone | Scope | Preserved prerelease |
| --- | --- | --- |
| V0.2A | Cards, Decks and Hand Evaluation | [v0.2.0-alpha.1](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1) |
| V0.2B | Probability and Equity Intelligence | [v0.2.0-alpha.2](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.2) |
| V0.2C | Expected Value and Decision Mathematics | [v0.2.0-alpha.3](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.3) |

- [ ] Obtain explicit scope/final-publication approval for consolidation, using a
  dedicated branch and history-preserving PR workflow; preserve all prior tags,
  releases, commits, PRs, derivations, references and raw artifacts.
- [ ] Run the complete normal regression suite on Python 3.11, 3.12 and 3.13,
  with strict production/script typing, dependency consistency and core-only
  optional-dependency isolation. Investigate failures rather than bypassing checks.
- [ ] Re-execute retained exhaustive five-card validation over 2,598,960 hands,
  exact category counts and all 7,462 values/order; retain independent sampled
  seven-card, equity, calibration and decision-payoff/uncertainty reference checks.
- [ ] Review cross-module integration: card exclusion and ranges -> fractional
  equity -> net EV; exact/estimated provenance, incomplete-sample rejection,
  shared source uncertainty, common-pot eligibility, integer units and sunk costs.
  Do not conflate draw probability, equity, action EV or strategic optimization.
- [ ] Review version compatibility: semantic Git version and PEP 440 package
  metadata, installed-version assertions, Python 3.11–3.13, optional PokerKit pin,
  public mathematical contracts and reproducible seeds/source fingerprints. Record
  any incompatible changes explicitly rather than implying compatibility.
- [ ] Check README, changelog, AGENTS, roadmap, architecture, decisions and validation
  reports for consistent completed/proposed status, formulas, assumptions, test
  counts, links and known limitations; preserve historical measurement snapshots.
- [ ] Review benchmark methodology/environment/source hashes and separately identify
  mathematics, precomputed equity integration and equity computation. Retain raw
  artifacts and uncertainty; no unmeasured strategic/full-decision latency claims.
- [ ] Record unresolved limitations: terminal assumptions; no complete betting
  simulator or unequal-contribution/side-pot payouts; no learned behavior;
  unmeasured behavioral uncertainty; approximate float reports; count/time/memory
  limits; historical ~95% evaluator bottleneck; unestablished decision latency;
  sampled seven-card coverage, unselected project license and Node.js warnings.
- [ ] Obtain final approval after review and final-head CI; merge with a merge
  commit, verify merged-main CI, then publish an annotated v0.2.0 tag and release
  only within that separate authorization. Verify tag CI/metadata/synchronization
  and clean tree; report paid-service expenditure. V0.3 remains a separate gate.

This checklist does not authorize production changes, performance optimizations,
new dependencies, paid services, simulator work or a consolidated publication.
