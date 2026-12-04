# Phase XXXI — Finite cardinality certificates

RC13 revision f0740a5c317c8e4a979aa481b2e9d94c5581367e passed all original push and pull-request workflows, including unified replay (47226019232). RC14 revision 2d52a74f387b25dc85c4a33c695572e9a2317c95 passed source, offline and integration workflows. Its actual full-projection kernel/replay test and tree/multichord test passed, but the overall kernel job failed in the separate paddedBlockControl (47227061890). Lean could not infer the concrete UniformWidth type. Revision b2806f6fa97029f49117ff884eb1f5adefe8627b explicitly supplies the matrix and width in that control; this fix is inherited here. Corrected RC14 kernel and unified acceptance are unconfirmed at authoring. No acceptance policy has been weakened.

## General exact finite listings

bitVectors enumerates Boolean lists of length n by prefixing false and true to each length-(n-1) vector, with the singleton empty list as the zero-dimensional case. DistinctList expresses absence of duplicate elements using constructive list membership, and ExactListing requires both exact membership in a specified predicate and absence of duplicates.

Thirteen additional audited abstract propositions establish map preimages, append membership and disjointness, injective preservation of distinctness, exact membership of bitVectors, its distinctness, preservation of list length under mapping, concatenation length, bitVectorsCount (length equals 2^n), the combined exact listing, and transport of exact listings along a predicate-restricted injective map with a coverage equivalence. These are general finite-list statements, not a formalization of arbitrary finite vector-space dimension.

## Fixed graph cardinalities

For each fixed synthetic graph, use the prior RC14 unique kernel/image coordinate certificates. The image enumeration is the map B applied to bitVectors r. The kernel enumeration maps bitVectors k through D(0,b), where D is the RC14 decoder. Each has an ExactListing theorem whose predicate is respectively existence of a length-m preimage under A, or length-m input with zero boundary. Distinctness follows from the prior injectivity and unique-coordinate proofs.

For each projection five additional named propositions check image and kernel exactness, both counts and the product identity. The length theorems use symbolic list-length and power-of-two identities, not normalization of all vectors in the large fixed domains. The retained report includes integer counts, dimensions and a hash of that record. Expected targets:

| Projection | Domain | Image | Kernel |
| --- | ---: | ---: | ---: |
| Full | 262144 | 131072 | 2 |
| Evidence | 32768 | 16384 | 2 |

The concrete product is length(bitVectors m) = length(image listing) * length(kernel listing). This is a finite cardinality form of rank-nullity for the two encoded operators when checked, not a general arbitrary-map rank-nullity or Euler-Poincare theorem. General quotient and vector-space dimension formalization and refinement of typed graph extraction remain open.

## Evaluation and replay

Two developer tests compare counts against exhaustive span enumeration for all 64 simple labeled four-vertex graphs and exercise actual Lean empty, two-coordinate exact listing and ten-coordinate symbolic count controls. Existing tree and multichord kernel fixtures include the new instance statements. These are not independent evaluation.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

RC15 (0.2.0-rc.15) requires 166 named formal_graph propositions plus six scoped REMETHEON propositions, 172 total. New theorem execution and unified replay require current-head CI confirmation; source additions alone do not establish a checked theorem. The 32-vertex/edge bound and existing compiler resource limits remain unchanged.

Release disposition HOLD; scientific status UNASSURED; authorization NONE. Independent review, authenticated provenance, general dimension theory, formal graph extraction and physical scientific validation remain outstanding.
