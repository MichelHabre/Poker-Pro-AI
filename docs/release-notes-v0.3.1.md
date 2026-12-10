# v0.3.1 — Visual Simulator Playground

Official regular GitHub release; Python package0.3.1. PR21 reviewed head
be7bdc2572acf4f2d567b361a101b102dbc1bfb1 merged as
c81438eb14979f3f27ed939681794ebfcd5aa63f, preserving eight implementation and six
correction commits. A separate release-preparation PR aligns current metadata and
native reference digests, never historical evidence. The official release record
links its exact final release commit, preparation PR and successful main/tag CI.
No PyPI publication or public website deployment. No verified Live Demo.

## Architecture and capabilities

Actual authoritative Python engine in a dedicated Web Worker: Pyodide0.27.7 /
Python3.12.7, TypeScript5.9.3, esbuild0.25.12, PokerKit0.7.8; selected versioned
playground protocol1. No required backend, mandatory new Python dependency or JS
poker engine. Core/evaluator remains byte-identical to V0.3.0. Play, Spectate and
Inspect offer configurable heads-up stacks/blinds/dealer, engine-generated legal
actions/exact wager bounds, automatic streets/all-in runouts/settlement and four
explicitly scripted demonstration opponents. Bounded consecutive hands, selected
public/player inspection, separately confirmed privileged synthetic research,
assumption-bound mathematical analysis/uncertainty and actual audited read-only
replay are supported on responsive desktop/mobile layouts. Chips are simulated;
scripts are not trained intelligence or strategic recommendations.

## Final-review corrections

Frontend generations and worker identity/session/request correlation own every
asynchronous continuation/timer. Discarded states clear immediately; math results
belong to their state and supplied assumptions; privileged inspection invalidates
on context changes. Runtime failure disposes the worker and all current data.
Staged clean builds enforce mandatory reviewed dependency hashes, exact asset and
wheel inventories, read-only normal-build locks and release-source provenance.
The build regression baseline now derives from pyproject rather than hardcoded
0.3.0; a distinct temporary next patch checks transition/stale removal/restoration.
Actual native execution regenerates version-dependent browser response digests.
No engine optimization or unrelated production feature was added.

## Validation and release gate

- 908 normal Python cases; exhaustive2,598,960 five-card hands /7,462 ordered values.
- Python3.11–3.13 CI, strict typing32 production modules/22 scripts/build helper.
- Core-only and optional-PokerKit installed0.3.1 wheels; source archive/rebuilt wheel.
- Strict TypeScript;51 actual browser cases (17 each Chromium/Firefox/WebKit).
- 106 native/browser response/action/replay comparisons per browser; retained alpha.4
  replay compatibility, generation/cancellation and math/research invalidation cases.
- 29 isolated build checks: repeated byte identity, stale file/wheel removal, missing
  reviewed hashes, corrupted cached inputs, failed-output preservation, version
  transition/restoration; both tracked locks unchanged during normal builds.
- Final0.3.1 asset inventory/sizes/SHA256 recorded separately in
  [release inventory](static-inventory-v0.3.1.json). Clean manifests additionally
  record exact source revision and dirty=false; CI retains them with browser results.
- Historical reviewed19-asset macOS/Linux byte-identity evidence remains separately
  in [correction record](review-corrections-v0.3f.md), not attributed to a new build.

Publication requires successful Python and browser CI on both merges and the final
tag. The GitHub release record contains post-commit outcomes and immutable run URLs;
this pre-tag document does not assert checks that have not yet completed.

## Performance and limitations

Preserved original measured build: startup1.37–7.44s; eight-action checkdown31–198ms;
bounded100-sample mathematical workload68–459ms; committed WASM heap34.625MiB;
historical logical static assets14,338,192bytes. These are original V0.3F measurements,
not new corrected/version-aligned release timings. Raw artifacts preserve browser,
OS/hardware, workload/seed/caps and instrumentation methodology. Local validation
host: macOS15.7.3, AppleM4Max,36GiB, CPython3.12.16, Node22.17.1/npm10.9.2;
browser runtimePython3.12.7, Chromium141/Firefox142/WebKit26. CI uses Ubuntu24.04
for actual browser validation. No total browser RSS, physical-device, production
network or full strategic decision-latency claim. No new performance optimization.

Heads-up execution only; general2–9-player settlement is not multiway betting.
Explicit research inspection is not a hostile-visitor sandbox/secure multiplayer.
Exact/MC budgets and watchdogs bound workloads, not adversarial allocation. Reset
loses the hand. Math has supplied common-pot terminal assumptions, incomplete
behavioral/range uncertainty and no action advice; historical approximately95%
evaluator bottleneck remains. No professional strategy, trained AI, CFR/GTO or
large-scale training claim. Readiness LIMITED for bounded research and NOT
EVALUATED / NOT READY for large-scale solving/training. Existing nonblocking
Node.js action deprecation warnings are retained. Project license undecided.

## Evidence and deployment gate

[Implementation PR21](https://github.com/MichelHabre/Poker-Pro-AI/pull/21),
[ADR0009](decisions/0009-browser-playground.md), [protocol](playground-protocol-v1.md),
[information boundaries](playground-information-boundaries.md),
[original validation](validation-v0.3f.md), [correction report](review-corrections-v0.3f.md),
[release validation](validation-v0.3.1.md), [historical performance](browser-performance-v0.3f.md),
[raw proof](benchmarks/v0.3f-browser-poc.json),
[raw workloads](benchmarks/v0.3f-browser-resources-final.json),
[deployment handoff](playground-local-and-deployment.md),
[original desktop](screenshots/v0.3f-desktop.png), [original mobile](screenshots/v0.3f-mobile.png),
[corrected desktop](screenshots/v0.3f-review-desktop.png),
[corrected mobile](screenshots/v0.3f-review-mobile.png),
[discarded-state screenshot](screenshots/v0.3f-review-unavailable.png).

Public distribution authorization and actual github-pages required owner reviewer,
tag restriction and bypass/self-review settings are separate prerequisites. No Pages
enablement/settings changes/dispatch during publication. Expected URL remains
unverified. Public availability does not grant an open-source license. Preserve
upstream license texts/notices in all distributed assets. All historical commits,
PRs, annotated tags, releases, reports, fixtures/screenshots and raw artifacts remain
intact. No V0.4. Total paid-service expenditure: **$0**.
