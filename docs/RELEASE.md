# Phase VI — Unified release candidate 0.1.0-rc.1

This is a software research-assurance rehearsal, not a functioning crystal growth or protein purification system, scientific validation, or an official DARPA release.

## Run and verify

Python 3.11+ and a reviewed canonical ResearchOs checkout at the revision specified in docs/TECT_BRIDGE.md are required.

    python -m release_rehearsal run --core /path/to/ResearchOs --output runs/release
    python -m release_rehearsal verify --core /path/to/ResearchOs --output runs/release

The new output directory contains the synthetic Palace bundle (demo), canonical TECT report and ledger (tect), SQLite workbench and its offline dashboard, the original-bundle export, the nine-case benchmark, release.json and release-manifest.json. Open workbench.html or benchmark/report.html locally. The verification command checks the aggregate manifest, replays the source and canonical records, compares exported bytes, verifies database and review linkage, regenerates the dashboard and benchmark, and checks the release summary. Verification reads SQLite in read-only mode.

The database contains local wall-clock timestamps. Separate rehearsals are not expected to have identical database bytes or dashboard timestamps; replay verifies the retained snapshot. The manifest is not signed or externally anchored, and cannot authenticate authors or establish that an entire consistent replacement has not occurred.

CI runs the rehearsal and verification in the Python matrix and uploads the synthetic output directory as a workflow artifact on successful jobs. This is not a published GitHub Release or a distribution package. The optional eight-repository federation is not executed by this rehearsal; source pins are recorded only.

## Independent evaluation handoff

A reviewer who did not author the implementation should select a frozen commit, retain the canonical source pin, define an independent software integrity test plan, construct held-out synthetic cases, and retain original test evidence and disagreements. Report per-case results and denominators separately from the development benchmark. The benchmark's expected outcomes are regression checks, not independent evidence.

## Acceptance boundaries

| Area | Required external evidence | Current disposition |
| --- | --- | --- |
| Software integrity | Held-out independently constructed and reviewed test cases | Not evaluated independently |
| Upstream integration | Executed pinned workflows with locked dependency environments | Not executed by rehearsal |
| Review identity | Authenticated review and externally anchored provenance | Not established |
| Crystal Palace | Independent scientific characterization and reproducibility assessment | Not evaluated |
| Protein Palace | Qualified, scope-reviewed independent scientific assessment | Not evaluated |
| Material interfaces | Independent scientific characterization and performance assessment | Not evaluated |

No synthetic result substitutes for these requirements. The software does not authorize physical operations, provide laboratory procedures, or establish scientific acceptance. All scientific statuses remain UNASSURED.
