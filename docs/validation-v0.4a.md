# V0.4A — Game-theoretic foundation candidate validation

Status: implemented candidate for independent review, not merged/released. Approved
base `32a1277f4a383e25facab5fb906dc8368fbb0c05`; branch
`feature/v0.4a-game-theoretic-foundation`. Specification-first commit53e1cda precedes
implementationab5f046. Package0.3.1 remains unchanged; proposed
v0.4.0-alpha.1/Python0.4.0a1 requires separate release preparation/approval.
No strategic intelligence, solver, behavioral-profile evaluation or training.

## Exact acceptance and independent derivation

[Proposed ADR0010](decisions/0010-finite-game-foundation.md) specifies original
stdlib-only contracts, runtime rejection, Kuhn rules, provenance and later profile/
reach requirements. Concrete game/reference belong in installed `research` -> `core`.
Reference imports only dataclasses/Fraction, not production transitions, nodes,
selected-information keys or payoff helpers. Its separate five-line table computes
net utility as pot award minus ante+wager. Independent recall reconstructs each
player's own prior information-set/action sequence from proper history prefixes;
production traversal separately carries those memories along paths.

| Complete-tree measure | Observed / independently expected |
| --- | --- |
| Root-relative history nodes | 55 /55 |
| Chance / player / terminal nodes | 1/24/30 /1/24/30 |
| Edges; maximum depth (root0) | 54;4 /54;4 |
| Information sets | 12 /12 |
| Sets per player; histories per set | 6;2 /6;2 |
| Player-history recall comparisons | 24 /24 |
| Terminal signed net-chip payoff comparisons | 30 /30 |

Every history, chance probability, actor, ordered legal actions, key/partition and
terminal utility is compared. Six ordered unequal J/Q/K deals each have exact1/6
chance. Check-check pays winner+1, called bets+2, folds bettor+1; other player receives
opposite. Utility is relative to pre-ante balances, not pot size. Distinct ranks
prevent ties. All chance/terminal mathematics uses Fraction. No RNG used.

Hidden-card changes preserving own card/public actions produce equal selected views
and keys. All12 distinct legitimate views have distinct keys; each key contains only
actor, own rank and ordered public actions. Privileged states/tree records contain
both cards and are not selected observations. Full-tree Kuhn recall is not a proof
of NLHE recall or unrestricted research readiness.

Fault-injection tests show independent comparison rejects structurally valid wrong
chance probabilities, legal-action order and keys, plus wrong terminal utilities.
Adversarial tests cover malformed exact mass (no renormalization), duplicates/invalid
labels/actors, invalid states/actions, immutability and sibling independence,
inconsistent information sets, forgotten own information/actions, cycles including
zero-weight branches, repeated equivalent states under distinct histories, zero-depth
terminal roots and inclusive budget boundaries.

## Budgets, reproducibility and measured resources

Run from repository root with the installed development package:

```sh
.venv/bin/python scripts/validate_kuhn.py --output /tmp/kuhn-validation.json
.venv/bin/python scripts/validate_game_distribution.py \
  --output /tmp/distribution-validation.json \
  --optional-wheel web/.cache/pokerkit-0.7.8-py3-none-any.whl
```

Standalone validator enforces a **60-second child-process timeout**. Structural
traversals use maxima256 histories/depth8/16 outgoing edges. Exact Kuhn boundary
55/depth4/6 outgoing edges succeeds; nodes54,depth3,edges5 explicitly fail. No
truncation is a successful result. Zero-weight edges are retained, and cycles are
checked against ancestors only; sibling transpositions retain separate histories.
Provider equality must capture progress; callbacks must be pure and terminate.
These caps are not a malicious-code or allocator sandbox.

[Raw deterministic evidence](benchmarks/v0.4a/kuhn-validation.json) records clean
source `d60c56e7f51257af9523f14e7ca07403ca022d90`, command, full environment,
configuration, counts, failed cases (none), deterministic result SHA256 and no RNG.
Full comparison plus three negative budget probes measured **3.675ms**, Python
allocation peak **66,998 bytes** via tracemalloc, process peak RSS **21,839,872 bytes**
via macOS resource.getrusage (whole child lifetime). One measured run, no warmup or
statistical performance inference; elapsed excludes process startup/git metadata,
includes allocation instrumentation. Not solver/training or strategic decision latency.
A prior run produced the same deterministic result hash; elapsed/RSS are not expected
to be identical across runs.

