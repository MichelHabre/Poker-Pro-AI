# V0.2.0 publication checklist

Status: final technical/publication approval granted after independent review and
successful final-head CI. PR #7 merged with history preserved. This checklist
records verified pre-tag steps and the required post-commit gates; the
[official release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0)
is the completion evidence for final-main/tag CI, tag target and publication metadata.
PP remains pre-1.0; V0.3 and PyPI publication are unauthorized.

Initial mathematical foundation is complete in three separate prereleases:

| Milestone | Scope | Preserved prerelease |
| --- | --- | --- |
| V0.2A | Cards, Decks and Hand Evaluation | [v0.2.0-alpha.1](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1) |
| V0.2B | Probability and Equity Intelligence | [v0.2.0-alpha.2](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.2) |
| V0.2C | Expected Value and Decision Mathematics | [v0.2.0-alpha.3](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.3) |

- [x] Obtain candidate-scope approval; use release/v0.2.0-mathematical-foundation,
  preserving prior prereleases, annotated tags, commits, PRs and raw evidence.
  Final-publication approval is now granted.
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
  report/notes for consistent final-publication status. Preserve prior reports,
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
  at approved head; the PR validation follow-up records exact run IDs/outcomes.
- [x] Obtain final technical/publication approval at approved head
  46fb87878642c98ba2c6ec942a3c2df24f58ea80. All six push/PR checks succeeded.
- [x] Merge [PR #7](https://github.com/MichelHabre/Poker-Pro-AI/pull/7) using merge
  commit d51f4d29818dd17fe998e964d15bcfb6d473d71d, preserving all four incremental
  commits; synchronize local main. Historical tags and release absence verified.
- [x] Verify implementation merged-main CI on Python 3.11–3.13:
  [run 47948977751](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/47948977751).

## Final publication gates and evidence

Use a separate documentation-only PR for this finalization; verify its exact-head
CI before history-preserving merge. The release record must identify that PR/commit,
final validated main, Python 3.11–3.13 main/tag CI and installed version 0.2.0.
Only after main CI passes, create/push annotated v0.2.0 at that commit. Only after
tag CI passes, publish **v0.2.0 — Mathematical Foundation** as a regular GitHub
release (prerelease=false), then verify synchronization and a clean tree. These
post-commit steps are evidenced in the release record rather than asserted from
this pre-tag source snapshot. No old tag may move; no PyPI publication or V0.3.

All historical prereleases, tags, commits, PRs, derivations, references and artifacts
must remain preserved. No algorithms, mathematics, optimization, dependency pin or
license selection belongs to this docs-only publication phase. Paid expenditure: $0.
