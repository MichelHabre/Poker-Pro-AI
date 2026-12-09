# Privileged replay JSON — format/schema 1

Approved V0.3D specification for v0.3.0-alpha.4; not a public policy input. See [lifecycle](lifecycle-v1.md) and
[ADR 0007](decisions/0007-full-hand-replay.md). Existing source/math/rules unchanged.

## Envelope and deterministic encoding

The root has exactly schema(integer1), rules(string nlhe-cash-v1) and record.
Record is ReplayRecord, encoded as {"type":"ReplayRecord","fields":{...}}.
Every dataclass uses this exact type/fields wrapper; enum values use
{"enum":"HandCategory","value":0} or the corresponding named string enum.
Tuples encode as arrays. Primitives are null/bool/integer/string; no floating-point
JSON numbers. Output uses sorted keys, compact separators and ASCII escaping for
canonical deterministic text. No pickle, serialized executable names, imports from
input or arbitrary constructor resolution. A fixed type/enum registry and exact
field sets admit only the documented contracts; additions require compatibility review.

ReplayRecord contains typed HandId/config, full explicit initial deck, ReplayMetadata,
accepted bound action/fork commands, authoritative event evidence, captured evaluator
outputs and complete marker, schema/rules. Metadata records caller-attested source
revision, runtime, evaluator identity/version/configuration/dependency versions and
optional private seed. Source labels are provenance, not automatically authenticated
Git history. Research artifacts record actual source SHA/fingerprints. A seed alone
does not support cross-version replay; explicit deck is authoritative. Metadata and
deck are never included in public bindings or selected observations.

## Verification procedure

1. Enforce byte/type/schema/rules limits; decode only whitelisted typed contracts.
2. Require compatible explicit EvaluatorIdentity, including configuration/dependencies.
   Unsupported identity is distinct from deterministic replay mismatch.
3. Reinitialize from HandId/config/explicit deck; invoke actual injected evaluation
   if immediate blind normalization leaves a no-decision full runout.
4. Apply accepted bound commands in order through normal atomic engine operations;
   recompute legality, actors, every automatic burn/board/refund/terminal/exposure/
   payout event and final balances. Never treat recorded system events as commands.
5. Compare all reconstructed event and evaluation evidence with the record. Return
   each stable initial/command-boundary state; logical system stages remain in events.
   Public observations can be reproduced from every returned state.

Complete replay is the default and rejects partial records. Partial accepted prefixes
are supported only with require_complete=False and a consistent false complete marker.
Removing commands while retaining complete evidence causes mismatch; removing a final
Paid event without changing the marker is malformed/truncated. Recomputing a coherent
alternative entire record can produce a different valid hand; this format is not a
signature/authentication scheme. External retained hashes/signatures would be needed
to prove provenance against an adversarial complete replacement.

Actual replay re-invokes the compatible evaluator and compares EvaluatedHand value
**and deterministic best-five representative**. Declared identity compatibility must
include deterministic semantics. Normal state audit reuses previously captured outputs
to verify reachability/financial provenance; it is not semantic reevaluation. Never
use direct FullHand construction/cached audit as a substitute for actual replay of
untrusted serialized evidence. Package/source revisions may differ only if their
schema/rule/evaluator semantics remain compatible; otherwise reject or migrate with
a separately reviewed schema, never silently reinterpret old records.

## Parsing and execution budgets

- UTF-8 JSON <=4MiB, at most100,000 decoded/encoded value nodes, nesting depth48.
- Strings <=256 characters; integer tokens <=19 decimal digits, with field-specific
  exact integer/range checks (including rejection of bool chips/enum coercions).
- Objects <=32 fields with duplicate keys prohibited; exact record fields required.
- Commands <=1,024; lifecycle events <=8,192; evaluation records <=2 (heads-up).
- Unsupported schemas/rules/type tags/evaluators are rejected. Malformed input,
  resource budget, incomplete replay, replay mismatch and evaluator failure have
  selected fixed error values. Raw Python exceptions/context never cross the boundary.
- Encoder and decoder share node/depth/string budgets. An oversized valid internal
  history must fail serialization rather than emit a record its own parser rejects.

Input-byte and count caps are not absolute RSS/wall-time guarantees; JSON initially
allocates a bounded input tree, and materializing reconstructed states/history can
require substantial overhead. Full audits can be quadratic per call, repeated paths
potentially cubic. No streaming or caching optimization is implemented. Measure these
limits and retained state growth in separately approved V0.3E readiness validation.

## Safe observation serialization

Use dump_public(engine,state) or dump_observation(engine,state,player) for selected
information only. Public output has a separate PublicHandView/HandObservation type,
no replay record/deck/seed/evaluator data. Selected failure enums may be serialized
by their fixed .value; never serialize a caught privileged exception or its __dict__.
Dataclass immutability and representation redaction do not sandbox arbitrary Python.
