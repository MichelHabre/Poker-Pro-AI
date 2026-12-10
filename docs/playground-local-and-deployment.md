# V0.3F local run and approval-gated deployment

Approved release **v0.3.1**, engine/package **0.3.1**, is owner-deployed and publicly
verified at **https://michelhabre.github.io/Poker-Pro-AI/**. See the permanent
[deployment verification report](deployment-v0.3.1.md) for evidence and limitations.

## Reproduce locally

Prerequisites: Python3.11–3.13, Node22.17.1/npm10.9.2, free disk space for browser
runtime/test downloads. The shipped browser Python is pinned3.12.7. From repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pip install --no-build-isolation --no-deps -e .
npm ci --prefix web
npm run typecheck --prefix web
npm run build --prefix web
.venv/bin/python web/serve.py
```

Open **http://127.0.0.1:4173/Poker-Pro-AI/**. The server binds loopback only and
serves files, not engine requests. Close with Ctrl-C. No account/backend/credentials.
Build needs network to fetch pinned upstream packages/licenses; visitors use only
same-origin static assets. An unavailable runtime or failed hash produces a visible
initialization error and reset control. Build output is ignored, never committed.

```sh
.venv/bin/python -m pytest
.venv/bin/python -m pytest -m slow -s
.venv/bin/python -m mypy
.venv/bin/python -m mypy scripts/*.py
.venv/bin/python -m web.native_cases
cd web
npx playwright install chromium firefox webkit
BROWSERS=all npm test
cd ..
node web/visual-check.mjs
```

Linux CI installs browser OS prerequisites using `playwright install --with-deps`.
Local test browsers may use `PLAYWRIGHT_BROWSERS_PATH` for a writable cache.
The benchmark command writes the historical default path: use a distinct copied
script/output path for any new measurement; never overwrite retained evidence. Screenshots
come from the running actual application, never a mockup.

## Completed owner deployment and public verification

The owner authorized distribution, configured Pages/protection, dispatched workflow
**owner-approved static deployment** (`.github/workflows/pages-approved.yml`) from
annotated **v0.3.1**, and approved **github-pages**. Successful run
[48449252100](https://github.com/MichelHabre/Poker-Pro-AI/actions/runs/48449252100)
built/deployed exact release commit **2f9666ff275d7cff287f6225bcf5828371b45941**.
[Live Demo](https://michelhabre.github.io/Poker-Pro-AI/) is independently publicly
verified; [permanent report](deployment-v0.3.1.md) records actual browser results,
all 19 asset hashes, public screenshots and recorded owner approval.

Current read-only settings snapshot: Pages source **GitHub Actions**, HTTPS
required, environment **github-pages**, required reviewer **MichelHabre**, only tag
**v0.3.1**, administrator bypass disabled. Prevent self-review is disabled: the owner
initiated and approved this deployment. Preventing self-review would require a
different authorized reviewer; do not weaken or change protection during closure.

This task permits documentation-only closure and read-only verification. Do not
redispatch, redeploy, change Pages/account/protection settings, bump the package,
create another tag/release or merge the documentation PR without separate approval.
Future deployment changes require their own authorization, exact reviewed revision,
actual environment approval and public smoke/integrity verification. Historical
[release handoff](https://github.com/MichelHabre/Poker-Pro-AI/releases/tag/v0.3.1)
remains preserved; its then-unverified URL/gate statements describe release-time
status, superseded by the completed deployment record above.

The release remains package0.3.1, core/evaluator unchanged, npm tooling0.0.0/private.
The build derives wheel metadata from pyproject; its regression derives the baseline
and checks a distinct next patch version/restoration. Both locks and durable alpha.4
fixtures remain unchanged. Documentation CI may rebuild a different README-bearing
wheel for its own checkout; it does not replace deployed release assets or update
the approved release inventory. Public availability does not select a project
license or imply trained intelligence. V0.4 remains separately gated.

## Final-review deployment conditions (2026-12-09)

Normal `npm run build` is now a staged clean build. It validates the reviewed lock
before fetching dependencies, never updates package-lock/vendor-lock, explicitly
checks runtime/wheel inventories and distribution metadata, and replaces dist only
on success. Old wheels/runtime/unknown files never enter the new output. The static
manifest records source Git revision/dirty status plus the exact19 asset inventory,
sizes and SHA256 (manifest itself is excluded to avoid self-reference). CI retains
this manifest with browser results. `npm run test:build --prefix web` exercises
isolated repeated/stale/failed-output/lock/integrity cases; it never edits checkout
locks. Intentional dependency changes require a separate reviewed lock update,
upstream integrity/license verification and all checks, never automatic trust on
first download. Build remains version-derived; current package is0.3.1.

The prepared workflow is dispatch-only, from exact annotated v0.3.1, bound to a full
approved40-character SHA on main; it checks clean lockfiles and exact clean-build
provenance. Read-only build permissions and deployment-only pages/id-token grants
remain. It does not create required reviewers or enforce owner identity by YAML
alone. Owner must actually configure github-pages reviewers/tag restrictions before
any authorized dispatch. These prerequisites were subsequently configured by the
owner; the successful approved deployment and current protections are recorded above.

Reviewed official [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits),
[Pages description](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
and [Terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service):
public repositories support GitHub Free; published site cap1GB/soft bandwidth100GB
per month, and Pages is not for commercial transactions/commercial SaaS or sensitive
transactions. The proposed noncommercial simulated-chip research project appears
consistent with this scope; this is not GitHub approval or a legal certification.
The app has no analytics/persistent private data, but GitHub's hosting logs visitor
IP addresses for security. Hosting limits/Pages description rechecked during public verification on2026-12-10.
Recorded paid-service expenditure remains$0; account invoices were not audited.

The owner has now authorized the published v0.3.1 website distribution. No new
project license is selected. Pinned upstream notices/source links/license texts
remain included and their deployed bytes match the approved inventory. Further
distribution or deployment changes still require applicable owner authorization.
No paid service, domain, payment credentials, strategy/training or V0.4 work here.


## V0.4A alpha package versus deployed v0.3.1

V0.4A release alignment uses Python0.4.0a1 locally and in CI. The unchanged app builds
against the selected checkout's wheel; the build-regression helper accepts stable
or alpha baselines, changes0.4.0a1 ->0.4.0a2 for its isolated transition test, then
restores0.4.0a1 while retaining all29 integrity/restoration checks. The current native
reference is regenerated with the installed alpha. No application behavior changes.

These CI/local artifacts are not a deployment. Public Pages stays at immutable
v0.3.1/source2f9666f and package0.3.1, all19 assets/14,340,755 logical bytes as recorded
in the approved release inventory. Do not regenerate that inventory from an alpha
wheel. The dispatch-only workflow and owner/tag environment protection stay unchanged.
The initial math-panel placeholder issue remains deferred. No deployment or V0.4B
is authorized by alpha publication; all existing readiness/privacy/mobile/license
limitations and $0 CAD paid expenditure remain.

The unchanged static playground branding/release link remains v0.3.1. Local alpha
builds identify the selected engine version in the manifest and authoritative
inspection/protocol data; the public application continues to use its approved
0.3.1 wheel. This release does not update playground branding or deployment.
