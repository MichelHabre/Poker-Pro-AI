# Game-Theoretic Foundation

V0.4A is a bounded mathematical game-model foundation, not a strategy evaluator,
solver or trained poker AI. Python package version: **0.4.0a1**.

## Implementation and exact evidence

- Original stdlib-only finite two-player zero-sum contracts: typed immutable chance,
  player and terminal nodes; unique exact nonnegative Fraction chance weights summing
  to one; signed zero-sum terminal utilities; pure transition port.
- Deterministic bounded history traversal separates histories from states, detects
  cycles on the current path, retains zero-weight structural edges and rejects budget
  overruns without partial success. Default validation caps:256 histories,depth8,
  16 outgoing edges; standalone validation has a60-second child-process timeout.
- Research-layer Kuhn: J<Q<K, six ordered unequal deals at1/6, one-chip ante/bet,
  fixed first opener, no raises. Five terminal public lines; net-chip payoffs
  +1 for checked showdown/fold wins and+2 for called-bet wins, opposite for loser.
- Independent original rules table, contribution/payout arithmetic and prefix-based
  perfect-recall reference import no production transition/key/utility helpers.
  Complete comparison: **55 histories,54 edges,depth4;1 chance/24 player/30 terminal
  nodes;12 information sets,six per player,two histories each;all30 terminal payoffs
  and24 own remembered decision sequences**. Selected views include only actor,
  own rank and ordered public actions. Fault injection validates oracle sensitivity.
- Kuhn's published first-player equilibrium value **-1/18 chip** is reserved for later
  strategy validation; this milestone does not compute an equilibrium.

## Validation and release alignment

- **1,025 normal tests**, retaining all908 baseline tests; Python3.11–3.13 compatibility.
- Exhaustive validation of **2,598,960 five-card hands and7,462 ordered comparison values**.
- Strict typing:37 production/research modules,24 scripts and1 browser preparation helper.
- Source archive/rebuilt-wheel validation with py.typed/new research; isolated installed
  core-only and optional PokerKit0.7.8 evaluator modes, including retained replay smoke tests.
- Strict TypeScript, clean19-asset build, all29 build checks and51 Playwright tests
  across Chromium/Firefox/WebKit,106 native protocol/replay comparisons per browser.
- Release-only metadata/assertions/wheel-smoke alignment. Browser build regression
  accepts alpha baseline0.4.0a1, tests valid temporary0.4.0a2 and restores baseline;
  stable support, both locks and all integrity/failure/restoration checks retained.
  Current native reference regenerated using the installed alpha. No game/strategy
  or frontend behavior changes and no dependency additions.

## Measured environment and limitations

Original clean-source Kuhn validation plus three negative budget probes measured
**3.675ms**,**66,998bytes traced peak Python allocation**,**21,839,872bytes whole-child
peak RSS** on AppleM4Max36GiB/macOS15.7.3arm64/CPython3.12.16. Tracemalloc covers the
validation/probes; RSS uses macOS resource.getrusage. One instrumented run, excludes
process startup/git metadata, not a statistical throughput or latency guarantee.
Historical local exhaustive enumeration24.303671s. Node22.17.1/npm10.9.2;
browserPyodide0.27.7/Python3.12.7, pinned PokerKit0.7.8. Raw evidence and reproduction
commands remain linked in the validation reports.

Providers must supply immutable/hashable states, progress-sensitive equality and pure
terminating callbacks; budgets do not sandbox hostile/blocked callbacks or guarantee
universal memory limits. Independent oracle is original separate code, not an external
library. Kuhn recall does not prove NLHE recall, strategic strength or solving feasibility.
No profile utility, best response, exploitability, CFR, self-play, training, NLHE
abstraction or new optimization. Readiness remains LIMITED for bounded research,
large-scale solving/training NOT EVALUATED / NOT READY; full strategic decision latency
unestablished. Preserve heads-up-only executable NLHE, scripted opponents, uncertified
physical mobile devices, targeted privacy checks rather than a full security audit,
browser-local rather than secure competitive multiplayer, undecided project license
and nonblocking Node.js Actions warnings. Math-panel initial placeholder issue remains
documented and deferred; actual calculations work.

## History and deployment

Implementation PR #24 reviewed0d0d8ee merged asd02ee10 with all eight incremental
commits preserved. Separate release-alignment PR, exact final release commit, annotated
tag object/target and CI links are recorded below after successful validation.

All12 historical annotated tags and11 release records remain intact; this prerelease
adds one of each. **v0.3.1 remains the latest regular release** and the public playground
continues at source**2f9666ff275d7cff287f6225bcf5828371b45941**. The19 approved assets
retain14,340,755 logical bytes and their immutable SHA256 inventory. No redeployment,
Pages/protection change, registry publication or V0.4B development.

Total paid-service expenditure: **$0 CAD**.
