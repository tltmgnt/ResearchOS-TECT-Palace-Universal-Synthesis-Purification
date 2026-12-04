# ResearchOS / TECT Palace

Independent research-assurance software for three research themes: Crystal Palace, Protein Palace, and dissimilar material interfaces. The goal is to unify evidence and reproducibility infrastructure, not the underlying physical mechanisms.

This repository is an independent software prototype. It is not a DARPA performer, award, endorsed system, physical synthesis or purification platform, or source of laboratory procedures. All demonstration records are fictional.

## Quick start

Python 3.11+; no runtime dependencies, API keys, lab equipment, or external services.

```sh
python -m palace demo runs/demo
python -m palace verify runs/demo
python -m unittest discover -s tests -v
```

Open `runs/demo/report.html` in a browser. The report is static and offline. A separate optional federation runner uses documented synthetic upstream examples; see [integration guide](docs/INTEGRATION.md).

The prototype records evidence bytes, declared provenance, claims and review blockers. A successful software replay does not constitute scientific validation, independent replication, or authorization. Every scientific claim remains UNASSURED.

## Research themes

| Theme | Evidence scope |
| --- | --- |
| Crystal Palace | Characterization, spatial uniformity, composition and reproducibility records |
| Protein Palace | Declared purity, recovery and cross-feedstock evidence records |
| Dissimilar interfaces | Characterization of transition zones and independent performance evidence |

No live instrument control, target discovery, experiment optimization, growth recipes, purification protocols, or physical deployment is included.

## Intake and federation

- [Evidence record schema and replay](docs/RECORDS.md)
- [Eight upstream synthetic workflow adapters](docs/INTEGRATION.md)
- [Local tests](tests/test_palace.py)
- [GitHub Actions](../../actions)

CI is configured for Python 3.11–3.13. A configured workflow is not a passing result. Upstream federation requires separately prepared and reviewed checkouts and virtual environments.

## Canonical TECT interoperability

See [Phase III bridge](docs/TECT_BRIDGE.md) for the pinned canonical controller, synthetic metadata mapping, deterministic replay and explicit scientific blockers.

## Persistent research workbench

[Phase IV workbench](docs/WORKBENCH.md) stores versioned synthetic bundles and declared review history in SQLite, supports replay export, and generates an offline expandable dashboard.

## Reproducibility benchmark

[Phase V benchmark](docs/BENCHMARK.md) compares three software-integrity methods on nine fixed synthetic fixtures with deterministic reports and explicit authenticity limitations.

## Unified release rehearsal

[Phase VI release candidate](docs/RELEASE.md) runs the synthetic core, canonical replay, local workbench, export and benchmark in one command. CI retains synthetic run artifacts. The optional upstream federation and independent scientific assessment remain separate.

## Release hardening

[Phase VII hardening](docs/HARDENING.md) adds a pinned dependency metadata audit, matched external software observation scoring, and optional separately retained manifest digest verification.

## Acceptance and integration consolidation

[Phase VIII acceptance ledger](docs/ACCEPTANCE.md) defines measurable software and independent evaluation gates, introduces a CI audit of all eight pinned upstream checkouts, and supports optional evidence-byte binding for external software observations.

## Synthetic software integration

[Phase IX integration](docs/SYNTHETIC_INTEGRATION.md) configures CI for eight fixed synthetic software examples in separate platform-specific runtime environments. Execution success must be confirmed by actual workflow results; this does not provide scientific validation.

## Evidence topology

[Phase XII evidence topology](docs/EVIDENCE_TOPOLOGY.md) derives typed claim, evidence, provenance and review graphs from verified synthetic bundles or workbench history. It reports graph invariants, missing gates and repeated evidence relationships without inferring scientific validity or reviewer independence.

## REMETHEON mathematical assurance bridge

[Phase XIII](docs/REMETHEON_BRIDGE.md) cross-checks the synthetic evidence projection with finite F2 incidence rank and invokes the exact pinned REMETHEON bounded graph verifier. Default CI runs Python preflight only; optional Lean kernel replay is separately scoped.

## Mathematical evidence memory

[Phase XIV](docs/PROOF_MEMORY.md) stores content-addressed scoped REMETHEON bridge artifacts, requires fresh replay before use, tracks proof obligations and supports local quarantine. This is not the general REMETHEON theorem-memory API.

## Scoped Lean kernel verification

[Phase XV](docs/KERNEL_CERTIFICATION.md) adds dedicated actual Lean 4.14.0 CI, exact finite theorem inventory and manifest binding, a false-proposition negative control, and kernel-mode memory replay. The workflow must succeed before claiming a checked scoped certificate; full-graph and scientific validation remain separate.

## Governed software gap planning

