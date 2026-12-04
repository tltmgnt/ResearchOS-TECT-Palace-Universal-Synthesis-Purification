# Phase XXXIX — Reversible elimination witnesses and finite chain-pair certificates

## Baseline and remediation

RC18 (c22f4bee00199de762c21514f73214d755892893) remains the last confirmed release baseline, with 213 audited names and all eight recorded workflows passing. The RC19 revision bdb3300ebdcbeab156e830574122321b37ee94dd failed its PR kernel workflow 47271427259 during recursive deduplication proof elaboration. The correction separates insertion membership and distinctness into standalone proofs before list induction. RC21 revision 8a7e1d08e47b84db49a65d165dbc0b64dc8fa38c and RC22 revision 3a54fb0d2374d17f10ad24b65f55c5bfe4010e80 had kernel failures due to a transitive propext dependency in powerTwoAdd (runs 47271438563 and 47271850707). Replace multiplication associativity-based power arithmetic with explicit distributivity induction and doubling. The corrected predecessor revisions are RC19 790859deba33320a41779d6bd6c54c1d9904cfc4, RC20 a45bf3acc38983996552f7c046417bb65b80bb38, RC21 039747a0e3ca4afbae19a529410c3b80604134c7, and RC22 dccc57d4aa0eebcb0b2f1cf5af337028bd7b7c8e. RC23 inherits these changes. Kernel acceptance is not presumed.

## Reversible row elimination

For a finite rectangular Boolean matrix A, the new row_trace producer generates reduced row form R, pivot columns, elementary swaps and row XOR operations, transformation T and inverse V. The checker replays each operation in forward and reverse order, validates the pivot conditions, checks TA=R, VR=A, TV=VT=I and compares the row rank with the existing independently produced column certificate on each chain pair. The new Lean certifiedRowKernel contract establishes preservation of the zero set for supplied inverse row transformation identities; three concrete fixture instances are audited. This is a trace-level certificate correspondence, not full source-level formal refinement of either Python elimination implementation, nor a formal complexity proof.

## Chain-pair certificate

Let A:C_k -> C_(k-1) have n rows and m columns and D:C_(k+1) -> C_k have m rows and p columns, over F2. All dimensions are explicit and bounded by 128. Reject AD != 0 before constructing certificates. First split A to obtain kernel coordinates. Express D in those coordinates and split that matrix to find an independent boundary span. Extend its image basis by unit vectors to a full basis of the kernel-coordinate space. The remaining basis vectors represent homology classes. Set h=m-rank(A)-rank(D) (the boundary rank is computed in kernel coordinates).

Construct J (m by h) for representatives, Q (h by m) for class coordinates, L (p by m) for lifting boundaries, and G (m by n) for the noncycle component. The algebraic checker validates:

    AD = 0
    AJ = 0
    QD = 0
    QJ = I_h
    DL + JQ + GA = I_m

All arithmetic is in F2. For a cycle x, the last identity yields x = D L x + J Q x. For cycles x,y, Qx=Qy iff x+y is in the image of D. Every class coordinate v has a cycle representative Jv and QJv=v. Hence these conditional class-coordinate contracts characterize the quotient for a supplied valid certificate, without needing to materialize exponential finite lists or a quotient type in Lean.

The certificate producer and checker use polynomial-size matrices; the bounded Python implementation is not a formally extracted algorithm. The class-coordinate theorem is conditional on checked identities and explicit dimensions. It does not assert a general chain-complex theorem across arbitrary degrees, general Euler–Poincare, functoriality or a connection to experimental topology.

## Fixtures and acceptance

Three fixed synthetic chain pairs are audited: an unfilled triangle (cycle dimension 1, boundary dimension 0, h=1), a filled triangle (cycle dimension 1, boundary dimension 1, h=0), and the empty pair (h=0). They use abstract Boolean matrices, not material or protein structures. Four new regression methods compare all 256 pairs of 2-by-2 Boolean matrices (58 satisfy AD=0) against exhaustive small-vector class equivalence, test both triangle fixtures and the empty pair, reject tampering, and cover degenerate rectangular dimensions.

Ten abstract Lean statements plus eleven concrete statements per chain fixture enter the release inventory. RC23 (0.2.0-rc.23) configures 317 formal_graph names and six scoped REMETHEON names (323 total). Actual Lean 4.14.0 execution, zero transitive axioms, exact named inventory and unified replay are mandatory. New results are unconfirmed at authoring.

Release HOLD; scientific status UNASSURED; authorization NONE. Independent evaluation, general homology formalization, executable refinement and physical validation remain outstanding.
