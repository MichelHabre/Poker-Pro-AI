# V0.3E readiness assessment — bounded evidence, not training authorization

Status: owner-approved V0.3E bounded assessment for v0.3.0-alpha.5 (Python0.3.0a5).
The matrix/measurements retain their finite scope; publication does not expand readiness.
Rules nlhe-cash-v1; exactly two executable seats; general2–9-player settlement math
remains separate. No CFR, self-play training, policy, learned model or UI was built.
PASS below means the declared finite acceptance evidence passes; it is not a formal
proof of every possible NLHE history or a certification of strategic strength.

| Area | Outcome | Evidence / unresolved limit |
| --- | --- | --- |
| Implemented mathematics | PASS | Retained exact references, independent seven-card comparison and exhaustive2,598,960/7,462 validation; not all future mathematics |
| Betting rules | PASS | All retained fixtures, independent ledgers and legal-bound/equivalence checks; executable heads-up only |
| Full-hand lifecycle | PASS | 10,000 visited nodes and1,000 complete sampled hands; explicit cap leaves unvisited frontier |
| Settlement | PASS | Primitive per-chip reference, complete refunds and zero-sum final ledgers retained; no external bankroll application |
| Replay | PASS | Same schema/canonical evidence, actual compatible evaluation, durable cross-runtime fixtures, partial opt-in and fixed errors |
| Information-set contract | LIMITED | Exact version1 selected-observation key, no operational/private fields; no generic game framework or abstraction |
| Perfect recall | LIMITED | Conditional reconstruction argument for current single-board/no-new-private-information model and distinguishing-history tests; not machine-checked full-game proof |
| Trusted execution | LIMITED | Engine-owner handles reject supported construction/replacement/foreign import; all old street/physical checks retained; Python introspection/malicious injected code not sandboxed |
| Reference/optimized equivalence | PASS | Exact entire states/views/errors/bindings/records/canonical replay plus separate references over bounded coverage; not universal equivalence proof |
| Hidden information | PASS | Shared selected projection, same-view hidden-card equivalence, no privileged exceptions; privileged handles/replays never policy inputs |
| Bounded branching | PASS | Same legal bounds/results through long histories and10,000-node finite exploration; no unrestricted game tree |
| Resource behavior | LIMITED | Traced allocations/current/peak RSS and explicit caps measured; sampling/count caps do not enforce universal allocator/time bounds |
| Private randomness | PASS | Explicit decks, private RNG, global RNG unchanged; caller owns identities/seeds |
| Independent concurrency | LIMITED | Same deterministic evidence single/2/4 threads/processes with isolated synthetic failure; short workload, no sustained service stress |
| Evaluator compatibility | PASS | Existing optional PokerKit port unchanged, same deterministic best-five semantics and identity; no new backend |
| Local feasibility | LIMITED | Three targets achieved on stated M4 Max workloads; histories/tuples/hashes still grow, large-scale feasibility unestablished |

## Separate research levels

**A — Small formally specified imperfect-information games: LIMITED.** Immutable
transitions, exact observation/history contracts, replay and finite experiment tools
are available. This repository implements NLHE rather than a separately proved toy
game or generic solver. A specific small game, correctness proof, algorithm and
acceptance targets require their own specification/approval; no claim of a ready
small-game training implementation.

**B — Bounded heads-up NLHE research: LIMITED.** Controlled simulator experiments
within declared budgets are feasible. At least10,000 visited states and1,000 complete
sampled hands with independent references pass. Trusted handles improve equivalent
execution while keeping the audited reference boundary. This authorizes no training;
large imperfect-information trees, algorithmic memory, long-horizon concurrency and
information-set storage have not been validated at solver scale.

**C — Large-scale NLHE solving or neural training: NOT EVALUATED / not ready.**
No solver, model, distributed/GPU experiment, convergence test or training-throughput
measurement exists. Full game size, branching, history storage, evaluator costs,
exact equity scalability and algorithmic resource needs remain blockers. Simulation
hands/s is not AI training throughput or full strategic decision latency.

## Decisions and next gates

No evaluator optimization, validator bypass, persistent-history schema, incremental
binding digest, abstraction or new provider selected. Measured targets did not
justify that additional correctness/compatibility surface. Existing physical and
per-street checks remain history-dependent; persistent prefixes or a separately
proved incremental rule path remain future candidates, not this implementation.

Final owner approval authorizes history-preserving merge and separately validated
Python0.3.0a5 / annotated alpha.5 publication. The official prerelease record retains
final commit, release-preparation PR and main/tag CI evidence.
Consolidated V0.3.0 must then be separately approved and regression/integration/
documentation/version consistency validated. Proposed V0.3F visual playground comes
only after consolidation and separate approval, ahead of V0.4 research; no interface,
hosting/provider choice or deployment is authorized now. Project license remains
undecided; existing Node.js Actions deprecation warnings are nonblocking.

See [acceptance/budgets](acceptance-v0.3e.md), [validation and raw evidence](validation-v0.3e.md),
[ADR0008](decisions/0008-trusted-execution.md) and [exact information contract](information-set-v1.md).
Total paid-service expenditure: **$0**.
