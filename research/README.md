# Research workspace

Use `papers/` for bibliographic records and reading notes, `datasets/` for provenance
and schemas, and `algorithms/` for specifications and derivations. No papers or
external datasets have been downloaded. Link to lawful sources; record redistribution
rights before committing third-party content. Never commit private hand histories.
Every claim needs a citation or a reproducible derivation/experiment.


V0.4A executable research lives in `src/poker_pro_ai/research` so installed
wheels carry the concrete Kuhn model and independent reference. This top-level tree
retains bibliographic/algorithm/dataset notes. No third-party papers/code are vendored.
See [accepted ADR0010](../docs/decisions/0010-finite-game-foundation.md) for primary
sources, provenance, acceptance and future separately gated profile/reach requirements.


## V0.4B candidate strategy evaluation

Installed `poker_pro_ai.research.kuhn_profiles` supplies explicit mixed fixtures;
`kuhn_strategy_reference` directly enumerates64 deterministic policies/player from
independent wager-ledger rules; `kuhn_strategy_validation` compares640 individual
values and ten maxima/attained policies. Generic profiles/reach/utility/BR/metrics
remain stdlib-only core code, separate from NLHE and interfaces. See
[specification](../docs/strategy-evaluation-v1.md) and
[validation/raw benchmarks](../docs/validation-v0.4b.md). Candidate PR only;
no CFR, training, release, deployment or V0.4C. Cost $0 CAD.
