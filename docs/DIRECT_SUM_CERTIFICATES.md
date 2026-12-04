# Phase XXVIII — Direct-sum coordinate certificates

Corrected Phase XXVI revision 45aa244d5a59130ccd7249dbabefab3b9538f1c6 passed all four pull-request workflow categories, including kernel run 47224224140. Phase XXVII revision 2004ce803a8e287e4080b52187206daf9d3fb904 also passed all four pull-request workflow categories, including kernel run 47224277182. Both kernel runs completed actual proof checks, unified release replay and artifact upload. RC11 thus has 90 audited release propositions at its exact revision. Duplicate push kernel runs were still in progress when checked. The bounded recursion-depth adjustment resolved the previously reported elaboration failure; zero transitive axioms remain mandatory.

## Explicit coordinate basis

For a checked graph with m edges, r forest edges and k chords, m = r + k. Retain the Phase XXV boundary A, forest boundary columns B, forest coordinates C and selector S. Construct K (m by k) from the fundamental cycle edge-index lists, and Q (k by m) from the corresponding chord selector rows. Define the square matrices

    T = [S K]
    U = [C; Q]

with T decoding rank and cycle coordinates, U encoding them. The new checker requires TU = UT = I_m and AT = [B 0]. These identities are standard mathematical certificates for independent spanning columns of T and a basis of ker(A) given by K, since B has a left inverse. They give an explicit coordinate system rather than relying on a rank count alone.

Lean checks six named concrete propositions for each of the two fixed projections: cycle columns derived from the supplied cycle lists, decode and encode block definitions, both inverse matrix products and boundary block form (including equality to the retained block matrix). Three abstract conditional theorems splitPairUnique, splitPairExistsUnique and splitPairKernel prove uniqueness of decoded coordinate pairs, existence plus uniqueness with a round-trip hypothesis, and a zero-boundary characterization using an injective image map and a block action hypothesis.

The abstract pair theorems are not yet instantiated from the concrete matrix identities as a general vector-space isomorphism; a general matrix multiplication-to-action composition theorem, formal dimension and general rank-nullity remain outstanding. RC11 separately proves its prior split-map action equalities on all fixed-length Boolean vectors. This phase does not prove a general Euler-Poincare theorem or formal refinement of Python graph extraction. All graph data are synthetic research-assurance software fixtures.

Expected fixed dimensions: full projection m=18, r=17, k=1; evidence projection m=15, r=14, k=1. Bounds remain 32 vertices and 32 edges for these generated matrix witnesses. The primary cycle proof generator remains scoped to its fixed one-cycle projections.

## Evaluation and replay

Two additional developer regression tests check the matrix witness construction on all 1024 labeled simple five-vertex graphs and enumerate every input vector on selected small empty, path and multicycle graphs, checking the inverse actions and zero-boundary coordinate condition. The existing tree and multichord kernel fixtures include the new matrix identities. These are not independent external evaluation.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

RC12 (0.2.0-rc.12) includes 99 formal_graph named propositions plus six upstream REMETHEON scoped propositions (105 total). The direct-sum witness data and digest are retained in the unified replay report. Actual current-head kernel success is required before crediting the new statements.

Independent mathematical and software review, authenticated toolchain provenance, general formal dimension theory and physical scientific validation remain outstanding. Release disposition HOLD; scientific status UNASSURED; operational authorization NONE.
