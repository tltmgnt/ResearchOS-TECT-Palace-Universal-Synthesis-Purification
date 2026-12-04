# Phase XXXIII — Constructive finite cardinality invariance

RC15 revision a29a816b1faec0b6c1a254d5cd641dd7ee39ef8a passed all four pull-request workflow categories, including actual kernel checks and unified rehearsal (47229203595). RC16 revision e82241b1f3db69a13df889e560ab69a5d8f661ba passed source, offline and integration checks. Its push kernel run 47230082014 completed the dedicated formal graph test step; unified rehearsal was still in progress at authoring. No predecessor result automatically certifies a new revision.

## General constructive cardinality

Five new audited abstract propositions extend the RC15 and RC16 listing contracts:

- distinctRemove: removing a witnessed member of a duplicate-free list yields a duplicate-free list of length one less whose membership is exactly the original membership excluding that member.
- distinctSameLength: two duplicate-free lists with equivalent membership have equal length, by induction and witnessed removal.
- exactListingCountInvariant: any two exact listings of the same predicate have equal length.
- finiteFiberCardinality: under the RC16 additive fiber hypotheses, and given arbitrary exact domain, image and kernel listings, domain length equals image length times kernel length. This compares the supplied domain listing to the constructed fiber listing.
- coordinateCountInvariant: any exact listing of a predicate with a supplied injective and covering length-n Boolean coordinate parametrization has length 2^n.

These results are constructive and do not assume decidable equality or classical choice for their abstract list types. The fiber statement still assumes explicit representatives, additive/cancellation laws and finite listings. The coordinate statement assumes the parametrization exists. Neither constructs a basis for an arbitrary linear map nor proves an unconditional dimension/rank-nullity theorem.

## Fixed projection certificates

For each of the two synthetic graph operators, three further audited statements quantify over arbitrary exact listings: domain count, image and kernel counts, and domain length equal to the product of image and kernel lengths. Exact predicate membership and no duplicates are mandatory; the actual order of enumeration is immaterial. The proofs reuse RC15 exact listings and RC16 product listing, with symbolic count transfer rather than materializing large enumerations.

Expected dimensions and counts remain unchanged: full domain 262144, image 131072, kernel 2; evidence domain 32768, image 16384, kernel 2. These are mathematical properties of encoded synthetic software graphs, not scientific performance.

## Evaluation and replay

A new actual Lean test checks a reversed one-bit exact enumeration, the count-invariance theorem, rejection of duplicate entries by DistinctList, and conditional Boolean-coordinate count transfer. Existing tree/multichord and full-projection fixtures include the new theorems. All tests are developer-authored.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

RC17 (0.2.0-rc.17) requires 190 named formal_graph propositions and six scoped REMETHEON propositions, 196 total. Eleven new named propositions are audited. Actual current-revision kernel execution, zero transitive axioms, and unified fresh replay remain mandatory. New results are unconfirmed at authoring.

General constructive basis existence, formal dimension theory, unconditional rank-nullity, verified typed graph extraction, independent mathematical review and physical scientific validation remain open. Release disposition HOLD; scientific status UNASSURED; authorization NONE.
