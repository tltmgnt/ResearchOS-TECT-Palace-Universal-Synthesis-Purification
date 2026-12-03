# Phase III: canonical TECT semantic interoperability

The bridge imports only a replay-verified synthetic Palace bundle into the actual canonical ResearchOS TECT v0.1.0 controller. The canonical source is pinned to commit f0a0f42d09b532ae797e0497d8e089f21f7cb2cd and core.py is checked against the release SHA-256 before execution. No live research records, physical protocols or operational decisions are supported.

## Explicit semantic mapping

| Palace v1 | Canonical TECT v0.1 | Boundary |
| --- | --- | --- |
| Claim ID and statement | Namespaced candidate, then UNVERIFIED | Confidence zero, empty assurance scope |
| Record bytes | SHA-256 provenance reference | Not proof of authorship |
| Evidence declaration | UNCERTAIN metadata envelope in a validation-kind record | No passing validation; zero weight, quality, reliability and independence |
| Declared contradiction | Unresolved synthetic challenge | No independent test or demonstrated attack |
| Source group | Declared correlation group | Not authenticated independence |

The metadata envelope preserves the original verdict, gate and original artifact digest; its own digest is separate. It does not copy the original raw artifact into the canonical controller. Fixed snapshot timestamps are synthetic bridge bookkeeping, not measured observation dates. No evidence is promoted to PASS, no challenge is resolved automatically, and no claim is promoted to SUPPORTED or higher. Canonical operation PASS means the record operation succeeded, not the scientific evidence passed.

## Local use

Obtain an authorized local checkout of the public ResearchOs repository at the pinned commit and inspect the source before running. From Palace:

    python -m palace demo runs/demo
    python -m tect_bridge run --bundle runs/demo --core /path/to/ResearchOs --output runs/tect
    python -m tect_bridge verify --bundle runs/demo --core /path/to/ResearchOs --output runs/tect

The output contains scenario.json, ledger.json, report.json and manifest.json. Verification regenerates the canonical controller outputs from the original Palace bundle and compares exact bytes. Both the original bundle and the pinned core must remain available. The bridge uses the standard-library-only core.py module, not other ResearchOS packages. CI sets PALACE_CANONICAL_CORE to the pinned checkout for integration tests; tests skip if that environment variable is absent.

## Remaining limits

This is a one-directional adapter for Palace synthetic record metadata. Upstream federation reports are not automatically translated into domain claims; their domain semantics require separate review. Full dependency locking, actual upstream eight-repository execution, independent research evaluation and physical scientific validation remain outstanding. No authenticity, operational authorization or DARPA affiliation is established.
