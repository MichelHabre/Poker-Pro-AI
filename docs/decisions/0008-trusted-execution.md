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
