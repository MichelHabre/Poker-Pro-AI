# ADR 0009 — Browser-local engine playground

Status: accepted by final technical approval of be7bdc2; released as v0.3.1.
Base v0.3.0/e76610d; package0.3.1 alignment leaves core unchanged.
GitHub release publication is approved; public deployment remains separately gated.

Use validated pinned Pyodide0.27.7 (Python3.12) in a dedicated worker, the locally built PP
wheel and unchanged optional PokerKit0.7.8 evaluator. Official runtime docs:
https://pyodide.org/en/0.27.7/usage/webworker.html and
https://pyodide.org/en/0.27.7/usage/loading-packages.html.
No assumption of WASM compatibility until actual browser showdown/settlement and
existing durable replay succeed. No evaluator replacement or validation bypass.

Use TypeScript/HTML/CSS, esbuild0.25.12, TypeScript5.9.3 and Playwright1.56.1;
no framework needed for three modes sharing one table. No mandatory Python web deps.
Vendor runtime and wheels into the static build, pinned lockfiles/SHA256 manifest;
no backend, visitor Python code, analytics, persistent private replay or credentials.
Core remains unchanged. New api.playground composes core and adapter types, owns one
bounded worker session and returns selected JSON values. Scripted players receive
only HandObservation. Rendering never calculates legality/dealing/ranking/payouts.

One pending command, monotonic request IDs/session correlation, exact engine binding
for actions, fixed errors. Worker termination cancels computation and discards all
private session state; UI never pretends a cancelled hand completed. Explicit research
mode is required for selected privileged inspection. This is local inspection, not
security against a visitor modifying their own runtime or competitive multiplayer.

Prefer GitHub Pages after proof and approval. Read hosting limits:
https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits.
No Pages enablement/account changes/deployment without separate distribution approval
and actual owner reviewer/tag protections; technical/release approval is insufficient. No paid service.

## Feasibility outcome

Actual worker proof completed an eight-action showdown and settlement and verified
both audited/trusted durable alpha.4 replay in Chromium141, Firefox142 and WebKit26
on macOS/M4 Max with Pyodide0.27.7/Python3.12.7. Source wheel installed through
micropip; no evaluator/rule/validation changes needed. Raw report:
[proof](../benchmarks/v0.3f-browser-poc.json). Initial report output path was wrong;
corrected single-worker run preserves complete measurements separately. Select this
static architecture; no backend/hosting alternative is necessary at present.

All runtime resources and wheels are same-origin build artifacts; npm integrity,
Pyodide lock package hashes and explicit wheel hashes pin build inputs. Worker
prechecks SHA256 manifest before initialization. This establishes integrity relative
to the build, not protection against malicious replacement of the whole origin.
