# V0.3F validation and critical review

Status: feature review candidate, engine0.3.0; no merge/version/tag/release or
public deployment. Baseline e76610db589da62f7ac519b60175725fb61f449a.
See [ADR0009](decisions/0009-browser-playground.md),
[acceptance](acceptance-v0.3f.md),
[protocol1](playground-protocol-v1.md),
[performance/raw evidence](browser-performance-v0.3f.md),
[information boundaries](playground-information-boundaries.md) and
[local/deployment instructions](playground-local-and-deployment.md).

## Scope and implementation

Actual engine-owned heads-up hand execution through optional api/playground.py;
HandEngine remains audited reference/replay and selected-observation validator.
PokerKitEvaluator0.7.8 remains the sole production evaluator. No core changes,
JavaScript poker engine, strategy, trained model, API server or real-money feature.

Play supports configuration/button/engine descriptors/fold/check/call/bet/raise/
max-all-in, current actor/dealer/blinds/escrow, own cards, legitimate exposures,
actual fold/showdown/tie/refund/absolute settlement. Spectate offers four explicitly
scripted schedules, start/pause/step/speed/1–10-hand limit, public cards by default.
Inspect offers selected metadata/legal descriptors/information/history/events/
refunds/ledger/invariants and a separate explicit privileged synthetic research
summary. Actual audited replay navigates accepted boundaries with partial-prefix
opt-in, playback and read-only controls. Raw private uploads/exports are omitted.

Bounded math displays existing5/7-card ranking, supplied pot odds, hypothetical
physical-outs draw probability, exact/MC common-pot equity and terminal-call EV
with assumptions/uncertainty. No preflop/turn rank is invented, equity starts flop,
no hidden opposing cards or automatic strategic recommendation.

## Executed local checks

- `python -m pytest`: **908 passed,1 deselected**,25.19s;70 new cases and all838
  existing cases unchanged. Python3.12.16, macOS M4 Max36GiB.
- `python -m pytest -m slow`: **1 passed,908 deselected**, final run recorded in completion report. Retained exhaustive
  all2,598,960 five-card hands/distribution and all7,462 ordered comparison values.
- `python -m mypy`: **32 production modules**; scripts glob **22 scripts**, success.
- `python -m pip check`: no broken requirements.
- Source archive/rebuilt-wheel checks passed; authored web inputs/screenshots retained,
  node_modules/dist/cache excluded. Installed core-only and optional-PokerKit0.3.0
  wheel smoke checks passed from a clean venv.
- `npm run typecheck`, `npm run build`: success with exact lockfile and local
  wheel0.3.0/PokerKit/runtime hashes; no mandatory Python dependency added.
- `BROWSERS=all npm test`: **18 passed**, six actual integration scenarios each in
  Chromium141.0.7390.37/Firefox142.0.1/WebKit26.0. No mocked engine results. Loading
  failure test deliberately aborts manifest; remaining runtime operations are real.
- Each browser verifies **106 complete selected response SHA256 values** from
  native Python across10 deterministic scenarios: both buttons, short/unequal
  blinds/stacks, folds before/after flop, all-in runout, royal tie and refund.
  All audited replay boundaries are compared. Same engine across runtimes tests
  portability; it is not an independent rules oracle. Existing independent rule/
  math references and durable fixtures remain retained and executed.
- Python adapter tests cover malformed/duplicate/stale/bound commands, atomic
  rejection, hidden-opponent swaps, observation-only script calls/private RNG,
  explicit research, read-only/partial replay, exact/sample budgets and cap behavior.
- Browser UI tests exercise advertised exact amount/max controls, double-click
  prevention, legitimate selection, Spectate pause/step, explicit research clearing,
  showdown/final balances, math budgets, replay navigation/playback, load failures,
  reset/cancellation, keyboard activation/reduced motion and widths1440/768/390.
- Actual desktop/mobile screenshots: [desktop](screenshots/v0.3f-desktop.png),
  [mobile](screenshots/v0.3f-mobile.png); inspected visually, no horizontal overflow.
- Bounded actual-worker [resource report](browser-performance-v0.3f.md) includes
  raw timings, browser versions, environment, asset hashes, memory limitations.

Python3.11–3.13/wheel/exhaustive remote CI and final browser CI are recorded in
`validation-v0.3f-publication.md` after PR publication; local macOS is not a substitute
for that matrix. Do not consider an older green head sufficient.

## Critical review and corrected issues

1. Prescribed demo originally kept minimum-raising and could reach64-action cap.
   Corrected to one prescribed wager per street then passive advertised choices.
   All48 button/stack/schedule combinations finish; cap still reports active budget,
   never fabricates terminal settlement.
2. A new test wrongly expected unmatched return on both button positions. Actual
   independent chip/action reasoning requires193 returned only for button1 in the
   short7/200 all-in scenario. Test corrected, engine unchanged.
3. Explicit privileged envelope encoding and duplicate JSON keys were hardened;
   tests verify fixed errors/no raw object serialization. Selected manual call sites
   remain the authority; generic encoder alone is not a security proof.
4. Mode/setup controls could remain active while an async request was pending.
   Disabled them/guarded new-hand dispatch; reset remains available for cancellation.
5. Browser harness JSON import and boot-envelope assertions were corrected before
   actual cross-browser execution. No validation was bypassed and no core rule was
   altered to fit a browser test.
6. First remote browser run exposed ubuntu-latest moving to26.04, unsupported
   by pinned Playwright1.56.1. Pinned new browser/deployment runners to24.04;
   existing Python matrix stays unchanged. Final-head rerun is required.
7. Final atomicity review found a failing scripted attempt could consume its RNG.
   Steps now use a private candidate RNG committed only after accepted engine state;
   a regression injects a consuming/failing script and verifies hand/RNG unchanged.
8. Repeated metric retention is capped512; UI64-decision/10-hand bounds and worker
   watchdogs constrain supported usage. Browser owner can modify their own runtime.

## Limits and preservation

No strategic strength/GTO/training/full decision latency claim. Heads-up execution
only, existing rules/schema/observation/replay limitations remain. Native historical
95% evaluator profile is not a measured browser fraction. No full RSS/physical-mobile/
long-session/internet benchmark. Math caps intentionally reject many exact queries.
Reset destroys hand; no persistent bankroll or private replay upload/export. Browser
Python3.12.7 is a pinned runtime, not all supported native interpreters. Pinned assets
need future dependency/security review. Own project license remains unselected;
owner must authorize redistribution/hosting after reviewing notices. No Pages/
account/visibility/paid-plan setting changed. Total paid-service expenditure **$0**.

Historical11 annotated tags/10 releases and old core/tests/reports/fixtures/artifacts
are checked against baseline; source archive excludes downloaded runtime/node_modules
while retaining authored web sources/screenshots. Future proposedv0.3.1 alignment
is documented separately; V0.4 remains unstarted.

## Subsequent final-review corrections

See the additive [correction report](review-corrections-v0.3f.md) for ownership,
discarded-state, result provenance and fail-closed build fixes. Original results
above describe the original candidate; updated target is908 Python/51 browser
tests and29 isolated build checks. PR#21/completion report record final-head CI.
