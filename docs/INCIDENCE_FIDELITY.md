# Phase XXII — Endpoint incidence fidelity

The Phase XXI candidate da1f8ea1c797d7c53b4731df1ae2d08bc8a8497d passed all eight push and pull-request workflows, including the actual kernel and unified RC5 replay (run 47218975873). The previous release inventory of 21 named propositions is checked at that revision.

## Endpoint-based formal specification

The Lean contract now constructs each incidence row directly from an ordered list of indexed undirected endpoint pairs. For a vertex v, incidenceAt enumerates edge indices whose first or second endpoint equals v. endpointBoundary separately folds XOR over the chain coefficients selected by those same endpoint comparisons. These definitions concern loop-free simple graph projections; input validity is checked by the existing Python witness checker.

Five new abstract theorem checks:

- incidenceParity: parity of the generated incidence list equals the recursive endpoint boundary.
- paritySwapHead: swapping the first two entries preserves parity.
- parityPromoteAt: bringing a selected pivot forward via adjacent swaps preserves parity (for any position, the operation preserves parity).
- cycleFromEndpoints: zero endpoint boundaries on the listed vertices imply zero parity on the derived pivot-ordered rows.
- endpointsFromCycle: the converse, for the same listed vertices.

The generated instance includes an ordered vertex/pivot-position list with every indexed vertex, including isolated vertices. In each of the two fixed projections Lean must check definitional equality of the supplied schedule rows with rowsFor applied to the exact encoded endpoint list and vertex/pivot list. It must then compose that equality and cycleFromEndpoints with the previous explicit schedule proof to derive zero on all indexed edges from zero chord seeds and zero endpoint boundaries. Four additional instance theorems are audited. The abstract equivalence is about the listed vertices; completeness of the vertex inventory and valid endpoints is still a Python contract.

## Evaluation and replay

Two new developer tests check missing incidence rejection and actual Lean acceptance of a correct row and rejection of a false row that omits an incident edge. The existing exhaustive 1024 five-vertex graph test now checks endpoint order completeness, and the tree and multi-chord Lean fixture tests also exercise the endpoint contract. These fixtures are not an independent evaluation.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

The RC6 unified rehearsal requires fresh endpoint proof replay and retains the input endpoint/order digest, schedule data, proof source and zero-axiom inventory. The expected release inventory is 24 formal_graph propositions plus six REMETHEON propositions. New results require actual current-revision CI confirmation.

## Boundaries

This reduces trust in Python incidence row construction for the two encoded fixed projections. The kernel checks the numeric endpoints actually supplied, not the original typed evidence graph or its JSON serialization. General acyclicity-to-schedule existence, formal refinement of Python graph extraction, H0 kernel certification, independent mathematical assessment and physical scientific validation remain outstanding. The earlier cycle reconstruction generator is still limited to the two fixed one-cycle projections. No scientific capability or operational authorization follows. Release disposition HOLD, scientific status UNASSURED, authorization NONE.
