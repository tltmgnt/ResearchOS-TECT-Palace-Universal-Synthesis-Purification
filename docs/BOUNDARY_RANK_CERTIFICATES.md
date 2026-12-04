# Phase XXV — Boundary rank certificates and finite homology count identities

Phase XXIV initially failed its distinct-root word control because the empty-edge membership elimination was not sufficiently typed (run 47221224340). The test now uses an explicitly typed empty-edge compatibility proof. Corrected revision 08267ba8047754a586d7c605f7dcfee9cec86fde passed all four push workflow categories, including the actual kernel and unified RC8 rehearsal (47221593481). The zero-transitive-axiom policy remains unchanged.

## Split factorization

For a checked simple undirected graph with n vertices, m edges and r spanning-forest edges, the generator constructs Boolean matrices over F2:

- A (n by m): endpoint boundary matrix.
- B (n by r): forest columns of A.
- C (r by m): coordinates of all boundary columns in B.
- L (r by n): a left inverse of B, using characteristic rows of cuts obtained by deleting one forest edge at a time.
- S (m by r): the coordinate inclusion selecting forest edges.

The software checker requires exact dimensions, Boolean entries, endpoint correspondence, forest column correspondence, A = BC, LB = I_r and CS = I_r. The split factorization is a mathematical certificate for rank r: B has independent columns and its image is exactly the image of A. The general splitFactorImage and splitFactorCoordinates Lean lemmas establish image equivalence and uniqueness under map-level factor and inverse hypotheses. Those abstract lemmas are not yet formally connected to matrix multiplication as linear maps.

For each fixed projection Lean separately checks the concrete boundary matrix against encoded endpoints, the three matrix identities using recursive Boolean dot products, and the two count identities n = r + component count and m = r + chord count. Ten concrete statements and two abstract conditional statements extend the audited inventory. The generated matrix identities give stronger evidence than counts alone; the general rank-nullity, vector-space dimension, homology quotient and Euler-Poincare theorems are not formalized.

Expected fixed values: full projection n=m=18, r=17, component count=1, chord count=1; evidence projection n=17, m=15, r=14, component count=3, chord count=1. The signed Euler identities from Phase XXIV remain required. Matrix certificates are bounded to 32 vertices and 32 edges. Zero-rank matrices use explicit dimensions. Numeric graph extraction and shape validation remain Python responsibilities.

## Evaluation

Three additional developer tests cover all 1024 labeled simple five-vertex graphs against an independent column-span enumeration algorithm, reject five types of altered witness matrices, and request actual Lean acceptance of a true matrix product and rejection of a false one. Existing tree and multi-chord kernel controls also exercise the split-factor certificates. This is developer testing, not independent review.

## Replay

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

The unified mathematical_release candidate label is 0.2.0-rc.9. The report includes all witness matrices, digest and replay bindings. Expected release audit: 58 formal_graph propositions plus six REMETHEON scoped propositions. Actual current-revision CI success is required; helper proofs and test fixture controls are outside the release inventory.

Independent acceptance, authenticated compiler provenance, formal graph extraction, general vector-space dimension proofs and physical scientific validation remain outstanding. Release disposition HOLD, scientific status UNASSURED, authorization NONE.
