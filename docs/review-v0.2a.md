# Critical review of V0.2A

Date: 2026-12-07. Reviewed implementation: **2c2ca4e**. This is a separate critical
review pass by the project engineering assistant, not an external human audit or
third-party certification. Production source is unchanged by this review.

## Findings

No confirmed production correctness defect was found. Two validation gaps were
addressed without refactoring or optimizing the engine:

1. Core-only use without PokerKit had been manually verified but was not protected
   by automated CI. Added an isolated subprocess check with site-packages disabled;
   PokerKit is absent while core cards, deck and evaluation contracts import/run.
   This complements the earlier clean-wheel installation smoke check, rather than
   claiming to reproduce it within this test.
2. The full-key exhaustive comparison and 1,000 sampled comparison pairs were
   strong evidence, but distribution equality does not alone prove global ordering.
   The exhaustive test now retains a representative of every independent key and
   checks that all **7,462** distinct values have strictly increasing PokerKit
   indices in independent-key order. No backend indices leak into core contracts.

| Area | Assessment and remaining boundary |
| --- | --- |
| Card encoding and immutability | Rank-major integer mapping covers exactly 0–51; enum/code/token round trips cover all cards. Frozen slotted values reject ordinary mutation; this is not a security boundary against deliberate Python reflection. Code order is not poker strength. |
| Input validation | Invalid tokens/types/codes, duplicates and hand lengths are rejected. Sequence materialization consumes iterables once. Non-iterables naturally raise TypeError; malformed card contents raise ValueError. No streaming/untrusted-input resource limits are promised. |
| Deck behavior | Exclusions precede local seeded shuffle. Zero draws are valid, overdraw/removal errors occur before mutation, and remaining snapshots cannot mutate the deck. Reproducibility assumes the same interpreter and operation sequence. Injected Random is caller-owned; concurrent sharing is not promised. |
| Five-card ranking | Exhaustive production/reference category and full-kicker equality covers every physical five-card set, with exact disjoint counts. Royal is an ace-high straight flush; wheel is five-high. |
| Seven-card ranking | Adapter chooses best five of seven; hand fixtures cover two trips, three pairs, multiple full houses/straights/flushes and board-only ties. 10,000 seeded hands plus suit transformations are strong sampled evidence, not all C(52,7) sets. |
| Reference independence | Reference classifies ranks/suits directly; it neither calls PokerKit nor production category/key helpers. It shares PP card representation and the best-of-21 strategy, so it is not wholly independent software. All-card round trips and explicit mathematical formulas provide complementary checks. |
| Kickers and ties | Multiplicity-first normalization correctly orders ranks within each category; wheel uses 5. HandValue ignores suits. EvaluatedHand equality also includes physical cards; callers must compare `.value` for poker ties. This intentional, documented distinction is not a payout implementation. |
| Optional dependency | Core-only package declares no mandatory requirements. PokerKit 0.7.8 is an explicit optional extra and a dev requirement. Adapter imports need that extra; `.[dev]` alone installs tools, while the full documented dev setup uses requirements-dev.txt (alternatively install `.[dev,evaluation]`). No hidden default backend selection occurs. |
| Tests | Existing invariants/fixtures and exhaustive classification are appropriate. Added repeatable optional-dependency and complete ranking-order checks. Strict mypy checks production modules; deliberately invalid-input tests are not all statically typed. |
| Benchmarks | Historical source fingerprint matches unchanged production code. Seeded inputs, warmup and five raw batch timings are recorded. Reported medians are batch means, not request percentiles; raw PokerKit performs less boundary work. Cold startup, memory, contention and confidence intervals were not measured. |

## Future equity and simulation concerns (no implementation authorized)

- Exactly five/seven-card input is intentional; turn equity may eventually need a
  six-card result or enumerate river completions. Any contract expansion needs
  separate design and tests under an approved scope.
- Physical card code order cannot define poker strength, and a single deterministic
  best-five representative does not enumerate every tied subset. Suit-neutral
  comparison keys, not selected physical suits, must drive equity/tie accounting.
- HandValue/EvaluatedHand are trusted typed outputs. Future serialized inputs must
  not construct unchecked records; add explicit boundary validation when needed.
- Per-call validation, sorting and record allocation add overhead. Generic PokerKit
  seven-card evaluation enumerates 21 subsets. Keep the backend replaceable; profile
  an approved real workload before caching or adding a native evaluator.
- Deck draws shift a bounded list of at most 52 cards. No measured need justifies a
  new data structure. Shared RNGs/decks are mutable and not advertised as thread-safe.
- No backend locking/version replay guarantees, memory benchmark, large-scale
  simulation, strategy or professional performance claims are established here.

## Review validation and release gate

Local revalidation: **107 normal tests passed**, strict mypy passed on ten source
files, and the exhaustive test passed all 2,598,960 hands plus complete ordering of
7,462 comparison values. Original three-version results and raw timings remain
historical evidence in [validation-v0.2a.md](validation-v0.2a.md).

Remote validation must cover Python 3.11, 3.12 and 3.13 at the final PR head, including
exhaustive validation on 3.12. [PR #1's Checks tab](https://github.com/MichelHabre/Poker-Pro-AI/pull/1/checks)
is the current source of remote status; no prior-run success substitutes for checks on the final revision.

No blocking implementation defect remains from this review. Owner final approval
is still required before merging or releasing **v0.2.0-alpha.1** as a prerelease.
No new tag/release is created here; no V0.2B work has begun. See the permanent
[GitHub workflow](github-workflow.md) and [changelog](../CHANGELOG.md).

## Release approval follow-up — 2026-12-07

The earlier review/pending statements above describe the historical validation
snapshot, not current authorization. The owner granted final V0.2A merge/publication
approval. Approved PR #1 head `5908dbb` merged as `6d62be2`, preserving all commits.
Release preparation aligns package version 0.2.0a1 with annotated semantic Git tag
v0.2.0-alpha.1. The tag targets the final validated main commit. The
[official prerelease](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.2.0-alpha.1)
records merged-main/tag CI links, final commit, validation and limitations.
Production card/deck/evaluation source and historical benchmark inputs are unchanged.
Total paid-service expenditure: **$0**. V0.2B has not begun and remains unapproved.
