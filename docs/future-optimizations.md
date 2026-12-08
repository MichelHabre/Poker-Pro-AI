# Future optimization candidates after V0.2B

Status: recorded candidates only. No optimization is implemented or authorized by
release preparation; future implementation requires separate approval. Preserve the
mathematically validated implementation until a separately reviewed change proves
identical semantics against independent references and records measured tradeoffs.

Evidence: [validation and profiling](validation-v0.2b.md),
[raw workloads](benchmarks/v0.2b-macos-python312.json), and
[ADR 0002](decisions/0002-showdown-equity.md). On the specified M4 Max workload,
a separate 1,000-sample profile spent approximately **95%** of cumulative engine
time in hand evaluation, particularly generic best-of-21 evaluation. Instrumented
times are unsuitable for throughput claims. **Full decision latency has not been
established**; there is no strategic decision pipeline to benchmark yet.

| Candidate | Evidence and potential investigation | Required validation before adoption |
| --- | --- | --- |
| Seven-card evaluator performance | Measure direct seven-card backends, representation overhead or bounded reuse behind the existing HandEvaluator port; current PokerKit path considers 21 five-card subsets | Preserve all 7,462 comparison values/order, exhaustive five-card checks, independent seven-card fixtures, ties and optional-dependency isolation; measure warm/cold, memory and workload throughput |
| Rejection-sampling efficiency | At the stress-test cap of 200,000 proposals, only 196 of 100,000 requested samples were accepted (99.902% rejection); bounded joint sampling completes this tiny legal support | Preserve independent product priors conditioned jointly on legal disjoint holdings; no sequential-renormalization bias; report acceptance, planning cost, attempt limits, incomplete results and calibration |
| Exact-enumeration scalability | Materialized legal joint support grows combinatorially with broad/multiway ranges; current planning checks terminal outcomes and candidate nodes before evaluating | Preserve rational weighted sums, uniform runouts, fractional ties, explicit budget failure and no silent fallback; measure planning/evaluation separately across supports |
| Memory budgeting | Current count limits do not bound bytes, rational denominator complexity or wall time; measured 7–551 kB traced peaks concern only small workloads, not RSS or unrestricted exact requests | Investigate explicit byte/resource accounting and failure semantics; measure RSS and Python allocations on declared workloads without claiming count caps guarantee memory |

These are hypotheses for future profiling and design, not promised speedups. No
caching, native evaluator, sampling shortcut, streaming planner or budget redesign
was added in V0.2B release preparation. No paid service or large-scale training is
required or authorized. Static range-model uncertainty and future action/decision
latency remain separate research questions.


## V0.3B betting candidates — evaluate necessity in V0.3E

Evidence: [validation](validation-v0.3b.md) and
[raw timings/allocations](benchmarks/v0.3b-macos-python312.json). Normal validation
is included. Current-street auditing costs O(history length) per call; repeatedly
validating a long path can require quadratic total work. Branching at 90 actions
measured 1.639 ms; retaining 100 siblings traced 79.2–119.4 kB incremental Python
allocations, excluding parent storage. These are not RSS or training-throughput data.

Candidates only, not implemented:
- Incremental betting-state validation with independently established equivalence.
- Explicit trusted internal transition boundaries without weakening external checks.
- Persistent or structurally shared action histories with immutable sibling isolation.
- Reduced redundant validation where correctness and provenance remain preserved.
- Repeated-branch and large-tree memory benchmarks, including RSS and sustained work.

Assess necessity during separately approved V0.3E training-readiness validation.
Preserve independent closure/accounting, atomic rejection, replay audit, hidden-card
isolation and deterministic behavior. No speedup or training readiness is promised.
