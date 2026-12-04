# Phase XXIX — Matrix composition and direct-sum action certificates

RC11 revision 2004ce803a8e287e4080b52187206daf9d3fb904 is the last fully confirmed predecessor at authoring: all four pull-request workflow categories passed, including kernel run 47224277182. RC12 revision 973d402efc32cd37d89619f93cb823c2c7a23a92 passed source, offline and integration checks, but its kernel verification was still in progress at authoring (47225062178). No new proof is credited on the basis of source changes alone.

## General composition

The existing matrixProduct constructs a product by computing column-indexed dot products. This phase introduces composeRows, a row-combination product, and proves its action law for arbitrary finite Boolean lists, including rectangular, ragged and empty inputs under zero-padding semantics:

    matrixApply (composeRows width A B) x =
      matrixApply A (matrixApply B x)

The proof uses dot symmetry, left additivity, zero-row annihilation and induction over coefficient lists and matrix rows. recursiveIdentity is defined inductively; its action on every vector of matching length is the identity. The remaining abstract statements prove padded-row action, matrix output length and injectivity under a length-restricted inverse.

Nine new abstract propositions are audited. General equality between the two matrix-product implementations has not been proved; the new fixed-instance certificates check that equality for the exact matrix pairs used below.

## Fixed direct-sum action

For each of the two synthetic projections, retain T (decode), U (encode), A (boundary) and [B 0] (boundary block). Eight new named propositions per projection check:

- Both row-combination inverse products against recursive identity and the existing column-indexed product.
- The row-combination boundary product against the retained block matrix and the existing product.
- Both inverse action laws for every Boolean vector of length m.
- Boundary block action for arbitrary Boolean lists.
- Injectivity of the encoder on length-m lists.
- Both output shapes equal m.

Together with the previously established XOR additivity, the inverse actions target an additive coordinate isomorphism on the fixed length-m Boolean vector domain. These are not a general vector-space dimension theorem. The separate block-coordinate identification with kernel and image remains to be formally connected to a dimension or cardinality theorem; no general rank-nullity or Euler-Poincare proof is claimed.

The fixed dimensions remain m=18, r=17, k=1 and m=15, r=14, k=1. The input numeric graphs are synthetic software evidence graphs, not physical models.

## Tests and replay

A new actual-kernel regression includes rectangular and ragged composition, empty composition and an identity matrix control. Existing tree and multichord fixtures request the new fixed-instance proofs. The release audit expects 124 formal_graph propositions and six scoped REMETHEON propositions (130 total); helper lemmas and extra fixture controls are outside that inventory.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

RC13 requires fresh kernel replay and zero transitive axioms on all audited names. Existing finite size, local heartbeat and recursion limits and subprocess deadlines remain in force. Actual current-revision results are unconfirmed at authoring.

Independent mathematical and software evaluation, authenticated provenance, formal graph extraction, general homology dimension theory and physical scientific validation remain outstanding. Release disposition HOLD; scientific status UNASSURED; authorization NONE.
