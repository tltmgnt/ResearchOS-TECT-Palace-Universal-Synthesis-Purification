# Phase XXXVII — Matrix-specific basis existence and rank-nullity

## Verification baseline and remediation

RC17 remains the last fully confirmed release (196 audited names). RC18 revision c22f4bee00199de762c21514f73214d755892893 has successful source, offline and synthetic integration checks; its kernel workflows are still running at authoring. RC19 revision 5c67d2dae75baeb053a5693a3bbb5bcc606f3e7d failed the kernel checks because the recursive deduplication equation was not definitionally exposed before the change tactic (PR run 47270219008). The corrected RC19 revision e3cce43315d96b0f2002a5a75d77a8c0445345e8 and RC20 revision 488490526eaaaba5bce8955d25f883374b9b7ae3 explicitly unfold that equation before reducing the decision match. Their source, offline and integration checks passed; kernel verification remains unconfirmed. Both corrections are inherited here. The strict zero-transitive-axiom policy is unchanged.

## Restricted additive basis construction

The existing arbitrary-matrix rank-nullity theorem requires exact subset-sum bases of the image and kernel. This phase implements the missing existence propositions. RestrictedBasisLaws expresses zero membership, closure, left identity, associativity, commutativity and cancellation on a predicate, rather than incorrectly assuming that zero-padded Boolean lists of unequal lengths form an additive group.

The restrictedBasisStep proposition preserves duplicate-free subset sums, predicate membership and span closure when adding a new generator outside the current span. restrictedBasisCover processes an exact finite enumeration with explicit decidable equality, maintaining those invariants and coverage. restrictedBasisExists then provides an exact subset-sum basis of the predicate.

For arbitrary finite Boolean matrix actions and input length m, fixed-length XOR and matrix zero-output lemmas discharge these restricted laws for image and kernel predicates. Existing exact generated listings discharge the finiteness assumptions. matrixImageBasisExists and matrixKernelBasisExists target existence without externally supplied bases or representatives. matrixRankNullityExists combines them with the previous exact-basis rank-nullity theorem:

    exists bs cs, exact_image_basis(bs) and exact_kernel_basis(cs)
        and m = length(bs) + length(cs)

The basis definition is an exact, duplicate-free subset-sum listing. The theorem is unconditional in this encoded finite Boolean matrix setting, not a general Mathlib dimension theorem or an extracted efficient basis algorithm. It covers ragged matrices by the existing zero-padding action convention and fixed input width. The existential proof is in Prop; exhaustive finite listing remains exponential and the separate Python elimination has not been formally refined.

## Fixed synthetic graph instances

Two additional named propositions instantiate the general existential statement for the complete and evidence-only graph boundaries, combining the existing fixed basis dimension certificates with the new existence theorem. Their dimension targets are respectively 18 = 17 + 1 and 15 = 14 + 1. Neither graph represents experimentally validated physical behavior.

## Acceptance and replay

Fourteen new abstract and two fixed-projection statements enter the strict named theorem inventory. A new developer Lean regression requests arbitrary, ragged, empty and noninjective matrix controls. RC21 (0.2.0-rc.21) expects 254 formal_graph names plus six scoped REMETHEON names, 260 total. Current-revision Lean execution, zero transitive axioms, and fresh unified replay are required. The candidate's results are unconfirmed at authoring.

General vector-space-library dimension refinement, efficient executable basis generation, general graph extraction and chain-complex homology/Euler-Poincare, authenticated provenance and independent evaluation remain open. Release disposition HOLD; scientific status UNASSURED; authorization NONE. This is a synthetic research-assurance software implementation, not evidence of physical scientific performance.
