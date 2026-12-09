# V0.3F final-review corrections

Reviewed baseline: cbfa7edeb636e9ae47e4832a01fc6b44833bf792, PR#21. This is an
additive correction record; previous validation, reports, raw benchmarks and
screenshots remain preserved with their original meaning. Package stays0.3.0;
no merge/version/tag/release/Pages deployment or V0.4 authorization.

## Findings and independent reproduction

- Baseline actual-browser barrier tests failed for startup/repeated reset and reset
  during an action: old hero cards/199-chip stack/TO ACT remained visible while a
  new worker was held in startup. The null-view render returned without clearing
  them. This was reproduced before rebuilding the corrected application.
- Source review confirmed unowned perform catch/finally, initialize and newHand
  continuations and worker error callbacks could mutate newer-session state. Worker
  session/request correlation alone did not own frontend continuations or callbacks.
- Analysis and privileged research JSON had no context ownership/invalidation on
  selected-state changes; source inspection confirmed stale display paths. New
  actual-browser regressions exercise these transitions and assumptions edits.
- Build source review confirmed dist was reused and all wheels found there could
  be shipped. Missing locks were initialized/updated from downloads, including
  licenses. The fix is a fail-closed staged build, not an engine change.
- No listed finding was dismissed. No poker-rule/evaluator defect was alleged or
  corrected; all previously released core production modules remain unchanged.

## Exact ownership design

Frontend generation advances **before** discard/reset/cancel can reject old promises.
Every post-await result/catch/finally in perform and initialize checks its captured
generation before any UI/state mutation. newHand also checks a monotonically owned
new-hand ticket before advancing seed fields. There are no late derived-output
writes in newHand. Timers capture generation, cancellation ticket and selected-view
object; only the active generation/source can execute their callback. stop and
rescheduling invalidate tickets. Reset clears boot metrics/hand/output immediately.

EngineClient separately owns each worker by generation **and exact worker identity**;
message, error and watchdog callbacks verify both. Replies additionally require the
session/current request ID. cancel detaches pending/worker ownership before rejecting;
old errors cannot terminate a newer worker. Active idle errors notify the frontend
and immediately discard its visible state. No extra queue, validation bypass or
core change. Existing single-outstanding request and resource budgets remain.

Every selected operation invalidates derived output before dispatch. Mathematical
results carry original hand binding, replay boundary, UI mode and supplied model
inputs. A context revision and assumptions revision must still match on completion;
input/change events invalidate current/pending math results. Actions/automatic
streets/new hands/mode changes/replay/seek/live/reset all clear derived output.
Privileged research requires explicit confirmation in Inspect and is similarly
bound to its selected context; seek/live/mode changes/reset clear it. These are
presentation/ownership controls, not a visitor security sandbox.

Null-view rendering explicitly clears/marks unavailable cards, stacks, actor/street,
pot/commitments/actions/winner/history/inspector/events/settlement/math/research/
replay positions and timing. Controls remain disabled until a current runtime exists.
Setup preferences remain user inputs, not an apparent active hand or bankroll.

## Clean build and deployment review

Builds use a fresh stage and exact inventory, then replace dist after success;
failed builds retain the previous complete output. A process lock rejects concurrent
builders; after a crashed process an owner may need to remove .cache/build.lock
only after confirming no build is running. Download/cache errors fail closed.
Expected distribution name/version is checked inside wheel metadata and filenames;
package version comes from pyproject. Obsolete/extra wheels/runtime/root files are
never copied. Exact19 assets (plus manifest) are inventoried with bytes/SHA256 and
source revision/dirty status. CI retains the build manifest as an artifact.

Ordinary builds require all11 reviewed vendor entries: five base runtime assets,
PokerKit, packaging, micropip and three license texts. npm lock pins build packages.
No normal build writes a lock or trusts a new digest. The five additional runtime
hashes were intentionally added in this reviewed correction from the already pinned
npm Pyodide0.27.7 package. Future dependency/lock regeneration needs separate review.
Unmodified license texts/notices and original project license status are preserved.

