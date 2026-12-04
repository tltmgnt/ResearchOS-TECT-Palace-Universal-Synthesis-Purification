# Phase XXXVII — fixed-length Boolean vector bases (RC21)

RC21 (0.2.0-rc.21) extends the proposed RC20 finite fiber-cardinality and executable subset-sum basis construction. The inherited RC20 kernel checks were still queued when this branch was created. All results below are proposed formal declarations until the actual Lean 4.14.0 kernel and release replay accept the current revision.

## Fixed-length carrier

Associativity and commutativity hold for the existing zero-padded XOR action on lists. Cancellation and the identity with the length-n zero vector require equal lengths. Rather than changing the representation to a dependent vector type, the new proofs explicitly restrict all generators and their subset sums to the length-n carrier. This preserves the original executable functions and their semantics.

The proposed declarations establish fixed-length subset-sum closure, length preservation, disjointness of a span and its translation by a fresh generator, and exactness of the tail-first greedy basis under a zero-containing, XOR-closed, fixed-length predicate with an exact finite listing.

## Matrix specialization

For every input width m and finite Boolean matrix row list A, including ragged and empty matrices, the image and kernel predicates have exact finite listings by the RC19 construction. The zero vector maps to zero, both predicates are XOR-closed, and each has a fixed carrier length. The new proofs discharge these hypotheses for the existing matrixImageBasis and matrixKernelBasis functions.

matrixImageBasisExact and matrixKernelBasisExact propose exact duplicate-free subset-sum enumerations. matrixConstructiveRankNullity then derives

    m = (matrixImageBasis m A).length + (matrixKernelBasis m A).length

without supplying external basis hypotheses. This is a finite Boolean matrix theorem in the project's exact subset-sum basis representation, not a bridge to a general-purpose vector-space library or arbitrary fields. The old broad general_rank_nullity_kernel_checked and general_basis_existence_kernel_checked flags remain false; new narrower flags identify this proposed scope.

## Verification and remaining limitations

Fourteen new audited abstract names bring the configured inventory to 247 local names plus six scoped REMETHEON names (253 total). Eight additional actual-Lean controls exercise general statements, ragged and empty matrices, zero domain width and small concrete basis lengths. All declarations must elaborate, pass the kernel, and report no transitive axioms. No exponential basis enumeration is requested for the large fixed graph certificates. The executable construction remains exponential; polynomial Gaussian elimination and formal refinement of the Python implementation are outstanding.

Release disposition HOLD, scientific status UNASSURED, authorization NONE. No independent review, physical validation, publication or merge is claimed.
