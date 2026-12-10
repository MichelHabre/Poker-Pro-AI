# Playground information and ownership boundaries

Protocol1 applies to synthetic local research hands only. Browser visitors own
their runtime: developer tools can inspect WASM memory or alter code. This is not
secure multiplayer, a remote trust boundary or live poker assistance.

| Surface | Selected data |
| --- | --- |
| Play | Public table/events/legal descriptors plus hero p0 own cards; legitimate terminal exposure only |
| Spectate | Public table/events/descriptors; no actor own cards during active play |
| Script | Selected acting-player HandObservation only, plus privately owned local RNG |
| Inspect | Ordinary selected fields until explicit Reveal research fields confirmation; separate holes/burns/count summary |
| Replay | Actual audited reconstruction; same selected Play/public projections, read-only navigation |
| Math | Own cards/public board plus explicitly supplied scenario opponent or unknown uniform range |

Private FullHand, TrustedHand handles, complete replay records, evaluator evidence,
private seed/deck/metadata remain inside Python worker. The JSON encoder rejects
privileged envelope types; call sites explicitly select contracts. Ordinary events
are engine public events, never raw system events. Fixed errors never echo inputs,
Python exceptions or chains. Research summary is cleared on leaving Inspect/new
hand/reset; no console dumps, analytics, localStorage, persistent bankroll or raw
private replay import/export. The diagnostic `window.pp` exposes only the same
validated selected protocol, timing list (capped512) and reset; no engine handle.

One outstanding UI request; one worker-owned session; monotonic IDs and exact action
bindings. Buttons disable while pending. Worker rejects concurrent execution; UI
rejects another request rather than queueing. Reset terminates worker and discards
hand; old session/request replies cannot replace current state. Python rejection
preserves the hand and scripted RNG; monotonic request IDs are consumed. No global RNG mutation.

Limits: request16KiB, serialized private replay128KiB, one current hand/replay,
64 accepted decisions and at most65 replay boundaries, 10 consecutive UI hands,
120s startup/15s request watchdog. Exact equity200 outcomes/10,000 planning nodes;
MC100 samples/10,000 attempts. Worker termination interrupts synchronous Python;
no partial computation is relabeled complete. These are application budgets, not
an adversarial allocator guarantee. Visitor-supplied direct worker messages are
outside the supported one-outstanding-client contract.

Research scenarios are explicit inputs, not inferred opponents. Pot odds/EV use
supplied common-pot terminal-call assumptions, no future spending, no side-pot
conversion, no action advice. Physical-outs calculation is a hypothetical draw
without replacement from known-excluded cards, not a prediction or promise of a
future street. Evaluator accepts exactly5/7 known cards; no preflop/turn ranking.
Equity starts on flop, distinguishes exact/MC method/sample count/uncertainty;
range/model uncertainty is not measured. No trained/strategic intelligence.

Tests exercise hidden-opponent swaps preserving ordinary JSON, script input
isolation, safe malformed/duplicate/stale requests, explicit inspection, replay
read-only behavior, worker cancellation and actual browser results. Preserved core
replay tests cover malformed/tampered/oversized external records; playground does
not expose private record upload at all.

Release v0.3.1 preserves these boundaries and core/replay schemas. Release approval
does not authorize public deployment. Required owner configuration and handoff are
in playground-local-and-deployment.md. No project license has been selected.
