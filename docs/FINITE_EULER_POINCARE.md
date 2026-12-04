# Phase XL — Finite homology dimensions and Euler–Poincare

## Verification baseline

Corrected RC19 790859deba33320a41779d6bd6c54c1d9904cfc4 and RC20 a45bf3acc38983996552f7c046417bb65b80bb38 each passed all four push workflows (kernel runs 47272178938 and 47272185272). RC20 is the latest confirmed push baseline at authoring, with 244 named release checks. RC21 verification remains incomplete. RC22 dccc57d4aa0eebcb0b2f1cf5af337028bd7b7c8e failed PR kernel run 47272206097 after the full projection subprocess exceeded 120 seconds; this log reports a timeout, not an axiom or proof rejection. RC22 b55130c3bb4d51fb70015dbe269617ebdad38208 and RC23 5fc211588c94846d338a86e8a9a2e288aeebac64 now use a bounded 300-second full projection replay limit; RC24 inherits it. No change to strict theorem inventory, warning rejection or zero-transitive-axiom requirements. No assurance of timing or new kernel acceptance.

## Finite complex certificates

complex_certificates.py accepts a nonempty sequence of chain-space dimensions (at most 16 degrees, 128 per degree and 256 total dimension), and rectangular Boolean boundary matrices with explicit widths. It validates every adjacent composition, constructs chain-pair certificates at each degree, and verifies the outgoing/incoming boundary ranks agree across adjacent certificates. Endpoints have zero outgoing bottom rank and zero incoming top rank.

The checker derives, rather than trusts, the rank and Betti summaries. For each degree k it checks

    dim C_k = rank d_k + rank d_(k+1) + beta_k

and checks both alternating sums. The finite Python certificate producer/checker remains polynomial-size, bounded, and not formally refined to the Lean implementation.

## Formal dimension and Euler contracts

certifiedCycleListing constructs an exact enumeration of the cycle predicate using the Cartesian product of the incoming boundary image and all h-bit homology coordinates, where h is the certificate's class coordinate dimension. The decoding is b XOR Jv. It uses the RC23 class-coordinate split, boundary annihilation, representative and zero-composition laws to prove injection and coverage.

certifiedCycleCount obtains |ker A| = |im D| * 2^h without external enumeration assumptions. certifiedHomologyDimension combines this with the matrix cardinality product and exact image cardinality rank witnesses |im A|=2^r, |im D|=2^s to prove m=r+(s+h). These are conditional theorems about supplied valid certificate identities and shape/rank hypotheses, not a proof of the Python producer for all inputs.

RankBalanced is an inductive finite dimension-chain predicate. rankBalancedEuler proves its alternating-sum balance with an explicit endpoint-rank term, and finiteEulerPoincare specializes to zero endpoints. The formal natural-number cross-sum equality E(dim)+O(beta)=O(dim)+E(beta) is equivalent to equality of signed alternating sums over integers. It does not assume fixed length or degree count. This arithmetic theorem is general for finite rank-balanced sequences, not a general formalized category of chain complexes or an unconditional homology-dimension theorem.

## Fixtures and evaluation

Four synthetic complexes: circle (dimensions 3,3; Betti 1,1; Euler 0), disk (3,3,1; 1,0,0; Euler 1), double-face abstract complex (3,3,2; 1,0,1; Euler 2), and empty (0; 0; Euler 0). The nine degree-local dimension statements use actual generated chain certificate identities and exact finite image count reductions; four Euler statements follow from the abstract telescoping theorem. Six abstract and thirteen concrete named checks are added. Four new regression methods cover these fixtures, all 256 pairs of 2-by-2 Boolean matrices (58 valid chains), endpoint degeneracies, dimension bounds and tampered summaries. These are developer tests, not independent evaluation.

RC24 (0.2.0-rc.24) configures 336 formal_graph names and six REMETHEON names (342 total). All current-head actual Lean execution, zero-transitive-axiom audit and unified replay remain mandatory. New results are unconfirmed at authoring. General quotient-space formalization, proof of certificate existence for all chains, source-level algorithm refinement, authenticated provenance and independent physical validation remain open.

Release HOLD; scientific status UNASSURED; authorization NONE. This is abstract finite algebra for synthetic research evidence, not experimentally established materials or protein topology.
