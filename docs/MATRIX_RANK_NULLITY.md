# Phase XXXVI — finite Boolean matrix cardinality and constructive basis refinement

RC20 (0.2.0-rc.20) extends RC19's generated exact image/kernel listings and deterministic representatives. The current-head Lean 4.14.0 kernel and unified replay must succeed before accepting the proposed formal claims. No proof result is inferred from source presence.

## Matrix cardinality

For arbitrary finite Boolean matrix rows A, including ragged rows, and input width m, the existing matrix action is evaluated with zero-padding semantics. The proposed fixed-length XOR lemmas establish closure in length, right cancellation for equal-length lists, and self-addition to zero. Unrestricted cancellation on padded lists is not assumed.

The proposed matrixFiberListingExact proves exact distinct enumeration of the domain from the image/kernel grid via (y,k) ↦ k XOR representative(y). Matrix additivity and the established representative spec prove injectivity and coverage. matrixFiberCardinality derives 2^m = |image| |kernel|. matrixAnyListingCardinality transfers this equality to arbitrary exact listings of the same predicates, without assuming matrix rank or basis existence.

## Basis lengths and executable construction

matrixBasisRankNullity derives m = |image basis| + |kernel basis| **conditional on** each subset-sum list being an exact, duplicate-free listing of the corresponding predicate. It uses the prior subset-sum count and injectivity of powers of two. This is not an unconditional vector-space dimension theorem.

greedyBasis executes tail-first finite enumeration and span-membership decisions. greedyBasisCover and greedyBasisExact propose correctness under the existing global BasisAddLaws, exact finite listing, zero inclusion and closure hypotheses. matrixImageBasis and matrixKernelBasis instantiate the executable function on raw Boolean lists. The generic global laws do not hold for all raw padded lists (cancellation requires equal lengths). General correctness of these two matrix basis functions therefore remains open; the small controls do not discharge this gap. The exponential finite enumeration is not an efficient elimination implementation or formal refinement of Python.

## Verification

Nine additional abstract names are included in the audited inventory: 233 formal_graph names and six scoped upstream REMETHEON names (239 total). The added actual Lean regression requests eight controls, including noninjective, ragged, zero domain and empty codomain actions and computed small bases. The large fixed graph replay uses theorem declarations and does not execute exponential new matrix basis enumerations. All declarations and controls require actual Lean verification and no transitive axioms. Release disposition HOLD, scientific status UNASSURED and authorization NONE remain unchanged. No external scientific review or publication.
