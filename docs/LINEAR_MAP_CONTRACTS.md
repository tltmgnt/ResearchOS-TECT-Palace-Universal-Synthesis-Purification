# Phase XXVI — Finite-field linear map contracts and split decomposition

Phase XXV initially failed Lean parsing because a theorem parameter used the reserved word section (run 47221990870). Renaming that parameter to rightInv at revision 67b82e9f20087ca85732191b851b0d2c0ee347fc corrected the syntax without changing the theorem or zero-axiom policy. All four push workflow categories have a successful run at that revision, including kernel run 47222376726.

## Abstract contracts

Boolean vectors are represented by finite lists. Addition is coordinatewise XOR with zero padding; dot products truncate at the shorter list (equivalent to zero padding for the scalar result). At a fixed length this is the ordinary F2 coordinate action. matrixApply maps dot products over the rows of an explicit matrix.

Seven new audited abstract theorems:

- dotAdd: a Boolean dot product distributes over vector XOR.
- matrixApplyAdd: a matrix action preserves XOR.
- composeApplyAdd: composition of two matrix actions preserves XOR.
- basisAgreementAt: an explicit finite agreement witness gives equality on each included unit vector.
- mapsAgreeOnWords: additive maps agreeing on zero and the supplied unit vectors agree on every finite word formed from those vectors by XOR.
- splitKernel: under the map-level factorization A = BC, left inverse LB = I and zero preservation of B, the kernel of A equals the kernel of C.
- splitDecompose: for an additive C with right inverse S and the stated cancellation laws, x + S(C(x)) lies in the zero fiber and x is recovered by adding S(C(x)) again.

The last two are conditional map-level results. They do not establish finite-dimensional rank-nullity by themselves.

## Fixed projection certificates

The generator retains the Phase XXV matrix equality proofs and additionally emits three audited action-level propositions for each of the two fixed synthetic graph projections. Each proposition quantifies over arbitrary finite coordinate words restricted to the corresponding index list:

    A(x) = B(C(x))
    L(B(y)) = y
    C(S(y)) = y

Each uses explicit unit-vector equalities checked by Lean, the zero-vector equality, and the proved additive agreement theorem. Repeated indices are allowed and cancel over F2. This separately validates the map identities for the encoded word domain instead of inferring them solely from Python matrix multiplication. The generator does not prove in Lean that every fixed-length Boolean list is represented by a word, nor the general composition theorem for arbitrary matrix products. Matrix dimensions and typed graph extraction are still checked in Python.

For the fixed graph fixtures the prior expected boundary ranks remain 17 and 14. The corresponding previously established component and chord counts are unchanged. A formal vector-space dimension, quotient identification, rank-nullity and Euler–Poincare theorem remains outstanding. The split decomposition is a step toward, not a proof of, those results.

## Evaluation and replay

Two new developer tests check all bit-vector assignments on an empty graph, a path and a four-vertex complete graph, and request actual Lean replay of zero-rank map identities and repeated-coordinate cancellation. Existing tree and multichord fixtures also exercise the new action proofs. This is not independent external evaluation.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

Use a reviewed Lean 4.14.0 toolchain. Unified rehearsal label 0.2.0-rc.10 requires 71 formal_graph audited propositions and six REMETHEON scoped propositions (77 total). Unit-vector helper theorems and test controls are not counted in this release inventory. Current-head CI must complete successfully before any new theorem checks are credited.

Release disposition HOLD, scientific status UNASSURED, operational authorization NONE. Independent review, authenticated toolchain provenance, general dimension formalization, formal Python refinement and physical scientific validation remain open.
