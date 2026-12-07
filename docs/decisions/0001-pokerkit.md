# ADR 0001: Evaluate PokerKit behind an adapter

Date: 2026-12-06. Status: conditional recommendation; integration not implemented.

## Evidence

Primary sources reviewed on the date above:
- [Official documentation](https://pokerkit.readthedocs.io/en/stable/)
- [Simulation API](https://pokerkit.readthedocs.io/en/stable/simulation.html)
- [PyPI package metadata](https://pypi.org/project/pokerkit/)
- [Source repository](https://github.com/uoftcprg/pokerkit)

At review, PyPI lists stable 0.7.8, Python >=3.11 and MIT licensing. Official
simulation documentation exposes `NoLimitTexasHoldem` and configurable automation.
The project offers simulation and hand evaluation. Upstream testing claims are
upstream claims, not independent PP validation. No PokerKit benchmarks or execution
have been performed in V0.1.

## Decision

Prefer a controlled PokerKit trial over rebuilding dealing, betting and hand
ranking. Keep it out of mandatory dependencies until the trial passes. If adopted,
pin the reviewed release, retain required license notices, and wrap it in
`adapters`; core contracts must not expose PokerKit objects. PP remains responsible
for strategies, information sets, CFR, reproducibility and independent validation.
MIT licensing permits reuse subject to its terms; it does not choose PP's license.

## Adoption gate (future milestone, approval required)

1. Pin and inspect an exact version and its dependency/license metadata.
2. Specify PP rules and map observations/actions without hidden information.
3. Validate heads-up button/blinds, minimum raises, short all-in reopening,
   side pots, uncalled bets, ties, fold/showdown payouts, and chip conservation
   with independently calculated fixtures and invalid-action rejection.
4. Test controlled deals and replay, inspecting global RNG and mutation behavior.
5. Measure local throughput/memory on stated hardware only if relevant; determine
   whether cloning/state traversal supports bounded CFR experiments.

Unknowns: performance for search, serialization/clone costs, RNG isolation,
information-set representation, and compatibility with PP's eventual rule scope.
There is no evidence yet of a correctness defect or of suitability for large-scale
training. If the gate fails, document a specific gap and compare another library
or a narrowly scoped implementation. Do not rewrite the whole simulator by default.


## V0.2A follow-up — 2026-12-07

The user approved a narrower cards/decks/evaluation milestone. PokerKit **0.7.8**
is now adopted only as the optional hand-evaluation backend; no game simulator has
been integrated. Installed wheel metadata confirms Python >=3.11, no declared
runtime dependencies, and MIT licensing. Its card objects are cached behind the
adapter; PP's immutable integer encoding, strict parsing and deterministic deck
operations remain independent of those objects. This avoids rebuilding a lookup
evaluator while providing a replaceable boundary and stronger input validation.

Source inspection: `StandardLookup` builds standard five-card ranking tables;
`StandardHighHand.from_game` enumerates five-card subsets and compares their lookup
entries. It does not provide a direct constant-work seven-card evaluator through
this path. Our adapter validates distinct physical cards first, sorts input for
stable tied-subset selection, and decodes the selected five into a backend-neutral
category/rank key. Upstream tests alone were not treated as correctness evidence.

All 2,598,960 five-card hands were independently classified, including complete
kicker keys; the exact category distribution and 7,462 distinct rank values matched.
Ten thousand deterministic sampled seven-card hands matched an independent
best-of-21 reference, with additional suit-relabeling checks and hand-worked edges.
These validate the high-hand evaluation boundary, not arbitrary PokerKit features.
See [full evidence](../validation-v0.2a.md) and [raw timings](../benchmarks/v0.2a-macos-python312.json).

Warm local median batch-mean times were 6.37 microseconds for the PP five-card path
and 96.27 microseconds for seven cards on macOS arm64 / CPython 3.12.16. These are
microbenchmarks, not training results or per-request latency percentiles. Preconverted
raw PokerKit measurements are reported separately for context. At roughly 10,387
seven-card hands/second in this test, this generic Python path is a credible bounded
baseline, not evidence of suitability for large-scale search or simulations. No
parallel-scaling, cold-import, memory, search/cloning or training benchmark was run.
If future profiling identifies evaluation as a bottleneck, trial a specialized
backend through the same port rather than coupling the core to this library.

The original full simulator adoption gate remains open for a separately approved
milestone. Preserve PokerKit's MIT notice in distributions containing it; see
[third-party notices](../../THIRD_PARTY_NOTICES.md). PP's project license is still
undecided. No paid tools or services were introduced.
