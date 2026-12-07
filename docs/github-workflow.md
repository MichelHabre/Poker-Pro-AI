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


## Current development gate — V0.2C

V0.2B was published at e24894f51f0496be85981f1c9483dd5c38ea125f; both final-main
and tag CI passed. V0.2C is now authorized through implementation, validation,
benchmarks, critical review, feature push, PR and remote CI on Python 3.11–3.13
with retained exhaustive validation. Use feature/v0.2c-expected-value; preserve all
incremental commits, reports and tags. Stop before merge/tag/release. Intended
prerelease after final approval: v0.2.0-alpha.3 / Python 0.2.0a3; current metadata
stays 0.2.0a2. A consolidated v0.2.0 or V0.3 requires separate approval.
