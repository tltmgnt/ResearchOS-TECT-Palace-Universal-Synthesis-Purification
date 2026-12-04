# Phase XXXII — Conditional finite-field fiber cardinality and Euler count foundations

Corrected RC14 revision b2806f6fa97029f49117ff884eb1f5adefe8627b passed all four pull-request workflow categories, including the kernel and unified rehearsal (47228644325). RC15 revision a29a816b1faec0b6c1a254d5cd641dd7ee39ef8a passed the source, offline and synthetic integration workflows and completed the dedicated full-projection and abstract contract test step (47229203595). Its unified release rehearsal was still in progress at authoring. Neither status is transferred to a new revision automatically.

## General conditional fiber enumeration

The Cartesian gridListing enumerates the outputs of a two-argument map over two finite lists. Four abstract statements prove exact membership, duplicate-free enumeration under pair injectivity, product length, and exact listing of a covered predicate.

The fiberProductExact theorem generalizes the construction beyond graphs. For an additive map A on an exponent-two additive domain P, assume:
- P is closed under addition and A preserves addition on P.
- Adding the same X value twice cancels; the codomain has a left zero and self-cancellation.
- An explicit representative map lift is supplied on the image of A, with lift(y) in P and A(lift(y))=y.
- Exact duplicate-free image and kernel listings are supplied.

The pair decoder sends (y,k) to k+lift(y). Applying A recovers y; cancellation recovers k. Every x in P has the preimage pair (A(x), x+lift(A(x))). Thus the generated listing of P is exact and duplicate-free. fiberProductCount proves the length of this constructed listing equals image-list length times kernel-list length.

These general conditional statements do not construct the representative map or image/kernel bases for arbitrary linear maps. They do not establish a general finite-set cardinality uniqueness theorem, vector-space dimension or arbitrary-map rank-nullity. They require explicit witnesses and are not a theorem about physical systems.

## Fixed coordinate and Euler proofs

For each of the two existing synthetic graph projections, gridListing separately decodes the Cartesian product of the rank-coordinate bitVectors r and kernel-coordinate bitVectors k using the existing RC14 pair existence, uniqueness and shape certificates. A new ExactListing proposition covers all length-m vectors. Its list length equals the lengths of the RC15 image and kernel listings multiplied, via symbolic length identities. The generic fiber theorem is tested separately on the Boolean identity map; these fixed coordinate proofs use gridExact directly, not a claimed instantiation of every fiberProductExact hypothesis.

The seventh abstract audited proposition, eulerCountBalance, proves n+k=m+h from n=r+h and m=r+k by reassociation and commutation of natural number addition. Two fixed instances use the prior rank count identities. This is a conditional count balance, not a general Euler–Poincare or homology dimension theorem. The earlier signed Euler count identities remain required.

## Evaluation and replay

Two additional developer regressions check exact Cartesian coordinate coverage without duplicates on empty, path and multicycle graphs, and actual Lean replay of Boolean identity fiber exactness, product count and signed-Euler-related natural count balance. Existing tree and multichord formal fixtures request the new concrete propositions. No independent reviewer or held-out external evaluation is claimed.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

RC16 (0.2.0-rc.16) requires 179 named formal_graph propositions plus six scoped REMETHEON propositions, 185 total. Seven new abstract and six new concrete statements are audited for zero transitive axioms. Existing resource limits, exact theorem inventory and fresh unified replay remain mandatory. New current-head kernel results are unconfirmed at authoring.

Release disposition HOLD; scientific status UNASSURED; authorization NONE. General dimension theory, independent review, authenticated toolchain provenance, formal typed graph extraction and physical scientific validation remain outstanding.
