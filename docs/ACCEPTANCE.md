# Phase VIII — Acceptance and integration consolidation

A perfect readiness rating is a target, not an earned result. Do not average synthetic test outcomes into a scientific readiness score.

## Software acceptance ledger

| Gate | Evidence required | Status at Phase VIII authoring |
| --- | --- | --- |
| Core regression and release replay | Successful CI for the exact candidate commit across Python 3.11–3.13 | Phase VII predecessor CI passed; Phase VIII pending |
| Source integration | All eight pinned checkouts and all ten fixture blobs checked by CI | New workflow configured; run pending |
| Package metadata | All eight pyproject blobs verified at pinned revisions | GitHub blob identities recorded; new checkout audit pending |
| Dependency reproducibility | Resolved platform-specific dependency closure, verified installation and recorded environment | Not established |
| Upstream execution | Reviewed synthetic workflows actually executed and verified in separate isolated environments | Not established |
| External evaluation | Independently authored held-out software cases, retained original observations, reviewer independence established outside the software | Not established |
| Release provenance | Separately trusted digest and authenticated custody | Optional digest comparison implemented; custody not established |
| Release publication | Reviewed merge and published version with retained artifacts | Not published |

The new source-audit workflow checks out the eight exact public revisions and calls the source preflight and declared-dependency audit. It does not import upstream modules, install dependencies, execute upstream examples, or establish a trusted environment. Review the workflow and its actual results before crediting the source integration gate.

## External software evaluation evidence binding

    python -m external_evaluation observations.json report.json --evidence-dir /path/to/evidence

For each unique case identifier, provide an opaque software test log named CASE.bin. Its SHA-256 must match the corresponding declaration. Missing, extra, symlinked, oversized or changed evidence files block the operation. The scorer checks bytes only; it does not execute them, interpret their content, authenticate reviewers, or establish that a claimed test happened. Without this option, earlier declaration-only scoring remains available.

## Scientific acceptance remains distinct

Crystal Palace, Protein Palace and dissimilar material interfaces require separate independently obtained scientific evidence and qualified external assessment. The uploaded public briefing identifies research ambitions, not evidence that this repository meets them. No physical capability, generalization, or achieved purity, recovery, crystal quality or interface performance is claimed. All statuses remain UNASSURED with authorization NONE. This project does not prescribe laboratory procedures or operate equipment.

Software readiness requires actual passing checks and independent review; scientific readiness cannot be inferred from software readiness.