Environment: Apple M4 Max,36GiB RAM, macOS15.7.3 arm64, CPython3.12.16,
Node22.17.1/npm10.9.2. Browser pins retain Pyodide0.27.7/Python3.12.7 and PokerKit0.7.8.
Python3.11–3.13 compatibility is checked remotely, distinct from local3.12 evidence.

## Retained local regressions

[Raw commands/results](benchmarks/v0.4a/local-regression.json) preserve actual logs:

- **1,025 normal tests passed**,1 slow deselected; all908 baseline cases retained.
- Explicit slow run: **1 passed**, exact distribution of all2,598,960 five-card hands,
  all7,462 comparison values/ordering;24.303671s enumeration,24.49s pytest wall time.
- Strict mypy:37 production/research modules,24 scripts,1 browser preparation helper.
- Strict TypeScript, clean staged browser build and all29 build checks pass;
  repeated-build byte identity, exact19-file inventory, failure preservation and locks
  tested. Native fixture regeneration:10 cases/106 protocol-replay boundaries,unchanged.
- [Source archive/rebuilt wheel evidence](benchmarks/v0.4a/distribution-validation.json):
  required game/research/typing/source entries, isolated core-only installed wheel and
  optional PokerKit0.7.8 installed smoke checks pass. Both exercise complete independent
  Kuhn validation and retained existing mathematical/settlement/replay smoke checks.
- **51 Playwright tests passed** across Chromium141,Firefox142,WebKit26 (5.0minutes);
  each browser compared106 actual native response/action/replay boundaries.
  [Raw browser log and candidate build identity](benchmarks/v0.4a/browser-regression.json).

Initial failures were investigated, not bypassed: sandbox DNS prevented the existing
PyPI metadata request during a browser build; identical code passed with authorized
network access. New archive-verifier path safety check initially compared resolved
/private/var paths to unresolved /var on macOS. Corrected only the test helper in
additive commit2be00ff; [original failure](benchmarks/v0.4a/distribution-initial-failure.json)
retains source/dirty state and logs. Clean-source rerun passed. No production game
or historical evaluator/simulator defect was found during these checks.

## Preservation and limitations

All twelve annotated tags/eleven official releases are preserved; no new tag/release
or deployment. Existing NLHE modules, replay fixtures, historical benchmarks/screenshots,
web source, npm/vendor locks, package metadata, immutablev0.3.1 inventory and dispatch-
only deployment workflow are unchanged. The public HTTPS application remainsv0.3.1
at source2f9666f; [read-only verification](benchmarks/v0.4a/public-preservation.json)
confirmed all19 asset sizes/hashes and14,340,755 logical bytes excluding manifest.
The initial mathematical “Runtime unavailable” placeholder issue remains documented
and unfixed; actual calculations remain functional.

Original code only; primary source links and rights/provenance in ADR0010. Kuhn's
published first-player value **-1/18 chip** (original paper,p100) is a later strategy
reference, not calculated/solved here. No expected strategy utility, best response,
exploitability, CFR, self-play, training, new optimization or NLHE abstraction.
Generic providers must meet explicit immutable/hashable-state, equality and purity
obligations. No external evaluator/library independently validates this toy game;
independence is a separate original rules-table/payoff/recall implementation plus
full finite coverage and fault injection. Large games are not evaluated.

Retain heads-up-only NLHE execution, scripted rather than trained playground opponents,
LIMITED bounded research readiness, large-scale solving/training NOT EVALUATED,
unestablished full strategic decision latency, uncertified physical mobile devices,
targeted privacy checks rather than a complete security audit, browser-local rather
than secure multiplayer, undecided project license and nonblocking Node.js Actions
warnings. Total paid-service expenditure **$0 CAD**.

## Candidate CI and review gate

Final feature-head CI and GitHub's synthetic merge snapshot are separate identities.
The completion report/PR records all eight exact-head job links (push three Python+
browser, PR three Python+browser) after completion. Candidate code/documents do not
predict those outcomes. No checks skipped or bypassed; any failure needs an additive
correction and new-head validation. Stop with PR open for independent exact-head
review. Merge, release preparation/publication/deployment and V0.4B remain gated.
