# Permanent GitHub milestone workflow

The owner requires every major milestone and development submilestone to remain
preserved and documented on GitHub. This policy applies to all future milestones;
publication authority and development scope remain separate approval gates.

1. Review AGENTS.md, architecture, roadmap and the owner's approved scope. Verify
   a clean main synchronized with origin/main before branching. Preserve existing
   work rather than resetting or discarding it.
2. Develop on a dedicated feature branch, such as
   `feature/v0.2a-hand-evaluation`. Use descriptive incremental commits so the
   implementation, review fixes and documentation remain inspectable. Never
   force-push or rewrite published history.
3. Review correctness, boundaries, tests and limitations. Correct confirmed defects,
   record unresolved risks and run relevant checks. Update CHANGELOG.md, README.md,
   roadmap and technical validation evidence. Distinguish local from remote results
   and historical benchmark measurements from current validation.
4. With publication authorization, push the feature branch and create a GitHub pull
   request targeting main. Include functionality, independent mathematical evidence,
   final test count, environment, measurements, architecture decisions, limitations
   and links to technical reports. Attach CI to the actual final reviewed revision.
5. Require all applicable automated CI checks to succeed before merging. Investigate
   any failure and fix its cause with a new descriptive commit; rerun checks. Green
   checks do not replace owner approval. Do not bypass validation or enable automatic
   merging without authorization.
6. Stop for explicit final approval. When approved to merge, use a merge commit to
   retain every implementation and review commit. Do not squash or rebase. Feature
   branch deletion is unnecessary; retained commits must remain reachable from main.
7. When a release is explicitly approved, align package metadata, version-specific
   tests and changelog with its semantic version, validate the final revision, and
   create an **annotated** tag at the approved release commit. Publish the tag and a
   GitHub release with implementation summary, validation, measured performance and
   environment, known limitations, and links to the PR and reports. Use prerelease
   status when applicable. Verify remote tag target, annotation and release status.
   Never delete, move or modify previously published tags. Correct mistakes with a
   new version and documented correction rather than rewriting a release.
8. Confirm main/tag synchronization and update development status. The next milestone
   needs separate approval even after a successful release.

These are procedural requirements, not a claim that branch protection or repository
merge settings enforce them. Do not silently change repository settings or incur
paid services. Public-repository GitHub Actions may be used within free allowances.

## Current release gate

