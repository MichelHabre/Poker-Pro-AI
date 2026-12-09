# ADR 0008 — Profile-led trusted execution with an audited reference

Status: acceptance specification before production optimization; architecture selection
will follow reproduced baseline and profiles. Scope V0.3E only; nlhe-cash-v1 unchanged.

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
