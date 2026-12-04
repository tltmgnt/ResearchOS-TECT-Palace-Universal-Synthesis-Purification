# Phase XXXIV — Constructive finite subset-sum bases

RC16 revision e82241b1f3db69a13df889e560ab69a5d8f661ba passed all four PR workflows, including unified kernel replay (47230090249). RC17 revision 1f4c990914a0cdcb63f8ae9a185a460bc3b4bab8 passed its full-projection and tree/multichord formal tests but the reversedBitListing control failed the zero-axiom audit with propext and Quot.sound (47230735964). Predecessor correction bb25a02144d9640c3775818a2dc4a580fc255107 explicitly eliminates the impossible successor length equality; inherited here, with success unconfirmed.

## Formal basis contract

basisValues lists all subset sums, starting with zero and appending translates by successive generators. BasisAddLaws explicitly supplies left zero, associativity, commutativity and exponent-two cancellation. Thirteen new abstract audited propositions cover closure, independent extension, coverage, finite basis existence and uniqueness of basis length using powers of two.

The existence proof assumes an exact finite listing of a predicate, finite membership decisions, zero membership and closure under addition. It processes the input from tail to head, extending only by elements outside the current span. The disjointness proof uses cancellation and span closure. The result is constructive existence in Prop, not an extracted executable. Dimension uniqueness compares the lengths of two exact subset-sum listings of the same predicate and uses injectivity of powers of two.

For each fixed synthetic graph, two new audited statements show that any exact XOR subset-sum basis of the image or kernel predicate has the previously established dimension (image 17 or 14, kernel 1). These are conditional uniqueness statements, not instantiations of all the existence hypotheses for those operators.

A separate deterministic Python elimination selects original independent boundary and fundamental-cycle columns, with width and column count bounded by 32. It retains the selected indices and checks the counts against the existing witnesses. This software is not formally refined to the Lean existence theorem.

## Tests and release

Two new developer tests compare the greedy span against exhaustive subset-sum span enumeration on all 1024 labeled simple five-vertex graphs, and exercise actual Lean Boolean basis existence, dimension uniqueness and false power-equality rejection. Prior tree and multichord fixtures request the new dimension statements. These are not independent evaluation.

RC18 (0.2.0-rc.18) expects 207 formal_graph propositions and six scoped REMETHEON propositions (213 total). Actual current-head kernel execution, zero transitive axioms, exact inventory and fresh unified replay are required. General unconditional rank-nullity, Euler-Poincare, arbitrary-matrix image/kernel listing and representative construction, verified typed graph extraction, authenticated toolchain provenance and independent review remain outstanding. Release disposition HOLD; scientific status UNASSURED; authorization NONE. No physical scientific performance is established.
