# Seam Selection — Map Before You Cut

A plan fails when it prescribes a heavy mechanism up front instead of finding the
thinnest cut that makes the contract's end-state true. This is the discipline that
prevents it: **trace the ground, pick the seam, verify, then prescribe.**

Consult the relevant sections for an unresolved planning concern. These checks
support grounding; they do not require a new plan artifact during another task.
For saved plans, shared observations can be recorded once and linked from each
affected task.

## The Checklist

For any task touching existing or coupled code:

1. **Trace the data/call path.** Start from the entry point named in the contract
   and follow it: who calls this, what state flows in and out, where the observable
   behavior is actually produced. Read the code — do not infer from names. Follow
   ambient state (singleton handles, global caches, env/filter configs, event
   broadcasts) down to the leaf reads and writes; a top-level parameter does not
   prove callees thread it.
2. **Locate the seam.** The seam is the smallest place a change makes the
   contract's end-state true. Prefer the cut that touches the fewest call sites,
   preserves existing invariants, and is provable with a deterministic check.
3. **Map the whole class.** If the task fixes a defect class or establishes a
   property, enumerate every path that can reproduce or violate it: sibling data
   sources, alternate flags or modes sharing one handler (`--dry-run`, `--force`,
   `:memory:`, preview vs. apply), alternate CLI branches, upstream/downstream
   stages, error paths, and ported implementations. Give each path a `Done When`
   or an explicit out-of-scope note.
4. **Compare meaningful alternatives.** When a proposed subsystem, refactor, or
   dependency competes with an existing seam, check whether the smaller change
   satisfies the target. Before merging two readers of the same input record,
   verify they compute the same semantic metric, not just decode the same
   envelope. Do not invent a rejected alternative for routine work.
5. **Record `Assumptions Verified`.** Per existing-code task, write down what you
   confirmed in the exact file and symbol being cut: `file:line`, the observed
   behavior, the invariant you are relying on. Check the cited line before
   calling it verified. A different file can provide `Research Context` about a
   shape or prior art, but it does not prove the target seam exists.
6. **Resolve what is knowable now.** If a grep/read can answer a question, answer
   it before writing the step. Conditional discovery ("if the fetch already
   exists") is a plan that still needs mapping. Reserve Risks And Mitigations for
   irreducible future uncertainty, with an observable signal and mitigation.
7. **Then prescribe steps.** Because the steps are grounded in (1)–(6), they are
   prescriptive — not hypotheses to be discovered during execution. The acceptance
   gate is the contract's end-state (`Done When`), so a cleaner realization than
   first imagined is allowed as long as it still satisfies the contract.

## Verify-First, Then Prescribe

A grounded step reads like: "In `auth/session.py:142`, `refresh()` already
re-reads the token store, so route the new expiry check through it (verified: it
is the single call site for renewal)."

An ungrounded step reads like: "Add a new token-refresh manager that wraps the
session layer." — a mechanism chosen before tracing the path. If you cannot yet
name the seam from the code, the task is not ready to prescribe; trace first.

## Exact Target Evidence

For a task that modifies `parser.py`, an importer that happens to describe the
desired fields is not sufficient `Assumptions Verified`. Read `parser.py` and
cite the symbol or branch that the task changes. Keep the importer citation only
as `Research Context` if it still helps explain the data shape.

Create-only tasks are different: there is no target file to verify yet. Do not
invent a citation. Verify the direct owner or consumer when one exists, and label
any cross-file precedent as research context.

## Verify Test Discovery

When a task adds or changes tests, confirm two distinct facts before prescribing:

1. The runner's configuration discovers the proposed test path.
2. The plan names a command for the literal test file or exact selector.

Run it when the file exists; otherwise distinguish observed runner configuration
from execution planned after implementation. Never claim a future test was run.

The full suite is still the regression gate; neither fact follows automatically
from the other.

## Enumeration Is Not the Invariant

A `Done When` bullet that *lists the cases that must hold* is not the property it
stands for. An implementation can satisfy every listed case and still break the
invariant, so the criterion passes while the thing it protects is false.

State the invariant, and keep the enumeration as examples beneath it. Then apply
the author's test: **assert the bullet against a case you believe is false; if it
still passes, it is not a criterion.** Ask what could satisfy the whole list while
violating the intent — if such a case exists, the list is the wrong gate.

Two related degeneracies are prose-detectable and surface as validator
advisories, but the fix is yours: an `only X does A` partition asserted while
everything still takes one branch is unfalsifiable until the other branch exists
(pair it with a non-X that does *not* do A, and confirm the pair is
distinguishable *now* — else mark it `pending`, not met); and an assertion over a
collection that can be empty — `every declared …` — is vacuously true, so state
what makes the collection non-empty.

## Pin the Cross-Runner Seam

Test discovery (above) asks whether the runner finds a test, never whether
anything tests the *seam between two components that share no runner*. When a task
wires such a pair, the `Done When` must name where the contract across the seam is
pinned — an integration check that exercises both sides — or state plainly that
the seam is not yet covered. A green unit suite on each side is not evidence the
boundary between them holds.

## Worked Example (anonymized)

A trace-quality reframe was planned as: *"build a scoring subsystem that ingests
traces and emits a quality grade."* That is a mechanism, picked before mapping.

Mapping the path showed the traces already flowed through a single normalization
function before storage. The thinnest seam was a derived field computed at that
existing choke point — no new subsystem, one call site, provable with a single
query. Same end-state; a fraction of the blast radius.

The failure mode the checklist prevents: **prescribing the heavy mechanism up
front instead of stating the end-state and letting the seam be chosen.**
