# Phase XXXVIII — Kernel stabilization and efficient matrix certificates

## Verified baseline and remediation

RC18 revision c22f4bee00199de762c21514f73214d755892893 has passed all eight recorded push and PR workflows, including scoped Lean kernel execution (47270207006 and 47270211730). This confirms 213 named release checks. RC19 revision e3cce43315d96b0f2002a5a75d77a8c0445345e8 and RC20 revision 488490526eaaaba5bce8955d25f883374b9b7ae3 failed kernel verification because the deduplication proof could not eliminate its let-bound dependent match. Factor the insertion into a separate nonrecursive insertUnique definition; unfold both definitions before case elimination. The correction is committed to RC19 bdb3300ebdcbeab156e830574122321b37ee94dd, RC20 227a54dd71e26c585eb4fefb2c143b0586eec42f and RC21 8a7e1d08e47b84db49a65d165dbc0b64dc8fa38c; RC22 inherits it. Current-head kernel acceptance is not assumed.

## Polynomial-size matrix certificates

matrix_certificates.py accepts rectangular Boolean matrices with explicit input width and at most 128 rows or columns, including zero-dimensional cases. The producer uses bitset column elimination, tracking coefficients and original independent columns. Dependent columns yield kernel relations. Independent columns are row-reduced with an augmented identity to obtain a left inverse. The checker uses scalar GF(2) multiplication, not the producer's elimination, and validates dimensions, selected/free partition, original column selection, section and reader, block layout and eight matrix identities.

Let A be n by m, B be n by r (selected columns), C be r by m (coordinates), L be r by n (left inverse), S be m by r (section), K be m by k (kernel columns), Q be k by m (kernel reader), T=[S K], U=[C; Q], k=m-r. The checker verifies BC=A, LB=I_r, CS=I_r, AK=0, QK=I_k, TU=UT=I_m, and AT=[B 0]. Matrix storage is polynomial (quadratic in the maximum dimension), elimination and scalar checking use polynomially many Boolean operations (cubic upper bound for bounded square dimension; Python integer costs are not unit cost). No exponential listing is needed for this producer/checker.

Four new Lean propositions transfer supplied row-composition identities to actions, inverse actions, unique split coordinates, and image-coordinate injectivity. The independent elimination certificate is generated for each existing fixed synthetic graph projection and checked against the previous graph-specific rank. Six concrete row-composition identities and two action theorems per projection are added to actual Lean replay. This is certificate validation, not a formal proof of the Python producer or a formal complexity bound. The earlier exhaustive abstract existence construction remains in the proof source and is not executed at large dimensions.

## Tests and acceptance

Developer tests cover every Boolean matrix in the listed shapes (0x0, 0x3, 3x0, 1x3, 3x1, 2x3, 3x2, 3x3), compare image and kernel spans to exhaustive small-vector enumeration, reject tampering and malformed shapes, and exercise a 64x96 case without enumeration. Existing fixed full/evidence, tree and multichord fixtures request new Lean proof instances. The release inventory increases by four abstract and sixteen concrete named propositions. RC22 (0.2.0-rc.22) expects 274 formal_graph and six REMETHEON names (280 total). All current-head tests, actual Lean 4.14.0 zero-transitive-axiom audit and unified release replay must pass before credit. This is not independent validation.

## Open obligations

Efficient elimination algorithm refinement and unconditional correctness of its implementation, formal complexity analysis, conventional dimension-library correspondence and general chain-complex homology remain unproved. Current mathematical-release disposition HOLD; scientific status UNASSURED; authorization NONE. These synthetic research evidence matrices do not establish physical material or protein behavior.
