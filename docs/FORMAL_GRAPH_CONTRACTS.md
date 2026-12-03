# Phase XIX — Formal cycle-space contracts and independent acceptance preparation

Phase XVIII's exact candidate d85d4ca5e6a2bd12d918f5fd54d7fcd7e12e22d3 passed all eight push and pull-request workflow runs. See core run 47216391769 and kernel run 47216391798. This includes the developer-authored exhaustive five-vertex graph suite and RC2 rehearsal. Those results are not transferable to a changed commit.

Phase XIX advances the release rehearsal label to 0.2.0-rc.3. The new formal_graph module and formal/GraphContract.lean add two logically distinct proof targets.

## Abstract conditional algebra

For edge index type E and chord index type C, chains are E -> Bool and coefficient assignments C -> Bool. Assume:

- a cycle predicate closed under pointwise XOR;
- an expansion function producing cycles from coefficients;
- chord coordinates of an expansion equal its coefficients;
- a cycle with all chord coordinates zero is zero on every edge (forest-zero property).

The reconstruction theorem shows that every cycle equals pointwise the expansion of its own chord coefficients. The uniqueness theorem shows that pointwise equality of expansions implies pointwise equality of their coefficients. The proof cancels chord values with XOR and invokes forest-zero. These are conditional algebraic statements, not a proof that arbitrary Python graph witnesses satisfy the assumptions. No function extensionality, arbitrary input Lean programs, or admitted proof placeholders are needed.

## Concrete complete projections

The fixed synthetic evidence graph has two simple undirected projections: 18 vertices/18 edges and 17 vertices/15 edges, each with one chord. The generator checks the Python spanning-forest witnesses and produces exact Boolean incidence propositions for every vertex and every edge. It splits only the single chord variable, then uses deterministic forest-leaf elimination to derive each forest edge value. A second proposition checks that each of the two expansions has zero boundary at every vertex. The entire edge-chain assignment is quantified, rather than restricting attention to the 2-core. Numeric identifiers only are emitted from the graph. Bounds: 32 vertices, 32 edges, exactly one independent cycle per projection; unsupported input fails closed.

Six new theorem checks are expected: two abstract conditional statements, two reconstruction propositions and two expansion propositions. The previous six bounded REMETHEON theorems are still required. Lean 4.14.0 must actually run, return success without warnings, and report zero transitive axioms for the six exact new names. The source, complete graph witness digest, projection case digests and report are retained and freshly replayed. This is not a kernel proof of H0, a general spanning-forest theorem, or refinement of the Python implementation; semantic fidelity and reviewer independence remain external.

## Reproduce

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

The unified mathematical_release run/verify now requires this artifact directory in addition to prior checks. Six additional tests cover leaf ordering, deterministic source, unsupported graph scope, axiom reports, missing kernel and optional actual Lean replay. The dedicated kernel CI executes the actual test and unified rehearsal. New execution results are pending at authoring.

## Independent acceptance

Freeze a specific reviewed commit and retain its CI artifacts and archive hashes outside project custody. Ask a separate evaluator to review both the mathematical specification and emitted formulas against the indexed graph, verify the conditional hypotheses and proof scope, reproduce the pinned toolchain checks, construct previously unseen software fixtures with expected outcomes recorded before running, and report failures as well as successes. Review resource limits, licenses and compiler provenance separately. A reviewer must not accept a proof of the wrong formal statement simply because it type-checks.

Do not characterize author-written tests as independent review. Do not equate either the conditional theorem or the concrete cycle formulas with a general graph theorem or physical scientific validation. Release disposition HOLD, scientific status UNASSURED, operational authorization NONE.
