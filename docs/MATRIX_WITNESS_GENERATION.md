# Phase XXXV — Constructive arbitrary-matrix witness generation

RC16 remains the last fully confirmed release at authoring (185 audited names, PR kernel 47230090249). RC17's corrected revision bb25a02144d9640c3775818a2dc4a580fc255107 passed its dedicated kernel test step; unified replay remained in progress. RC18 revision a01ec221407e9d3084950447e8479043a6fcf463 failed kernel CI (47231924601, 47231918426) because the translated zero membership expression in basisCoverFinite did not expose the rewrite target. Correction ac8effef2a776630606049175825be50bd087574 explicitly changes the membership expression before rewriting. This correction is inherited; its acceptance is not assumed.

## Constructive finite search

The new Lean definitions implement finite membership decisions, duplicate removal, predicate filtering, and deterministic first-preimage search with explicit equality decisions. Vector equality is recursively constructed from Boolean equality. No classical choice or assumed representative function is used in these definitions.

Eleven abstract audited propositions prove preservation of membership under deduplication, distinctness, exact predicate filtering, distinctness of filtered lists, first-preimage correctness, generic exact generated image and kernel listings and representative correctness, plus three arbitrary Boolean matrix specializations.

For any finite Boolean matrix action A and input length m, enumerate bitVectors m. matrixImageListing maps A across this list and removes duplicates (retains last occurrences); matrixKernelListing filters inputs with zero output of length equal to the number of rows. matrixRepresentative returns the first input mapped to a requested output, or a zero input fallback when no such input exists. Its correctness theorem only applies to outputs in the image. The action uses the existing zero-padding semantics, including rectangular, ragged and empty matrices.

These are executable finite definitions, but exponential in input width and not intended to be run on the large fixed graphs during release replay. No arbitrary-matrix basis generation algorithm or efficient elimination refinement is proved here.

## Fixed projection binding

Six new fixed projection propositions use the previously checked exact-listing invariance and the general generated-listing theorems to transfer image and kernel cardinality to the new generated lists symbolically. Representative correctness is also instantiated for each projection. The counts remain 131072 and 2 for the full graph, 16384 and 2 for the evidence graph. These proofs are not intended to evaluate the exponential enumerations.

The construction discharges the finite listing and representative hypotheses of the earlier fiber theorem for Boolean matrix actions. Instantiating all remaining fixed-length additive and cancellation hypotheses in a general cardinality theorem, proving arbitrary-matrix dimension rank-nullity, and linking the constructive basis theorem to these predicates remain open.

## Evaluation and acceptance

One new actual Lean regression exercises a noninjective matrix, deterministic representatives, zero input dimension, empty output dimension, and a ragged action. Existing full, tree and multichord graph fixtures request the new statements. These are developer tests, not independent review.

RC19 (0.2.0-rc.19) configures 224 formal_graph audited statements plus six scoped REMETHEON statements (230 total). Fresh actual Lean 4.14.0 execution, zero transitive axioms, exact inventory and unified replay remain mandatory. Current-head verification is unconfirmed at authoring. No change to release disposition HOLD, scientific status UNASSURED or authorization NONE. General Euler-Poincare, formal extraction, authenticated provenance, independent evaluation and physical scientific validation remain outstanding.
