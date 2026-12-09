# ADR 0008 — Profile-led trusted execution with an audited reference

Status: approved by the project owner for V0.3E publication as v0.3.0-alpha.5
(Python0.3.0a5). Approved PR #17 head05fbb15 merged as a4034fd, preserving six
commits. The pre-optimization specification/evidence below is preserved.
Scope is bounded heads-up research; nlhe-cash-v1 unchanged.

HandEngine remains the fully audited correctness reference and untrusted-state
boundary. A selected internal path must compose the same betting-rule, lifecycle
and settlement operations, not maintain another poker-rule engine. Historical
reachability may be inherited only from supported engine-issued state provenance,
never from arbitrary frozen dataclasses. Structural checks, semantic evaluation and
historical provenance are distinct obligations. Imported records must undergo actual
compatible evaluator replay and complete evidence comparison before trusted adoption.

A possible local capability design uses engine-owned immutable opaque handles with
no supported public constructor and no conversion from arbitrary FullHand objects.
Direct construction, dataclass replacement and replay parsing must not mint a handle.
No global registry/cache/counter. Handles may expose privileged immutable snapshots
for reference comparison/export, but snapshots cannot be passed back as trusted
handles. Private Python fields are not a hostile-code sandbox; introspection,
object.__new__/object.__setattr__, malicious subclasses and injected evaluators are
outside supported-interface guarantees. Document ownership/lifetime/concurrency.

If profiling supports this design, retain legal checks, physical card/chip invariants,
refund reconciliation, atomic errors, observations, sibling independence and actual
evaluation. Reduce redundant historical proof only for already established prefixes.
No public skip_validation option. Reuse reference projection and lifecycle code via
narrow private composition seams whose default is still audited. Keep schemas,
request hash bytes, event numbering, canonical JSON and best-five representatives.

See [acceptance and budgets](../acceptance-v0.3e.md). Adopt only after independent
semantic equivalence and measured benefit. Record alternatives, measured tradeoffs
and any missed targets; no speedup or training readiness is assumed.

## Selection after baseline/profile evidence

Reproduced baseline at fdcf997 (production identical alpha.4): checkdown14.384 ms,
90-action raise123.944 ms, sustained69.03 hands/s. Raw separate baseline/profile
artifacts record actual source hashes. cProfile attributes ~95% inclusive checkdown
cost to full-hand audit, ~61% to nested BettingState validation, ~48% physical
validation (overlapping); actual evaluator ~1.8%. Replay audit ~81% inclusive.
Long-history audit dominates; overlapping recursive cumulative attribution can exceed
100%, so exclusive costs and call counts are retained, not summed percentages.

Select only engine-issued opaque handles that invoke the existing _take lifecycle
without rebuilding already-established full-hand history. Reuse one extracted selected
observation projection. Keep all existing BettingState, TableState, SimulatorState,
FullHand and settlement validation, legal checks and hash bytes. No betting validator
bypass or new rule implementation. This conservative first step may miss targets;
measure before considering further changes. Baseline HandEngine remains fully audited.

Add final-state-only replay verification using identical codec and recomputed complete
evidence, actual injected evaluator and accepted commands, retaining only current
state internally. Existing reference replay still returns all states. Only verified
reconstruction issues a handle; parsing or a FullHand value never does. No evaluator
optimization selected: attribution does not justify compatibility/maintenance risk.
No new dependency, cache, incremental hash format or persistent history schema.


## Validated candidate outcome

Equivalent checkdown2.443ms, raise after90 actions2.620ms and393.53 sustained hands/s
meet the three local targets. Retained all existing validation; no further betting/
evaluator/hash/history optimization selected. Full reference implementation bodies
remain unchanged except delegating its AST-identical selected projection to the shared
private helper. Actual final-only replay uses the shared bounded decoder and exact
record comparison; no format change. 822 normal tests plus exhaustive validation,
independent10,000-node/1,000-hand evidence and bounded resource/concurrency experiments
support this candidate, not universal semantic proof or training readiness. See
[validation](../validation-v0.3e.md) and [readiness](../training-readiness-v0.3e.md).
No merge/tag/version bump/release without final approval.


## Final technical approval record

HandEngine remains the fully audited reference and untrusted-FullHand boundary.
TrustedHandEngine uses engine-owned immutable handles; arbitrary snapshots cannot
acquire privileges through supported construction/replacement/import. No unrestricted
public skip-validation option, global trust registry or unbounded cache. Both paths
reuse authoritative betting/lifecycle logic. All betting, physical-card, chip and
settlement checks remain enabled; atomic rejection and immutable siblings are retained.

Replay imports invoke actual compatible evaluation and compare complete evidence.
Final-only replay retains less output than the existing all-state contract; those
allocation workloads are distinct. Replay schema/canonical serialization, request
bindings, event numbering and deterministic best-five semantics remain compatible.
PokerKit remains optional evaluation/research infrastructure, with no production
simulator adoption. Rules stay nlhe-cash-v1, executable heads-up only; general2–9-
player settlement mathematics remains independently available. Engine ownership is
supported-interface trust, not a hostile-Python sandbox or authentication system.

DecisionInformation1 is approved within its exact observation-based research scope,
including conditional recall assumptions; no machine-checked full-game proof,
strategy abstraction, CFR, trained intelligence or unrestricted readiness is implied.
See [release notes](../release-notes-v0.3e.md) for publication/validation evidence.
No further optimization, consolidation, V0.3F or V0.4 implementation is authorized.
