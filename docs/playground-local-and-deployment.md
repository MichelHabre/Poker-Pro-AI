# V0.3F local run and approval-gated deployment

Feature candidate only. Engine/package remains **0.3.0**. No public deployment has
been performed; the anticipated https://michelhabre.github.io/Poker-Pro-AI/ address
is unverified and must not be advertised as a live demo.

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
node benchmark.mjs
cd ..
node web/visual-check.mjs
```

Linux CI installs browser OS prerequisites using `playwright install --with-deps`.
Local test browsers may use `PLAYWRIGHT_BROWSERS_PATH` for a writable cache.
Raw workload output goes to docs/benchmarks/v0.3f-browser-resources-final.json; screenshots
come from the running actual application, never a mockup.

## Future owner-approved publication (not authorized/executed now)

1. Review the feature PR, its exact head and all Python/browser checks. Approve a
   history-preserving merge separately; wait for merged-main CI.
2. Prepare a separate reviewed **v0.3.1** alignment PR: pyproject version, installed
   version assertions, old CI wheel globs/smoke expected versions, web build wheel
   selection/manifest engine field, UI baseline version text, native fixture engine
   field/digests, README/CHANGELOG/roadmap and relevant workflow/report expectations.
   Historical fixtures/reports/tags retain their original metadata. Rerun normal,
   exhaustive, typing, source/wheel and actual browser equivalence/build checks.
3. After approval and final main CI, create an annotated immutable v0.3.1 tag and
   release. Preserve all old tags/releases. Check tag CI before deployment.
4. Owner: Settings → Pages → Build and deployment → Source → **GitHub Actions**;
   Settings → Environments → github-pages → require an owner reviewer and limit
   deployment to the approved release tag. Check free-hosting terms/repository
   visibility and licensing authorization. No plan/visibility/account changes now.
5. Dispatch **owner-approved static deployment** from tag v0.3.1 with `approved_sha`
   equal to the full final reviewed release commit and `release_tag=v0.3.1`.
   Workflow refuses a different dispatch ref/tag/SHA or a revision outside main;
   the github-pages environment is the final owner approval gate. It does not
   configure or enable Pages. Build uploads only web/dist; no secret required.
6. Verify the actual deployment URL/subpath, all runtime assets, Play/Spectate/
   Inspect, math/replay and mobile layout in the public build. Then add a prominent
   **Live Demo** link and record exact deployment/CI URLs through reviewed docs.

The static workflow is prepared but has never been dispatched. The environment
review rule must be configured by the owner before use; YAML alone cannot enforce
an account setting. No merge, tag, release or public deployment is authorized now.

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
first download. Build remains version-derived; current package stays0.3.0.

The prepared workflow is dispatch-only, from exact annotated v0.3.1, bound to a full
approved40-character SHA on main; it checks clean lockfiles and exact clean-build
provenance. Read-only build permissions and deployment-only pages/id-token grants
remain. It does not create required reviewers or enforce owner identity by YAML
alone. Owner must actually configure github-pages reviewers/tag restrictions before
any dispatch. Pages remains disabled and no deployment has been attempted.

Reviewed official [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits),
[Pages description](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
and [Terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service):
public repositories support GitHub Free; published site cap1GB/soft bandwidth100GB
per month, and Pages is not for commercial transactions/commercial SaaS or sensitive
transactions. The proposed noncommercial simulated-chip research project appears
consistent with this scope; this is not GitHub approval or a legal certification.
The app has no analytics/persistent private data, but GitHub's hosting logs visitor
IP addresses for security. Terms must be rechecked before actual publication.

**Public distribution authorization is still withheld** by the owner pending final
review. No new license is selected. Pinned upstream notices/source links/license
texts are included; project code/assets and dependency redistribution authorization
must be confirmed by the owner with final publication approval. Availability of free
hosting and permissive/open-source dependencies does not itself grant that approval.
