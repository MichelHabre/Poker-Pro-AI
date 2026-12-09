# Playground third-party inventory

No project license selected; that remains the owner's explicit decision.
Cards, table and suit icons are original CSS/text/Unicode; no copied poker-client assets.
System fonts only; no analytics or external font requests.

Runtime build assets (same origin; no CDN request at visitor runtime):
- Pyodide0.27.7: MPL-2.0, https://github.com/pyodide/pyodide/blob/0.27.7/LICENSE.
  Unmodified runtime distribution, not relicensed by PP. Contains CPython3.12.7
  and Emscripten components under their upstream notices/license terms:
  https://github.com/python/cpython/blob/v3.12.7/LICENSE and
  https://github.com/emscripten-core/emscripten/blob/3.1.58/LICENSE.
- micropip/packaging: versions/hashes from bundled Pyodide lock; micropipMPL-2.0,
  packagingApache-2.0/BSD-2-Clause. Their wheels retain original dist-info licenses.
- PokerKit0.7.8: MIT. Its wheel retains the original license; see ENGINE_NOTICES.txt.

Development only: TypeScript5.9.3 Apache-2.0; esbuild0.25.12 MIT;
Playwright1.56.1 Apache-2.0. npm lock retains versions/integrity. Browser engines
are Playwright test downloads, not shipped in the static application.

Build downloads pinned runtime packages from jsDelivr and the exact PokerKit wheel
from PyPI with SHA256 validation; end users load same-origin assets only. Wheel
SOURCE_DATE_EPOCH fixed1735689600 for reproducible ZIP timestamps. Build manifest
hashes protect integrity relative to the reviewed static build, not malicious origin
replacement of the manifest itself. No account, payment or external backend.
