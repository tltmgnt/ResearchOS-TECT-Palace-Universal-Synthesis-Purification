# Phase XXI — Concrete elimination schedule refinement

Phase XX initially failed the exact axiom-inventory acceptance check for scheduleZero (run 47218091306). The proof was corrected to eliminate list membership using direct constructors, rather than the imported membership equivalence. The corrected revision 68325cc330cb0c1a3678f26b753af5bc7e6ff311 passed all four push workflow categories, including actual Lean verification (run 47218549960). The strict zero-transitive-axiom gate was not relaxed.

## Formal bridge from graph witness to elimination proof

Phase XXI defines explicit KnownList inclusion witnesses, an incidenceRow relation for a finite list of parity equations, and cycleOnRows for chains satisfying those equations.

Three additional abstract theorems are in the exact-name axiom audit:

- knownListMember: an explicit inclusion witness implies membership inclusion.
- scheduleStepFromList: the prior schedule, inclusion of every other row entry in the known list, and a valid row construct the next schedule.
- coveredZeroOnRows: zero seeds and zero parity on all supplied rows imply zero coefficients on all covered edges.

The Python generator takes a checked spanning-forest certificate. It enumerates the complete incidence row for every indexed vertex, uses nonforest edges as seeds and chooses deterministic leaf pivots. It checks that every other edge in a pivot row is already known and that every edge is eventually covered. Only the order of entries in a vertex row changes. The generated Lean source contains explicit list-membership proofs for each row and dependency, a chain of Schedule constructors, and a final edge coverage witness. No external solver or admitted proof is used.

Two additional concrete covered-zero statements bind the finite schedules for the fixed complete and evidence-only projections. Their schedule rows, seeds, steps, completed list and hashes are retained in the replay report. The two concrete cycle reconstruction/expansion pairs from Phase XIX remain mandatory.

This is a proof-producing witness interface, not a verified Python generator. The Lean theorem checks the encoded row list; the faithful translation of graph endpoints into rows remains a Python responsibility. We do not prove every acyclic graph admits a leaf schedule, nor a general spanning-forest theorem or formal H0 certification.

## Evaluation

The new tests check exact incidence rows and schedule coverage across all 1024 simple labeled five-vertex graphs, reject missing membership witnesses and request actual kernel checks of two additional software-only fixtures (a tree and a four-vertex complete graph with three chords). The exhaustive schedule suite is developer-authored, not independent external evaluation. The release-specific cycle reconstruction generator still supports only the bounded one-cycle projections; the extra tree/multichord checks concern schedules only.

## Reproduce

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

Use a reviewed Lean 4.14.0 installation. The unified mathematical_release label advances to 0.2.0-rc.5 and requires the complete schedule artifact replay. Expected main inventory: fifteen named formal_graph propositions plus the existing six REMETHEON scoped propositions. The two additional test-fixture propositions are not counted in the release inventory. A new CI pass is required before crediting any new proof.

Independent review should compare emitted incidence rows to graph endpoints, inspect the chosen pivots, confirm the theorem hypotheses and exact compiler identity, and retain original evidence outside project custody. Compiler provenance, independent evaluation, general schedule existence, Python refinement, scientific validation and release approval remain outstanding. Release disposition HOLD, scientific status UNASSURED, authorization NONE.
