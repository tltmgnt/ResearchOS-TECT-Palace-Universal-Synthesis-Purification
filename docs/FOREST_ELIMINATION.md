# Phase XX — Forest elimination contract and release acceptance

The Phase XIX candidate a47c8a8ad3437d92db1276cc29205bc1e367e83d passed all eight push and pull-request workflow runs. The kernel run 47217441708 completed the full-projection formulas, abstract contract checks, unified release replay and artifact upload. This establishes the previous twelve named scoped theorem checks, not a general graph theorem.

## New theorem family

For an arbitrary edge index type E and a finite list of edges, parity is the recursive Boolean XOR of chain coefficients. A Schedule is an inductively defined finite elimination witness: start from a seed list, and at each step add an edge whose other row entries are all in the previously known list. Each row must describe a valid parity equation for the cycle predicate.

Four new Lean theorems are included in the mandatory exact-name, zero-transitive-axiom acceptance inventory:

- parityZero: a list of zero coefficients has zero parity.
- scheduleZero: by induction on the schedule, zero seeds and valid parity equations imply that every eliminated edge has zero coefficient.
- forestZeroFromSchedule: when seeds are chord coordinates and the schedule covers all edges, a cycle with zero chord coordinates vanishes on every edge.
- reconstructFromSchedule: compose the derived forest-zero property with the existing abstract cycle reconstruction theorem.

This replaces the opaque forest-zero hypothesis in the new reconstruction theorem with constructive schedule, coverage and equation hypotheses. The proof is independent of graph size and chord count at the abstract level. The software has not formally proved that every spanning forest admits a valid schedule, that arbitrary graph incidence yields the row relation, or that the Python witness generator refines the abstract theorem. The concrete kernel generator still supports only the bounded one-cycle projections from Phase XIX. The theorem does not establish H0, semantic fidelity or physical capabilities.

## Replay and acceptance

The unified release label advances to 0.2.0-rc.4. Use the existing formal_graph and mathematical_release commands with a reviewed Lean 4.14.0 executable. Ten named propositions are now expected in the formal_graph report, plus the existing six REMETHEON scoped proofs. The exact graph/source binding and zero-axiom check remain required. No new theorem may be credited before real kernel CI passes. One additional developer regression test verifies the inventory; actual proof checks are performed in the dedicated kernel CI.

## Independent review baseline

Keep the tested RC3 commit above unchanged as a reference candidate. Review RC4 only after its own complete CI passes. An independent reviewer should reproduce the exact source and compiler, check the statement hypotheses and schedule proof, compare concrete incidence formulas with the source graph, exercise independently authored graph cases and invalid witnesses, inspect licensing and resource bounds, and retain original evidence outside project custody. Report reviewer identity and independence through an external process; repository hashes are not independent attestations.

Release disposition HOLD, scientific status UNASSURED, operational authorization NONE. No publication, merge, independent review or scientific validation is implied.
