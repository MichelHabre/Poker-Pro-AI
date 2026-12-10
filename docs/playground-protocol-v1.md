# Playground protocol 1 — selected JSON boundary

Engine/package0.3.1; approved playground releasev0.3.1. Core schema unchanged. One worker,
one current hand, one replay (<=65 stable states), one outstanding UI request.
Requests exactly {v:1,session:printable ASCII<=64,id:positive monotonic integer,
op:fixed enum,payload:object}. Worker boot is separate and accepts only build manifest.
Responses {v:1,session,id,ok,data?,error?}; errors fixed, no input/exception echo.
New session requires new worker. Duplicate/older IDs rejected; rejected poker actions
never mutate state. Actions carry exact current binding,kind and engine amount.
UI discards replies from older session/worker/request and disables controls pending.

Operations: new(mode,stacks[2],blinds[2],button,seed,demo), view, action(binding,kind,
amount), step(script selected actor), replay(current accepted record), seek(index),
live, inspect(confirmed:true), analysis(method,samples?,opponent?,outs?,draws?,pot,cost).
Only synthetic local hands are accepted. Optional explicit deck in new requires
research:true; used for transparent deterministic research/native-browser tests.
No arbitrary Python/code/eval, external API, persistent storage or private replay IO.

Every ordinary result is explicitly selected table/config/financial/action/refund/
settlement values; Play adds hero0 own cards, Spectate only publicly exposed hands.
Script receives selected actor HandObservation only. Inspect is a separate explicit
request with confirmed:true; research JSON is not retained when leaving Inspect.
No seed/deck/burn/opponent holes/metadata in ordinary JSON or errors/logs.

Analysis uses selected own cards/board and either unknown opponent or **supplied**
scenario holding, never actual hidden cards. Evaluator accepts5/7cards only. Equity
<=100samples/10000attempts, exact<=200outcomes/10000planningnodes, no method fallback.
Pot/cost models are explicit supplied common-pot terminal assumptions, not side-pot
settlement or action advice. Physical-outs probabilities differ from showdown equity.
Replay reconstructs actual audited history and selected views; replay is read-only.
Partial prefix allowed only by explicit replay partial:true. Existing schema unchanged.

UI demo64action cap/10 consecutive hands; 120s load/15s operation wall watchdogs.
Terminate/reload worker cancels synchronous Python; no SharedArrayBuffer/COOP/COEP
required on Pages. Cancellation loses hand and cache; never relabel partial equity.
Budgets/counts are research limits, not allocator guarantees. Browser visitor owns
local runtime; selected projections do not secure competitive multiplayer.

Frontend generation ownership additionally guards every continuation and worker
callback/timer. Selected-state changes clear math/research output; returned math
includes original binding/replay/mode and supplied inputs. Pending assumptions
edits invalidate result display. These are frontend envelopes, not core replay or
Python protocol schema changes. See review-corrections-v0.3f.md.