V0.1 is preserved by published annotated tag `v0.1.0`, targeting `71c769a`; the
subsequent history-preserving merge is `baad57b`. This historical tag is immutable.
V0.2A implementation commit `2c2ca4e` completed critical review at `5908dbb`.
Final approval authorized merge and publication. PR #1 merged with commit `6d62be2`;
release preparation uses a separate branch/PR to align metadata and documentation.
The approved version is **v0.2.0-alpha.1**, marked as a **prerelease**, with equivalent
Python package version **0.2.0a1**. The annotated tag must point to the final validated
main commit, including release preparation, with main and tag CI verified. See the
[release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1).
V0.2B received final approval after review and successful final-head CI at
`ff3e671fd8b52c3181f5bb148a046648d746012a`.
[PR #3](https://github.com/MichelHabre/Poker-Pro-AI/pull/3) merged with history
preserved as `2ff8a64ffe873bdbdbb799b2d1859dd6010b1d55`. Release preparation uses
a separate feature branch and PR; all applicable checks must pass before its
history-preserving merge. The approved prerelease is **v0.2.0-alpha.2**, Python
**0.2.0a2**. Tag only the final validated main commit, then verify tag CI and
[release metadata](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.2).
Preserve both earlier tags and all implementation/review evidence. V0.2C has subsequent implementation authorization (below); no paid services,
evaluator/equity optimizations or history rewriting are authorized.


## Current publication gate — V0.2C

V0.2B was published at e24894f51f0496be85981f1c9483dd5c38ea125f; its tag remains
immutable. V0.2C received final technical approval at approved head
390f046ee94a0979aa665b9b0ad4dd0cf09729db, with all six branch/PR checks successful.
[PR #5](https://github.com/MichelHabre/Poker-Pro-AI/pull/5) merged as
`d14975477847814d04dd7caf29b41149d22c665f` with all five incremental commits intact.
Final approval authorizes a separately validated release-preparation PR, merge
commit, final-main validation, annotated v0.2.0-alpha.3 tag, tag CI on Python
3.11–3.13, and official GitHub prerelease (Python 0.2.0a3). Release notes retain all
PR/run/report/artifact links. Never change earlier tags or introduce optimizations.

V0.2A/B/C are complete mathematical submilestones, each preserved as a separate
prerelease. The [v0.2.0 consolidation checklist](release-v0.2.0-checklist.md) is a
proposal only; consolidated release/tag and V0.3 need separate explicit approval.


## Consolidated V0.2.0 candidate gate

After alpha.3 at 4c1fe83, owner authorization covers consolidation validation,
packaging, documentation and PR publication on release/v0.2.0-mathematical-foundation.
Prepare Python package 0.2.0 and proposed regular GitHub release notes; preserve
all prior tags/PRs/reports/artifacts. Do not merge, create/push v0.2.0 or publish
until separate final approval. No new mathematical features, optimizations or V0.3.


## Final V0.2.0 publication approval

The previous candidate gate is superseded by explicit final technical/publication
approval. Approved PR #7 head 46fb87878642c98ba2c6ec942a3c2df24f58ea80 passed all
six checks and merged as d51f4d29818dd17fe998e964d15bcfb6d473d71d. A separate
docs-only PR must pass final-head CI before its history-preserving merge. Verify
final-main CI, installed version 0.2.0, annotated v0.2.0 tag/target and tag CI before
publishing the regular GitHub release, not a prerelease. Preserve every old tag,
commit and evidence file. No PyPI publication, optimization, new mathematics or V0.3.
The official release record is the completion evidence for post-commit tag/CI steps.


## V0.3A final publication approval

V0.2.0 is preserved at 1f1956a. Approved implementation [PR #9](https://github.com/MichelHabre/Poker-Pro-AI/pull/9)
head178298fa1d27049b263d601092617290dd6d8886 passed all six final-head jobs and
merged as c0378bfb2b77c186245e6fb6a92b401f0a11466b with all six commits intact.
Owner approval authorizes a separate release-preparation PR for Python0.3.0a1,
installed assertions/CI wheel metadata and documentation. Validate final-head CI
before its history-preserving merge; then verify final-main CI, installed version,
annotated v0.3.0-alpha.1 target, tag CI on3.11–3.13 and official GitHub prerelease.
Preserve all five historical published tags unchanged. No PyPI publication.

Gated hybrid investigation is approved, not production simulator adoption. Preserve
all [ADR 0004](decisions/0004-simulator-feasibility.md) gates; do not implement their
resolutions during release preparation. V0.3B requires separate approval. The
[official prerelease record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.1)
contains completion evidence for post-commit tag/CI steps and links to both PRs.


## V0.3B final publication approval

Approved PR #11 head cd73c49f556883e436f5dc6b413ed19c255b7ca1 passed all six
branch/PR jobs and merged as acf2e33b3ba6f72bcca79bb8a1aeffc90dbfa589, preserving
all five implementation commits. Owner approval authorizes a separate validated
release-preparation PR, history-preserving merge, Python 0.3.0a2 metadata/smoke,
final-main CI, annotated v0.3.0-alpha.2 tag, Python 3.11–3.13 tag CI and official
prerelease. Keep all six historical tags unchanged. ADR 0005 is approved within
heads-up scope; no complete PokerKit simulator or V0.3C implementation is approved.
The [official release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.2)
retains final commit, release-preparation PR and post-commit CI publication evidence.


## V0.3C final publication approval

Approved PR #13 head 35ea33620eace5fa1850cc72597a3f9b45ff715e passed all six
branch/PR jobs and merged as 9a48ffd9ac346b55b1cf5955e05ee6e17ecd6cce, retaining
all six implementation commits. Owner approval authorizes a separate validated
release-preparation PR, history-preserving merge, Python 0.3.0a3 metadata/assertions/
both wheel smoke modes, final-main CI, annotated v0.3.0-alpha.3 tag, Python3.11–3.13
tag CI and official prerelease. Preserve all seven previous tags unchanged.
ADR 0006 is approved for 2–9-player settlement math and terminal-only heads-up
integration. No V0.3D implementation or optimization is authorized. The
[official release record](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.0-alpha.3)
retains post-commit PR, final-main/tag CI and final release commit evidence.


## V0.3D final publication approval

Approved PR #15 head 7c69a04b04b91b4ebb0f0f5f3f6082b478bb34c7 passed all six
branch/PR jobs and merged as 57d0553a5d64728fa279fcdabf2027f54e9f1915, preserving
all five incremental commits. Owner approval authorizes a separate validated
release-preparation PR, history-preserving merge, Python 0.3.0a4 metadata/assertions/
both wheel smoke modes, final-main CI, annotated v0.3.0-alpha.4 tag and Python
3.11–3.13 tag CI before official prerelease publication. Preserve all eight older
tags, synthetic fixtures and historical production/evidence. ADR 0007 and lifecycle/
replay specifications are approved within heads-up scope. No V0.3E/0.4 implementation
or optimizations. The official alpha.4 release record retains post-commit completion
identifiers and CI results; roadmap V0.3E requirements are planning only.


## V0.3E final publication approval

Approved PR #17 head05fbb153274b35ad47365a4dd15a67ba15f9c32f passed all six
branch/PR jobs and merged as a4034fdff348044b6ef4a801bf942fa6316d958e, preserving
all six implementation commits. Owner final approval authorizes a separate validated
release-preparation PR, history-preserving merge, Python0.3.0a5 metadata/assertions/
both wheel smoke modes, final-main CI, annotated v0.3.0-alpha.5 and Python3.11–3.13
tag CI before the official prerelease. Preserve all nine historical tags/releases,
production code, fixtures, references, reports and raw artifacts. ADR0008 and exact
DecisionInformation1 are approved within bounded preparation scope, not unrestricted
training readiness. No new optimization/dependency or production mechanics in release
preparation. ConsolidatedV0.3.0 checklist and V0.3F roadmap remain planning only;
V0.4 still needs approval. Official alpha.5 release record retains post-commit IDs/CI.

## Approved V0.3.0 regular publication

Owner final approval covers PR #19 head46107b8, merge365782c preserving four commits.
Use separate release-preparation PR for Python0.3.0 metadata/assertions/both wheels/
smoke example/current docs only. Preserve all production/tests (except version
assertion), historical reports/specifications/ADRs/fixtures/raw artifacts and ten old
tags/nine releases; V0.1 remains a tag without an unrelated retroactive release.
Require all exact-head checks before merge, successful final-main CI before annotated
v0.3.0, then Python3.11–3.13 tag CI before a regular release (not prerelease).
Record exact post-commit PR/commit/CI IDs in the official release. No PyPI, production
changes, optimization, license selection, V0.3F/hosting/API or V0.4 in publication.
V0.3F is next under separate scope/stack/numbering/hosting/deployment approval.


## V0.4A final publication approval

PR24 reviewed head0d0d8ee passed all eight branch/PR jobs, synthetic merge6ce5b2b
matching its source tree. History-preserving merge d02ee10 retains all eight commits.
Final owner approval authorizes separate release alignment for Python0.4.0a1,
alpha-aware build regression, generated current native fixture and current docs only.
Require eight exact-head PR/push jobs before its merge; four merged-main jobs before
annotatedv0.4.0-alpha.1; four tag jobs before an official GitHub prerelease. Preserve
all12 prior annotated tags/11 releases. v0.3.1 remains latest regular and deployed
source2f9666f; no dispatch/environment/protection/inventory change, registry publication
or V0.4B. Release record retains post-commit PR/merge/tag/CI IDs. Expenditure $0 CAD.


## V0.4B authorized candidate workflow

Baselinef8c739e / published annotatedv0.4.0-alpha.1 / Python0.4.0a1 verified with
13 annotated tags/12 releases. Development, validation, feature branch push and PR
are authorized. Commit specification/ADR0011 first, retain incremental history,
all regressions and all eight final-head push/PR jobs. Record tested synthetic merge
separately from feature head. Stop with PR open for independent review. No merge,
release alignment/version bump/tag/publication, deployment, registry or V0.4C.
Proposed futurealpha.2/Python0.4.0a2 remains gated. Preserve existing timeout and
failed-attempt evidence; unchanged reruns are separate records. Cost $0 CAD.