Isolated build regressions check byte-identical outputs, stale wheels/runtime/root
files, each missing entry, wrong runtime/PokerKit hashes, corrupt cached wheels/
licenses, failed-output preservation and a **temporary fixture-only**0.3.0→0.3.1→0.3.0
alignment. Actual repository version never changes. Normal builds leave tracked
lockfiles unchanged. Inventory/source are exact per build, not fabricated timestamps.

Deployment remains manual dispatch from annotated v0.3.1 with full approved SHA,
tag equality/main ancestry, least privileges and separate github-pages environment.
Workflow verifies clean locks/exact clean source provenance. Actual reviewer/tag
restrictions depend on owner GitHub settings, not YAML. Public distribution approval
is still explicitly withheld; Pages remains disabled. Terms/free-hosting/license
review and remaining exact owner steps are in
[local/deployment instructions](playground-local-and-deployment.md#final-review-deployment-conditions-2026-12-09).

## Validation and limits

- Python local:908 normal passed (25.18s), all908 retained unchanged; exhaustive
  1 passed/908 deselected (24.99s),2,598,960 hands and7,462 ordered values.
- Strict typing32 production modules/22 scripts plus the typed build preparation
  helper; dependency check passed. Local clean installed core-only/optional wheel
  smoke passed at0.3.0. Source archive includes authored new build/tests/docs and
  excludes node_modules/dist/cache.
- TypeScript strict checking and clean static build passed.
- Build regression harness passed **29 checks** locally; remote outcomes are recorded in
  the PR/completion report after execution, never inferred from a prior head.
- Local browser execution: **51 passed in4.9min**,17 scenarios ×3 engines: original18 retained,33 new
  test cases grouped into11 scenarios per engine. Actual real workers execute;
  barriers hold their replies, not fabricated poker responses. Virtual-clock tests
  control obsolete timers; no new sleep-based race assertion. Coverage includes
  startup/repeated resets, pending action/math/replay/new, immediate cancel/init,
  stale replies/errors/finalizers, idle error, derived-state ownership and timers.
- Existing106 native response/action/replay digests per engine remain unchanged.
  Isolated engine proof now visits NOTICES.txt rather than replacing main.js: all
  shipped assets are integrity checked, so deliberately replacing main.js correctly
  fails integrity. No integrity/evaluator validation is disabled for testing.
- Python3.11–3.13/both installed wheels/exhaustive plus all browser tests must pass
  in all eight final-head branch/PR jobs. See PR#21 checks and completion report.

No redesign/strategic feature/engine optimization/new mandatory dependency. Prior
performance reports describe their original builds, not timings of this correction;
physical mobile/network/RSS/full decision latency limitations remain. Existing
nonblocking Node action deprecation warnings remain. All chips simulated. Public
publication still needs owner approval; total paid-service expenditure **$0**.

New screenshots are additive: [desktop](screenshots/v0.3f-review-desktop.png),
[mobile](screenshots/v0.3f-review-mobile.png), and
[discarded/unavailable state](screenshots/v0.3f-review-unavailable.png).
Earlier images remain unchanged. Reset also clears the bounded diagnostic timing
list; old timing records cannot appear as current-session measurements.

Read-only GitHub settings verification found the repository public, Pages disabled
(`has_pages:false`), and no deployment environments configured. Required owner
reviewers/tag restrictions therefore do not yet exist and must be configured after
publication approval. No account/repository settings were changed.

Final unavailable-status presentation was additionally rebuilt and checked with two
focused real-browser cancel/error cases (2 passed,5.0s). Original/full ownership
coverage remains51 cases; final-head remote CI runs the complete latest build.

The first remote build-regression run exposed a harness-only portability defect:
it assumed a local .venv even though Actions uses setup-python on PATH. The harness
now resolves the selected interpreter to its absolute executable before entering
the isolated fixture. All29 checks are rerun; no product/hash/CI check is bypassed.

Failure-path audit also covers a worker that returns a fixed runtime-failed reply
without emitting a Worker error event. Runtime-failed/unavailable replies and owned
startup/request exceptions now discard the worker and all visuals consistently.
An actual worker JSON-bridge failure (unrepresentable cyclic input) exercises this
path in the existing failure scenario without mocking an engine response.
