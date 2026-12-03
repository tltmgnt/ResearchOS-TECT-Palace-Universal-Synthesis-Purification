# Phase XIII — REMETHEON mathematical assurance bridge

The bridge calls the existing finite graph certificate generator at REMETHEON-AI commit eec518c3842d8a45faf859582ef0e90500900704. Five exact Git blob identities are verified before copying the selected files to a temporary isolated Python import tree. The rest of REMETHEON, theorem memory, repair executors, biological or physical models and live services are not imported. This is not a hostile-code sandbox: use a reviewed disposable environment with no secrets. REMETHEON's consolidated release remains HOLD; no endorsement of its complete system is implied.

## Mathematical scope

The input is a replay-verified synthetic Palace bundle. The adapter derives the evidence-only simple undirected projection using the Phase XII node and edge semantics. Independent Python F2 incidence rank checks H0 = V - rank and H1 = E - rank, against the Palace graph invariants. The rank check is bounded to 2048 vertices and 4096 edges.

The upstream generator supports at most seven vertices, eight edges and four independent cycles per case, with at most twelve cases. A component that fits is passed intact; an oversized component is reduced to its induced 2-core if that fits. Excluded vertex identities and omitted components are explicitly recorded. Neither a subgraph certificate nor Python rank agreement is a full-graph kernel certificate. No filled faces, persistent homology, causal semantics or molecular topology are asserted.

For the original synthetic demo, expected regression values are 17 vertices, 15 edges, rank 14, H0=3 and H1=1 in the full evidence projection. The three bounded cases cover twelve vertices, omitting five leaf vertices in the oversized component. These are regression expectations until CI executes.

## Run

Prepare the reviewed pinned REMETHEON checkout and a new output directory:

    python -m palace demo runs/demo
    python -m remetheon_bridge run --bundle runs/demo --remetheon /path/to/REMETHEON-AI --output runs/remetheon
    python -m remetheon_bridge verify --bundle runs/demo --remetheon /path/to/REMETHEON-AI --output runs/remetheon

The default calls the upstream Python preflight, with incidence checks, exhaustive bounded cycle enumeration and proof-source generation. Its formal status is NOT_RUN; it must not be called a kernel certificate. CI exercises this mode on Python 3.11–3.13.

Optional: add --lean /path/to/lean to both run and verify, using a trusted Lean 4.14.0 executable, and choose a separate new run directory. This requests actual upstream kernel replay with zero transitive axioms for the exact selected finite cycle-space propositions; H0 is checked in Python, not by these Lean theorems. The certificate source is retained if successful. A missing or wrong kernel blocks this mode. If no cases are supported, status remains NO_SUPPORTED_CASES and no certificate is produced. No kernel run is confirmed at authoring.

The report, manifest-input.json, upstream-report.json, optional certificate.lean and manifest.json are rebuilt byte-for-byte by verify. The mapping records the exact scoped graph vertices. No theorem memory admission, governed repair planning, automatic upstream domain claim translation, or formalization-fidelity verification is implemented yet. Independent mathematical and scientific evaluation remain external. Scientific status is UNASSURED; authorization NONE.
