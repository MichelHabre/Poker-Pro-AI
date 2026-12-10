# V0.3F local run and approval-gated deployment

Approved release **v0.3.1**, engine/package **0.3.1**. No public deployment has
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
cd ..
node web/visual-check.mjs
```

Linux CI installs browser OS prerequisites using `playwright install --with-deps`.
Local test browsers may use `PLAYWRIGHT_BROWSERS_PATH` for a writable cache.
The benchmark command writes the historical default path: use a distinct copied
script/output path for any new measurement; never overwrite retained evidence. Screenshots
come from the running actual application, never a mockup.

## Official v0.3.1 release and owner deployment handoff

GitHub release publication is approved; public distribution and deployment are not.
See [release notes](release-notes-v0.3.1.md) for final SHA/CI evidence through the
immutable release record. The release-preparation PR aligns package, assertions,
CI, UI and actual native response digests to0.3.1. Build derives wheel metadata
from pyproject.toml; build regression derives baseline and tests a distinct next
patch version, restoring original output. Private npm tooling remains0.0.0/private:
it is not a published package or the engine version. Both dependency locks remain
unchanged. Existing durable alpha.4 replay fixtures retain their original metadata.

**Owner steps, only after separate public-distribution authorization:**

1. Open [Pages settings](https://github.com/MichelHabre/Poker-Pro-AI/settings/pages),
   choose Build and deployment → Source → **GitHub Actions**.
2. Open [environment settings](https://github.com/MichelHabre/Poker-Pro-AI/settings/environments),
   create **github-pages**, require the authorized owner reviewer and restrict
   deployment to tag **v0.3.1**. Review administrator-bypass and self-review settings.
   If the owner initiates and approves their own run, preventing self-review requires
   a different authorized reviewer. Do not silently weaken existing protections.
3. Use workflow **owner-approved static deployment**, filename
   `.github/workflows/pages-approved.yml`. Obtain the immutable peeled release SHA:

   ```sh
   RELEASE_SHA=$(gh api repos/MichelHabre/Poker-Pro-AI/commits/v0.3.1 --jq .sha)
   gh workflow run pages-approved.yml --repo MichelHabre/Poker-Pro-AI --ref v0.3.1 -f approved_sha="$RELEASE_SHA" -f release_tag=v0.3.1
   ```

   The final publication report supplies the exact SHA and fully expanded command.
   Dispatch only after separate authorization and actual protection configuration.
4. Open the Actions run, review the deployment awaiting **github-pages**, select
   **Review deployments**, select the environment and **Approve and deploy** as
   the required reviewer. Build is exact annotated tag/SHA on main, clean provenance,
   read-only locks and inventoried static output. Workflow does not enable Pages.
5. Expected address **https://michelhabre.github.io/Poker-Pro-AI/** is unverified.
   After actual deployment verify HTTPS/subpath/runtime/worker/version0.3.1,
   Play/Spectate/Inspect, complete showdown/settlement, math/replay, reset and
   cancellation, responsive layout, same-origin requests and no private data,
   secrets or analytics leakage. Only then add Live Demo through reviewed docs.

Do not run deployment during this release task. No paid plan/domain, account or
visibility change, package registry publication or payment credentials authorized.
Project license remains undecided; public availability is not an open-source license.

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
any dispatch. Pages remains disabled and no deployment has been attempted.

Reviewed official [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits),
[Pages description](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
and [Terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service):
public repositories support GitHub Free; published site cap1GB/soft bandwidth100GB
per month, and Pages is not for commercial transactions/commercial SaaS or sensitive
transactions. The proposed noncommercial simulated-chip research project appears
consistent with this scope; this is not GitHub approval or a legal certification.
The app has no analytics/persistent private data, but GitHub's hosting logs visitor
IP addresses for security. Terms rechecked for release preparation on2026-12-10; recheck before actual deployment.

**Public website distribution authorization remains separately gated** by the owner.
GitHub release publication is approved, not Pages deployment. No new license is selected. Pinned upstream notices/source links/license
texts are included; project code/assets and dependency redistribution authorization
for the public website must be separately confirmed by the owner before deployment. Availability of free
hosting and permissive/open-source dependencies does not itself grant that approval.