[Phase XVI](docs/GOVERNED_GAP_PLANNING.md) invokes the pinned TopoRepair advisory planner for four fixed software verification scenarios, checks reachability and ordering independently, and generates replayable manual-review checklists. No repair execution or scientific acceptance is provided.

## Unified mathematical assurance release

[Phase XVII](docs/MATHEMATICAL_RELEASE.md) adds a consolidated synthetic release rehearsal (0.2.0-rc.1 candidate label) requiring fresh scoped Lean kernel replay, graph and history replay, mathematical memory and all four software advisory plans. Upstream federation remains a separate CI workflow; release disposition HOLD and scientific status UNASSURED.

## Complete projected graph witnesses

[Phase XVIII](docs/GRAPH_WITNESSES.md) adds spanning-forest and fundamental-cycle witnesses for complete synthetic graph projections, an exhaustive five-vertex developer test oracle and integration into mathematical release rehearsal 0.2.0-rc.2. These Python checks are distinct from bounded Lean certificates; independent evaluation remains outstanding.

## Formal graph contracts

[Phase XIX](docs/FORMAL_GRAPH_CONTRACTS.md) adds conditional cycle-reconstruction algebra and actual Lean replay of complete fixed synthetic one-cycle projection formulas to RC3. General graph formal refinement, independent evaluation and scientific validation remain outstanding.

## Forest elimination contract

[Phase XX](docs/FOREST_ELIMINATION.md) derives the forest-zero property from a finite elimination schedule, zero chord seeds, valid parity equations and coverage, and composes it with cycle reconstruction in RC4. The unconditional spanning-forest theorem and formal refinement of the Python graph implementation remain open.

## Concrete schedule refinement

[Phase XXI](docs/SCHEDULE_REFINEMENT.md) emits explicit Lean incidence-row membership, elimination steps and edge coverage witnesses for the fixed synthetic projections. RC5 retains schedule data and hashes and adds exhaustive small-graph software schedule evaluation. A general spanning-forest existence theorem and verified Python translation remain open.

## Endpoint incidence fidelity

[Phase XXII](docs/INCIDENCE_FIDELITY.md) adds Lean endpoint-derived incidence, parity-preserving pivot order, bidirectional cycle correspondence and concrete row-equality/covered-zero proofs in RC6. Numeric endpoint binding is checked; typed graph extraction and serialization remain outside the formal refinement boundary.

## Formal connectivity certification

[Phase XXIII](docs/CONNECTIVITY_CERTIFICATION.md) adds explicit root-path and edge-label agreement witnesses, exact reachability partition theorems and distinct-label counts for the fixed synthetic projections in RC7. General H0 homology identification and verified typed graph extraction remain open.

## Homology word presentation

[Phase XXIV](docs/HOMOLOGY_PRESENTATION.md) adds a relation-level H0 identification, component root alphabet and concrete signed Euler count proofs in RC8. These are not a general vector-space dimension theorem or scientific validation.

## Boundary rank certificates

[Phase XXV](docs/BOUNDARY_RANK_CERTIFICATES.md) adds finite Boolean boundary split-factorization matrices, one-sided inverse identities and signed homology count checks to RC9. The general matrix-to-linear-map rank and homology dimension theorems remain open.

## Finite-field linear map contracts

[Phase XXVI](docs/LINEAR_MAP_CONTRACTS.md) adds Boolean matrix action additivity, split-factor action identities on arbitrary supported basis words and conditional kernel splitting lemmas in RC10. General finite-dimensional rank-nullity and Euler–Poincare formalization remain open.

## Constructive finite-vector completeness

[Phase XXVII](docs/VECTOR_COMPLETENESS.md) adds a constructive Boolean vector encoder and full-vector split-map identities in RC11. Corrected RC10 and new RC11 kernel results require confirmation; general dimension theory and independent evaluation remain open.

## Direct-sum coordinate certificates

[Phase XXVIII](docs/DIRECT_SUM_CERTIFICATES.md) adds explicit forest-cycle change-of-basis matrices, inverse and boundary block identities, and conditional unique-coordinate-pair theorems to RC12. The corrected RC10 and RC11 baselines passed their pull-request kernel workflows. General rank-nullity formalization and independent evaluation remain open.

## Matrix composition and coordinate actions

[Phase XXIX](docs/MATRIX_COMPOSITION.md) adds general row-combination composition, recursive identity action and concrete inverse-action and boundary-block proofs for the fixed synthetic projections in RC13. General column/row product equivalence, dimension theory and independent review remain outstanding.

## Constructive kernel and image coordinates

[Phase XXX](docs/KERNEL_IMAGE_COORDINATES.md) adds exact-length splitting, zero-padded block action and unique kernel/image coordinate certificates for the fixed synthetic boundary operators in RC14. General cardinality, dimension and arbitrary-map rank-nullity theorems remain open.

