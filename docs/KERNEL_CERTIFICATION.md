# Phase XV — Scoped actual Lean kernel verification

Phase XIV's six push and pull-request workflow runs passed at commit 9ed8f92beef9e35fbc960449671b6923123881ce; see core run 47214167878. These were Python preflight and replay-memory checks, not kernel results.

Phase XV adds a separate CI job for real Lean 4.14.0 execution on Linux. It uses the pinned REMETHEON commit and selected source blobs documented in Phase XIII. It downloads the official version-specific Lean distribution, retains its observed SHA-256 and version string, and uses an absolute executable path. The archive digest is observed, not independently pinned or authenticated; runner, compiler and distribution trust remain external. The workflow does not use laboratory credentials or physical systems.

## Acceptance

1. The actual kernel compiles the selected finite Boolean cycle-space propositions.
2. The exact expected theorem names, theorem count, manifest digest, generated source digest, pinned Lean version and empty transitive axiom inventories must match.
3. A fixed positive Boolean control must compile and its false counterpart must be rejected by Lean. A rejected candidate does not refute a scientific claim.
4. A fresh bridge replay must match every retained output byte.
5. Kernel-mode evidence must be admitted to and freshly replayed from the mathematical evidence registry. Preflight records are separate and cannot substitute for kernel results.

The synthetic fixture has three bounded cases, so six theorem checks are expected: exact cycle-space and basis independence for each. These counts are expected, not measured until the workflow actually runs. H0 remains a Python connectivity/rank check; excluded vertices and the full graph are not kernel certified. The mathematical proof concerns the specified finite one-dimensional graph over F2, not physical phenomena or semantic fidelity.

## Local reproduction

With the reviewed pinned REMETHEON checkout and trusted Lean 4.14.0:

    python -m palace demo runs/demo
    python -m remetheon_bridge run --bundle runs/demo --remetheon /path/to/REMETHEON-AI --lean /path/to/lean --output runs/kernel
    python -m remetheon_bridge verify --bundle runs/demo --remetheon /path/to/REMETHEON-AI --lean /path/to/lean --output runs/kernel
    PALACE_REMETHEON=/path/to/REMETHEON-AI PALACE_LEAN=/path/to/lean python -m unittest discover -s tests -p test_kernel_certification.py -v

The dedicated CI also verifies persisted kernel-mode memory using separate CLI processes and retains the certificate source, reports, manifests, memory database and toolchain observations. Mocked contract tests exercise rejection logic only. All scientific statuses remain UNASSURED; operational authorization NONE. No full-graph theorem, independent validation, authenticated provenance, general theorem composition, physical modeling or experiment planning is established.
