# V0.3F actual browser resource measurements

Raw: [final resource/workload JSON](benchmarks/v0.3f-browser-resources-final.json),
[pre-atomicity-correction measurements](benchmarks/v0.3f-browser-resources.json),
[initial three-browser feasibility](benchmarks/v0.3f-browser-poc.json).
Harness: web/benchmark.mjs, actual worker + built engine0.3.0 wheel; manifest records
SHA256 of every runtime/wheel asset. Candidate feature tree, not released source.

Measured2026-12-09: Apple M4 Max,36GiB RAM, macOS15.7.3/Darwin24.6.0 arm64,
Node22.17.1, Playwright1.56.1, Pyodide0.27.7/CPython3.12.7, PokerKit0.7.8.
Native development CPython3.12.16. Headless local browsers, loopback static server,
no network/CPU throttling, one fresh browser context then a second worker in the
same cache-enabled context. Fresh context is a cold HTTP context, not a rebooted
machine: OS file/compiled-WASM caches may remain warm. Two runs are observations,
not percentile estimates or a statistically characterized performance guarantee.

| Browser/version | Fresh/warm boot s | Init ms | Selected view median ms (20 each) | 8-action complete hand ms | Actual replay ms | 100-sample math ms |
| --- | --- | --- | --- | --- | --- | --- |
|chromium141.0.7390.37|1.4 / 1.4|2.9 / 2.8|1.6 / 1.7|32.2 / 32.7|29.7 / 27.7|75.1 / 70.7|
|firefox142.0.1|7.4 / 7.2|11.0 / 11.0|8.0 / 8.0|198.0 / 185.0|186.0 / 176.0|459.0 / 459.0|
|webkit26.0|1.4 / 1.4|4.0 / 3.0|2.0 / 2.0|32.0 / 31.0|28.0 / 27.0|68.0 / 68.0|

All operations cross actual postMessage/JSON/Python boundary. Selected view includes
engine-generated current legal descriptors. Raw per-action worker/wall times are
retained; complete-hand timing excludes startup/new-hand, animation and UI rendering.
Replay uses actual audited load/current record with all stable states. Math is
100-sample uniform-unknown opponent showdown equity plus supplied terminal-call EV
on a completed board, seed12345; no hidden opponent hand input. It is not a flop/
preflop worst-case benchmark. No strategic full-decision latency is established.

The table uses the final RNG-atomicity-corrected build. Transfer/heartbeat detail
below records the retained pre-correction run; final exact figures and asset hashes
are independently retained in final raw JSON.

Boot includes integrity reads of runtime assets/wheels, Python loading/import,
local wheel installation and real durable fixture verification. Worker-load times
span1.321–7.232s. Boot-wall minus internal-load residual1–10ms combines worker
startup, message transfer and scheduling; this is not isolated process startup.
Durable fixture replay is separately recorded in raw boot results.

## Transfer, memory and responsiveness

The retained pre-correction run measured static application **14,337,052 bytes** (13.67MiB), including uncompressed runtime,
wheels, notices and fixture. SHA256 manifest pins actual measured asset set.
Worker ResourceTiming fresh transfer totals: Chromium24,400,760 bytes,
Firefox28,529,963 bytes; warm20,217,990 /14,679,375. Encoded bodies total28,523,063
in each run because integrity fetches and runtime loader can both read assets.
These are browser-reported same-origin resource totals, not unique asset size or
packet captures; cached bodies can count again. WebKit reports zero size fields:
**unavailable**, not zero network cost. Final site assets, server compression/cache
headers and internet/mobile transfer have not been measured. Page HTML/CSS/script
loads are additional to worker-only ResourceTiming. The initial logical site size
above includes these assets; complete wire traffic is not asserted.

Committed WASM linear heap ends at **36,306,944 bytes (34.625MiB)** in all six runs.
This is not live Python allocation, process RSS, total browser footprint or a peak
memory guarantee. Chromium's nonstandard main-page performance.memory readings
are in raw JSON; Firefox/WebKit do not expose this field. Worker/Python allocations
and browser overhead cannot be inferred from main-page JS heap. No portable full
browser RSS API was available in this harness.

A16ms main-page heartbeat continues during worker initialization and computation:
maximum observed intervals17.1/17.5ms Chromium,21/21ms Firefox,17/18ms WebKit.
This is bounded-workload responsiveness evidence, not frame-rate certification or
an accessibility audit. UI rendering is tested separately in actual application.

## Practical limits and remaining risks

One worker, one hand/current replay,64 decisions,10 consecutive scripted hands,
16KiB request/128KiB replay,100 MC samples/10,000 attempts,200 exact outcomes/
10,000 planning nodes. Startup watchdog120s/request15s terminates and discards
private hand; limits are not memory allocator guarantees. No large-scale training.
More limited hardware, production caches, physical Safari/iOS/Android, slow networks,
long-duration memory pressure and battery use remain unmeasured. Headless WebKit
coverage is not physical Safari certification. Preserve historical approximately95%
evaluator bottleneck as native workload evidence; do not project that percentage
onto these new browser workloads. Readiness remains LIMITED / training NOT READY.
