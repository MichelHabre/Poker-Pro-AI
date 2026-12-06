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