## Finite cardinality certificates

[Phase XXXI](docs/FINITE_CARDINALITY.md) adds constructive duplicate-free Boolean-vector listings, exact kernel/image listing proofs and concrete cardinality-product certificates in RC15. The corrected RC14 control and RC15 kernel/release execution require confirmation; general dimension and arbitrary-map rank-nullity remain open.

## Conditional fiber cardinality

[Phase XXXII](docs/FIBER_CARDINALITY.md) adds a general conditional exact additive fiber listing, Cartesian coordinate product certificates and Euler count balance in RC16. Corrected RC14 passed its complete PR workflows; RC15 dedicated kernel tests passed, with unified replay unconfirmed at authoring. Unconditional rank-nullity, general homology dimension, and independent review remain open.

## Constructive cardinality invariance

[Phase XXXIII](docs/CARDINALITY_INVARIANCE.md) adds exact-listing count invariance, enumeration-independent conditional fiber cardinality and fixed graph count certificates in RC17. General constructive basis existence and unconditional rank-nullity remain open.

## Constructive finite subset-sum bases

[Phase XXXIV](docs/CONSTRUCTIVE_BASIS.md) adds conditional constructive finite basis existence, exact subset-sum dimension uniqueness, fixed projection dimension certificates and a separate bounded software elimination routine in RC18. RC17's failed axiom control is corrected but unconfirmed; general arbitrary-matrix rank-nullity and independent evaluation remain open.

## Arbitrary Boolean matrix witness generation

[Phase XXXV](docs/MATRIX_WITNESS_GENERATION.md) adds constructive exact image/kernel enumeration and deterministic preimage representatives for arbitrary finite Boolean matrix actions, with symbolic fixed-graph count certificates in RC19. RC18's failed basis proof is corrected but unconfirmed; general rank-nullity and independent validation remain open.

## General finite Boolean matrix cardinality

[Phase XXXVI](docs/GENERAL_MATRIX_CARDINALITY.md) adds arbitrary finite Boolean matrix cardinality product and rank-nullity for supplied exact subset-sum bases in RC20. Prior RC18 and RC19 kernel failures have targeted corrections; acceptance requires fresh CI. General matrix basis existence, efficient refinement and independent validation remain open.

## Matrix-specific basis existence

[Phase XXXVII](docs/MATRIX_BASIS_EXISTENCE.md) implements restricted additive basis existence for arbitrary finite Boolean matrix actions and existential rank-nullity in RC21. Current-head kernel acceptance and inherited RC19/RC20 corrections require confirmation. Conventional dimension theory, efficient algorithm refinement and independent validation remain open.

## Efficient matrix certificates

[Phase XXXVIII](docs/EFFICIENT_MATRIX_CERTIFICATES.md) adds a bounded polynomial-size GF(2) elimination producer and independent algebraic checker, with concrete Lean proof instances for both fixed evidence graph projections in RC22. RC18 is verified; inherited kernel fixes and RC22 require fresh acceptance. The producer is not formally refined and independent scientific validation remains open.

## Finite chain-pair certificates

[Phase XXXIX](docs/CHAIN_COMPLEX_CERTIFICATES.md) adds reversible row-operation traces, finite F2 chain-pair class-coordinate certificates and scoped Lean class-equivalence and representative contracts in RC23. New kernel acceptance is required; RC18 remains the last confirmed baseline. Full elimination refinement and general chain-complex homology remain open.

## Finite homology dimensions and Euler–Poincare

[Phase XL](docs/FINITE_EULER_POINCARE.md) adds bounded multidegree chain certificates, conditional homology dimension proofs and general finite rank-balance telescoping, with four fixed synthetic complex instances in RC24. RC20 passed its push workflows; current RC24 kernel acceptance is required. The replay timeout correction does not change the zero-axiom policy. General quotient-space theory, algorithm refinement and independent scientific validation remain open.

## Homology maps and finite persistence ranks

[Phase XLI](docs/HOMOLOGY_MAPS.md) adds explicit commuting chain maps, conditional class-coordinate transport, and deterministic finite persistence rank replay in RC25. RC21 passed all eight workflows; current RC25 acceptance is mandatory. General quotient-space and barcode classification theorems, algorithm refinement and independent scientific validation remain open.

## Persistence interval rank reconstruction

[Phase XLII](docs/PERSISTENCE_INTERVALS.md) adds finite forward persistence interval multiplicity reconstruction, independent rank-coverage checking and formal rectangular rank-grid identities in RC26. RC21 remains the confirmed baseline at authoring; corrected RC23–RC25 and RC26 require fresh kernel acceptance. Rank-equivalent interval summaries do not certify interval-module basis isomorphisms or physical behavior.
