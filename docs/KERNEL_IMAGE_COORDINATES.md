# Phase XXX — Constructive kernel and image coordinates

RC12 revision 973d402efc32cd37d89619f93cb823c2c7a23a92 passed all four pull-request workflow categories and all four original push categories, including actual kernel and unified release replay (47225062178 and 47225055732). RC13 revision f0740a5c317c8e4a979aa481b2e9d94c5581367e passed source, offline and synthetic integration checks. Its dedicated kernel job completed the actual full-projection and abstract contract test step in both push and pull-request runs (47226009253 and 47226019232); the unified rehearsal step was still running at authoring. Thus RC13's named proofs have passed their dedicated test, but full RC13 release acceptance is not yet confirmed.

## General list and block lemmas

Five new audited Lean propositions establish:

- appendLengthReverse: the length of a concatenation equals the sum of lengths.
- splitAtLength: every list of length k+r splits constructively into lists of lengths r and k.
- appendSplitUnique: equality of concatenations with equal first-block lengths implies equality of both blocks.
- dotPaddedBlock: a row padded by zeros on the right acts only on the matching first vector block.
- matrixBlockAction: the corresponding statement for a matrix with an explicit UniformWidth witness.

## Fixed-projection identification

Keep the RC12 decode matrix T and encode matrix U, the boundary A and its forest basis B. RC13 proves the exact inverse actions of T and U on the fixed length-m vector domains, together with the boundary block action.

Let D(a,b) = T(a ++ b), with length(a)=r and length(b)=k, m=r+k. Each of the two fixed synthetic projections now contributes seven audited statements:

- A(D(a,b)) = B(a), by a checked uniform-width witness and zero-padded block action.
- B is injective on length-r Boolean vectors, by its previously checked left inverse.
- A(D(a,b)) is zero exactly when a is the length-r zero vector.
- Two supported coordinate pairs decoding to the same vector have equal first and second blocks.
- Every length-m vector has a supported coordinate pair.
- Membership in the image of A on length-m inputs is equivalent to existence of a unique length-r coordinate vector a with B(a)=y.
- Membership in the kernel of A on length-m inputs is equivalent to existence of a unique length-k coordinate vector b with D(0,b)=x.

The last two are explicit set-level coordinate bijection certificates for the fixed graph operators, not just numerical rank checks. Together with the preceding additive action and integer count theorems, they support the fixed finite rank-nullity interpretation. No general vector-space dimension theorem, cardinality theorem in Lean, or rank-nullity theorem for arbitrary linear maps is claimed. The graph extraction and numeric shape validation remain Python responsibilities. General graph homology quotient and Euler–Poincare formalization remain open.

Expected counts: complete projection m=18, r=17, k=1; evidence projection m=15, r=14, k=1. Existing bounds and zero-transitive-axiom acceptance policy remain mandatory.

## Evaluation and replay

Two new developer tests cover complete enumeration of kernel/image coordinates and their cardinality product on selected small empty, path and multicycle graphs, and actual Lean controls for exact-length splitting and zero-padded block action. Tree and multichord formal fixtures also request the new concrete statements. These are developer tests, not independent evaluation.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

RC14 (0.2.0-rc.14) requires 143 formal_graph propositions and six scoped REMETHEON propositions (149 total). Helper and control theorems are outside the release count. Fresh current-head kernel execution and unified replay must pass before the new propositions are credited.

Release disposition HOLD; scientific status UNASSURED; authorization NONE. Independent mathematical and software review, authenticated compiler provenance, general dimension theory, formal extraction and physical scientific validation remain outstanding.
