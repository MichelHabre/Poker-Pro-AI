# V0.3F review publication record

[Feature PR #21](https://github.com/MichelHabre/Poker-Pro-AI/pull/21) targets main;
[feature branch](https://github.com/MichelHabre/Poker-Pro-AI/tree/feature/v0.3f-visual-playground).
No merge/tag/release/public deployment. Package remains0.3.0; proposedv0.3.1 only
after final approval. See [full validation](validation-v0.3f.md).

Incremental history preserves feasibility281666b, Python boundaryfc95818,
worker/interface76b729c, browser equivalence/resources68ae467 and documentation/
deployment preparatione2c7f02. Subsequent CI portability correction is retained,
never rewritten. GitHub PR commits identify the exact final review revision.

The initial browser run failed because ubuntu-latest selected unsupported26.04;
new browser/deployment jobs now pin24.04. No validation bypass or core change.
[Current checks on the final PR head](https://github.com/MichelHabre/Poker-Pro-AI/pull/21/checks)
are the review gate: both push and PR events must show three Python3.11/3.12/3.13
jobs and one browser job each, all successful. Old green checks do not validate a
newer head. The completion report records immutable run URLs and exact tested head;
this document avoids claiming future workflow outcomes before they finish.

Core/all838 original normal cases, historical reports/specifications/fixtures/raw
artifacts and tags remain byte-identical or object-identical to baselinee76610d.
Only current README/CHANGELOG/AGENTS/architecture/roadmap and additive packaging/
workflow inputs are updated. Eleven historical annotated tags and ten GitHub
release records remain preserved; local main/originmain stay at releasede76610d.
No force-push/history rewriting/paid service; total expenditure$0. No V0.4.

## Subsequent independent-review corrections

The original eight commits through cbfa7ed remain ancestors. Corrections continue
on the same branch/PR, without squash/history edits. See
[additive correction record](review-corrections-v0.3f.md): owned frontend generations,
derived result provenance, complete discarded-state rendering, staged inventory/
read-only hashes and29 isolated build regressions. Updated browser suite is51
cases across Chromium/Firefox/WebKit; all original908 Python cases and106 native
response boundaries per browser remain retained. Final-head CI is linked from PR#21
and the completion report; prior-head green runs alone are insufficient.
