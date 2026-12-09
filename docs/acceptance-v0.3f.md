# V0.3F acceptance — specify before implementation

Keep core/source rules/evaluator/replay unchanged and engine0.3.0. Preserve eleven
historical annotated tags/ten releases and all old reports/fixtures/raw measurements.
Trial first: actual worker installs local PP/PokerKit wheels, starts hand, selected
observation/legal actions, completes actual showdown/settlement and durable replay.
Record browser/runtime/hardware, transfer/load/init/operation/replay/analysis timing,
main-thread heartbeat and memory when available; unsupported metrics explicit.

Implement actual browser Play (human/script), bounded Spectate (pause/step/speed),
Inspect (selected technical output plus explicitly separate research mode), engine-
generated wager bounds, correct additional versus raise-to labels, final balances/
refunds versus active escrow, replay accepted-boundary navigation and bounded math.
All chips simulated. Script labels visible; no strategic recommendations or trained AI.

Budgets: one outstanding worker command,120s initialization watchdog/15s operation
watchdog with hard worker termination; at most64 accepted actions/hand for UI demos,
10 consecutive spectator hands,100 equity samples/10,000 attempts, exact enumeration
<=200 outcomes, replay <=128KiB/64 commands (inside stricter engine parser caps).
Analysis cancellation discards session via worker reset; never silently change method
or return partial results as completed. Revalidate budgets in browser measurements.

Retain838 normal tests, slow2,598,960/7,462, strict typing, Python3.11–3.13 and both
wheel modes. Add adapter privacy/protocol/action/error/budget/demo/replay/math tests;
actual worker/browser/native deterministic equivalence both buttons/default/unequal/
short stacks/all-in/fold/showdown/ties/refunds, desktop/mobile/keyboard/loading/error/
reset races. Capture real UI screenshots and standalone raw browser measurements.

Prepare static subpath-correct build and manual exact-revision Pages workflow,
gated on separately approved revision/tag/environment; do not run deployment now.
Publish feature PR and verify exact-head Python and frontend/browser CI; stop before
merge/version/tag/release/public deployment/V0.4. Proposed future release v0.3.1.
