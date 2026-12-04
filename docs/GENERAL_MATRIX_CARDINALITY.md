# Phase XXXVI — General finite Boolean matrix cardinality and rank-nullity

## Remediation and baseline
Corrected RC17 remains the last fully confirmed baseline (196 audited release names, push kernel run 47231699791). RC18 corrected revision ac8effef2a776630606049175825be50bd087574 failed its badDimensionRejected control due to propext and Quot.sound; the abstract basis proofs compiled. The control now uses explicit successor injectivity (predecessor revision c22f4bee00199de762c21514f73214d755892893). RC19 revision 1042c6836fadc83d11836e77d783e72b8b07935a failed both kernel workflows (47232642799, 47232651236) because uniqueValues proofs did not expose their decision match. The deduplication correction explicitly exposes that match (5c67d2dae75baeb053a5693a3bbb5bcc606f3e7d). Both corrections are inherited. Acceptance remains unconfirmed until fresh CI succeeds; zero transitive axioms remain mandatory.

## General theorem
For any finite Boolean row list A and input length m, matrixApply defines an F2-linear action under the existing zero-padding convention. XOR on all ragged lists does not have unrestricted cancellation; therefore the new restrictedFiberProductExact theorem requires cancellation only within the supported domain, and codomain zero/cancellation only on the image. Equal-length XOR closure and cancellation, self-XOR and output shape discharge these hypotheses. The RC19 generated image and kernel listings and first-preimage representative supply all remaining witnesses. No external listing, representative or graph-specific assumption is required.

matrixFiberListing proves that the Cartesian decoding (y,k) -> k XOR representative(y) is an exact duplicate-free listing of length-m vectors. matrixCardinalityProduct compares this listing to bitVectors m. matrixPowerCardinality states

    2^m = length(matrixImageListing m A) * length(matrixKernelListing m A)

for arbitrary m and A, including empty and ragged matrices with the stated semantics. This is the general finite cardinality theorem for the encoded action.

matrixBasisRankNullity further proves m = length(bs) + length(cs) for any supplied exact subset-sum bases of the matrix image and kernel, via enumeration-independent cardinality, powers of two and power injectivity. This is a general dimension identity conditional on exact basis witnesses. Constructive existence for the matrix predicates themselves, refinement to a conventional vector-space dimension library and efficient elimination remain open. The executable enumeration is exponential; proof replay is intended to use symbolic laws, not materialize large lists.

## Acceptance
Ten abstract and four fixed-projection propositions are added to the audited inventory. The new actual Lean regression requests rectangular, ragged, zero-dimensional, cancellation and conditional basis-dimension controls. RC20 (0.2.0-rc.20) requires 238 formal_graph and six REMETHEON propositions, 244 in total. Current-revision kernel execution and unified replay must succeed before any new proposition receives credit. Developer tests are not independent evaluation.

Formal typed extraction, general graph homology and Euler–Poincare, authenticated provenance and independent review remain outstanding. The software concerns synthetic research evidence graphs only; no physical scientific capability is established. Release disposition HOLD; scientific status UNASSURED; authorization NONE.
