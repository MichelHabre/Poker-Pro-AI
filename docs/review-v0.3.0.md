# Consolidation architecture and integration review

Date: 2026-12-09. Baseline alpha.5 c3d43df6de2cd7baf006495c295d3e3e89a8a577.
Status: consolidation development, not final technical/publication approval.
Package stays 0.3.0a5. No merge, version bump, tag or release authorized.

## Reviewed contracts and evidence

AGENTS, README, changelog, architecture, roadmap, rules nlhe-cash-v1, ADRs0001–0008,
lifecycle/replay/information-set specifications, readiness matrix and historical
V0.1/V0.2A–C/consolidated V0.2.0/V0.3A–E reports were reviewed together with current
production, integration/equivalence tests and workload tools. Historical reports
remain dated evidence, including older test counts, scope and package versions.

## Findings

- Core uses standard-library and core imports only. Optional PokerKit0.7.8 is
  translated through HandEvaluator; no complete upstream simulator in production.
  Outer layers remain placeholders; no UI/API/network/filesystem dependency in core.
- Cards/decks/evaluation feed probability/ranges/equity; decision math consumes
  precomputed shares under explicit assumptions. Equity's single common pot is not
  settlement's contribution-layer accounting. Terminal decision EV measures future
  receipts minus new cost; settlement profit measures final minus initial balance.
- Game schema1/BettingState2/settlement1/full-hand1/replay1/DecisionInformation1
  compose explicitly; schema numbers label different contracts, not global versions.
- Betting rights/transitions and lifecycle are shared by audited/trusted execution.
  Trusted handles inherit engine-established provenance; all existing street/card/
  chip/settlement validation remains. No public arbitrary-state trust conversion,
  unrestricted skip option, unbounded registry/cache or duplicate rule engine.
- Selected public/player projections are separate from privileged full states,
  handles, captured evaluator evidence and replay. Fixed error enums cross supported
  policy boundaries. Immutability/ownership do not sandbox hostile Python.
- Actual replay must evaluate and compare complete evidence. All-state audited
  replay and final-only trusted replay have distinct retention contracts; neither
  is authenticated against coherent whole-record replacement.
- Exact DecisionInformation1 preserves legitimate own/public context and full
  remembered actions while removing operational IDs/hidden data. Conditional recall
  assumptions are unchanged; no machine-checked full-game proof or strategy abstraction.
- No production integration defect has been confirmed at initial review. No redesign
  or optimization is justified. Current-status documentation is stale in places:
  README technology table says305 tests and simulator adoption pending; several
  architecture paragraphs express earlier milestone futures without historical labels.
  Correct current descriptions while leaving original milestone evidence intact.

## Focused coverage plan

Existing test_trusted_hand/test_full_hand plus independent hand_workloads.verify
already cover both buttons, tiny/unequal/default stacks, folds, all-in streets,
refunds, siblings, errors, durable fixtures, tampering and hidden-card equivalence.
Existing mathematical_pipeline covers weighted ranges, exact/MC shares and EV.
Consolidation adds the missing bridge: engine-selected decision information to an
explicitly privileged fixed-opponent equity/terminal-call analysis, then actual
integer settlement and replay, proving current-decision EV versus whole-hand profit
and matched common-pot accounting when an overbet is refunded. Board-only ties
and both buttons/stacks are included. These are supplied scenario analyses and
scripted fixture actions, never opponent knowledge granted to a policy or strategy.
Seeded audited/trusted initialization is also compared directly with the equivalent
explicit-deck entry, preserving ambient RNG and replay metadata.

Final executed evidence, preservation inventory and remaining gates:
[consolidated validation](validation-v0.3.0.md).
