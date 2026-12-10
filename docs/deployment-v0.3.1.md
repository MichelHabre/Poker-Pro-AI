# v0.3.1 public deployment verification

V0.3F is completed, released, owner-deployed and independently publicly verified.
Verification date: 2026-12-10 UTC. This record closes documentation only; it does
not authorize another deployment, a new release or V0.4 implementation.

## Release and deployment identity

| Item | Independently observed evidence |
| --- | --- |
| Public HTTPS URL | https://michelhabre.github.io/Poker-Pro-AI/ — HTTP 200, exact repository subpath |
| Approved/deployed source | `2f9666ff275d7cff287f6225bcf5828371b45941` |
| Release | [v0.3.1 — Visual Simulator Playground](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.1), regular release, Python package 0.3.1 |
| Annotated tag | [v0.3.1](https://github.com/MichelHabre/Poker-Pro-AI/tree/v0.3.1), tag object `ba2c85d39594bd2a8d5931412b46271f8a0691d1`, peeled commit exactly as above |
| Workflow | `owner-approved static deployment`, `.github/workflows/pages-approved.yml`, `workflow_dispatch` from v0.3.1 |
| Workflow run | [48449252100](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48449252100), successful |
| Build job | [148820895807](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48449252100/job/148820895807), successful |
| Deploy job | [148821183325](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48449252100/job/148821183325), successful |
| Deployment record | [8428275276 status](https://api.github.com/repos/MichelHabre/Poker-Pro-AI/deployments/8428275276/statuses), success, approved SHA/tag and matching environment URL |

The public manifest has `source.revision` equal to the approved commit,
`source.dirty=false` and `engine=0.3.1`. Browser-visible runtime text and actual
selected Python responses both report 0.3.1. No version bump or tag movement.

## Authorization and current protection

The owner reported authorizing distribution, configuring protection, dispatching
and approving deployment, and personally finding the site functional. The agent
independently read GitHub's run, approval, deployment, Pages and environment APIs
and executed the public-browser checks below. The owner's broader observations
are not presented as additional independent test coverage.

GitHub's [approval records](https://api.github.com/repos/MichelHabre/Poker-Pro-AI/actions/runs/48449252100/approvals)
record **MichelHabre**, state **approved**, for **github-pages**; the same account
initiated the run. Current independently read settings:

- Pages enabled, public, workflow build type, HTTPS enforced, no custom domain.
- Required environment reviewer: MichelHabre.
- Custom deployment policy: exactly tag `v0.3.1`.
- Administrator bypass: disabled (`can_admins_bypass=false`).
- Prevent self-review: disabled, allowing the owner to initiate and approve their
  own deployment. This is owner approval, not separation of duties. Preventing
  self-review would require a different authorized reviewer in this workflow.

This is a snapshot of current protections plus a recorded deployment approval,
not a complete historical settings-change audit. No protection was changed by the
agent. [Curated API evidence](deployment/v0.3.1-github-evidence.json) preserves
identifiers/results without duplicating unrelated account metadata.

## Static asset integrity

Fetched the manifest and all **19 inventoried assets** over HTTPS with HTTP 200
and exact expected URLs. Every path, byte length and SHA256 matched the immutable
[approved release inventory](static-inventory-v0.3.1.json): **14,340,755 logical
asset bytes**, excluding the manifest's self-reference. The inventory includes
runtime/WASM/stdlib, micropip/packaging, notices, UI bundles, synthetic replay
fixture and exactly the PP 0.3.1/PokerKit 0.7.8 wheels. No stale PP 0.3.0 wheel
appears in the served manifest. [Per-asset evidence](deployment/v0.3.1-asset-integrity.json)
records the actual response URLs, status, size and digest, including the manifest.

These comparisons bind served assets to the reviewed release inventory rather
than trusting only the served manifest. Worker initialization also checks the
manifest hashes and successfully loads the same runtime/wheels. This is release
integrity verification, not protection against a compromised entire origin or a
claim to enumerate unknown/unlinked server files.

## Actual public-browser execution

The existing unmodified 51-case Playwright suite is run against the public HTTPS
base URL with no local server: Chromium, Firefox and WebKit, one worker, no retries.
**51 passed**, zero skipped/unexpected/flaky, no retries, in 6.08 minutes.
[Browser results](deployment/v0.3.1-browser-results.json) preserves all test names,
browser projects and statuses.
Each browser checks all **106 native selected response/action/replay boundaries**,
including actual durable alpha.4 replay. This is cross-runtime equivalence of the
same authoritative engine, not an independent poker-rule oracle. The released
mathematical reference/exhaustive validation remains separate.

Coverage includes Play action amounts/keyboard control, bounded Spectate and
pause, explicitly confirmed Inspect and clearing of privileged fields, complete
showdown/settlement, Monte Carlo calculation and exact-budget rejection, replay
navigation/playback, worker startup failures, cancellation/reset, stale callbacks,
result invalidation and responsive/reduced-motion layouts. Fault injection,
request barriers and virtual clocks affect only isolated test-browser contexts;
the actual public JavaScript/Python assets are used. The deployment is not altered.

A separate observation pass exercised desktop Chromium (1440×1120) and a WebKit
mobile viewport (390×844), loading the public URL directly:

| Check | Observed result in both contexts |
| --- | --- |
| Runtime | Actual dedicated Python worker, Python 3.12.7, engine 0.3.1; durable replay boot proof passed |
| Play | Own two cards visible, active opponent cards hidden; engine-generated legal controls |
| Spectate / Inspect | Spectate hid both holdings; research data empty until explicit reveal; cleared on leaving Inspect |
| Complete hand | Eight-action checkdown reached five-card board/showdown and actual settlement; final balances 202/198 from 200/200, conservation and zero-sum profit verified |
| Mathematics | Bounded 100-sample Monte Carlo result displayed with method, supplied assumptions and hidden-card disclaimer |
| Replay | Read-only reconstructed history; next/last/live navigation passed |
| Reset / cancellation | New worker/session replaced prior hand; cancellation cleared active state and showed unavailable status |
| Layout | No horizontal overflow at desktop/mobile viewports; actual screenshots below |
| Network | 21 unique expected URLs per context, GET only, all same-origin under `/Poker-Pro-AI/`, no HTTP errors |
| Privacy observations | No console/page errors, empty local/session storage and cookies; no unexpected external runtime requests |

[Observation evidence](deployment/v0.3.1-public-observations.json) includes browser
versions, selected summary results and request URLs; it does not store research
holdings or full private replay payloads. Native host: macOS 15.7.3, Apple M4 Max,
36 GiB; Playwright 1.56.1. Mobile viewport testing is not physical iOS/Android
certification. Test durations are validation execution times, not new performance
benchmarks or established network/strategic latency measurements.

Known credential patterns were absent from fetched public text assets and
uncompressed PP wheel Python source/metadata; [scope and counts](deployment/v0.3.1-credential-scan.json).
No credentials or unintended hidden information were observed in the inspected
ordinary surfaces, requests, logs or storage. This targeted check is not a proof
of absence or a penetration test. Explicitly privileged synthetic research data
and the published synthetic replay fixture are intentional. A visitor owns their
browser runtime; this is not secure multiplayer or a hostile-user sandbox.

## Actual public screenshots

Captured from the public URL, without replacing runtime responses or rendering a
mockup. Existing local/review screenshots remain unchanged.

- [Desktop Chromium, 1440px](screenshots/v0.3.1-public-desktop.png).
- [Mobile WebKit viewport, 390px](screenshots/v0.3.1-public-mobile.png).
- [Actual showdown settlement and mathematical panel](screenshots/v0.3.1-public-settlement.png).

![Public desktop playground](screenshots/v0.3.1-public-desktop.png)

## Hosting, expenditure and limitations

GitHub Pages serves only inventoried static assets. TypeScript/HTML/CSS presents
results from the actual Python engine in a dedicated Pyodide 0.27.7 worker;
PokerKit 0.7.8 remains the evaluator adapter. No required backend, live poker
integration, real-money wagering, trained policy or strategic intelligence.

Recorded project paid hosting/service expenditure: **$0**. The agent purchased no
service, plan or domain and changed no billing settings. A public repository with
no custom domain is independently confirmed; billing invoices/account expenditure
were not audited. Official [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
permit public repositories with GitHub Free, subject to usage/permitted-use limits.
The app has no observed analytics requests; [GitHub itself logs visitor IPs](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
for security. Upstream notices/source links remain included. Project license is
undecided; public availability does not imply an open-source license.

One **nonblocking display-copy issue** was observed: immediately after initial
startup, the mathematical placeholder says “Runtime unavailable” while the header
and actual worker are ready. Calculations then execute correctly. Public screenshots
retain this observation. No website/source correction is authorized or performed;
a future UI correction requires separate approval.

Other limits remain: heads-up execution, scripted demonstrations, bounded math
and resources, supplied terminal/common-pot assumptions, incomplete behavioral
uncertainty, browser-local privileged inspection, unestablished full strategic
latency and no physical-device/production-load guarantee. Historical performance
and approximately 95% evaluator profiling evidence retain their original build
attribution. Existing Node.js action deprecation warnings are nonblocking.
Readiness stays **LIMITED** for bounded research, **NOT EVALUATED / NOT READY** for
large-scale solving/training. V0.4 small formally specified imperfect-information
games/CFR is the next separately gated research milestone; no implementation,
training, optimization or paid computing is authorized here.

## Documentation closure and reproducibility

This documentation-only branch adds evidence/screenshots and updates README,
CHANGELOG, AGENTS, roadmap and deployment guide. Source, tests, package 0.3.1,
dependency locks, deployment workflow/protection, release inventory, deployed
assets, twelve annotated tags and eleven release records must remain unchanged.
CI on the documentation branch validates its checkout; a README change affects
locally rebuilt wheel metadata, not the immutable already-deployed release wheel.
No inventory regeneration or redeployment follows from documentation CI.

To repeat browser verification, use the existing `web/tests` suite with a temporary
Playwright config that copies the checked-in projects/timeouts, sets `baseURL` to
`https://michelhabre.github.io/Poker-Pro-AI/`, omits `webServer`, stores results under
`/tmp`, uses one worker and no retries. For integrity, fetch each path from
`git show v0.3.1:docs/static-inventory-v0.3.1.json` and compare HTTP 200, byte length
and SHA256; separately verify the public manifest source against the annotated
tag's peeled commit. Protection and approval API URLs are recorded above.

Push/open a dedicated documentation PR, require successful final-head CI, then
**stop for owner documentation-merge approval**. Do not create a tag/release,
redeploy, modify protection, rewrite history or start V0.4.
