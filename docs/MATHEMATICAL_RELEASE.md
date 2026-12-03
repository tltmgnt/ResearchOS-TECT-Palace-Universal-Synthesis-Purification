# Phase XVII — Unified mathematical assurance release candidate

Candidate label: 0.2.0-rc.1 (rehearsal only; no published version or release approval).

This phase consolidates Phases XII–XVII in a pull request against main. The new mathematical_release CLI builds and freshly verifies one synthetic software artifact tree covering the earlier core rehearsal, canonical TECT bridge, workbench and fixed replay benchmark; typed and temporal evidence graphs; pinned REMETHEON Python preflight; actual scoped Lean 4.14.0 kernel replay in mathematical memory; and all four pinned TopoRepair software-only advisory scenarios.

## Run

Use reviewed pinned checkouts of ResearchOs, REMETHEON-AI and TopoRepair-Universal and a trusted Lean 4.14.0 executable. Source pins and scope are documented in the component guides. Run only in a disposable environment without secrets. The CLI does not fetch source, install tools, modify upstream checkouts, or operate physical systems.

    python -m mathematical_release run --core /path/to/ResearchOs --remetheon /path/to/REMETHEON-AI --toporepair /path/to/TopoRepair-Universal --lean /path/to/lean --output runs/math-release
    python -m mathematical_release verify --core /path/to/ResearchOs --remetheon /path/to/REMETHEON-AI --toporepair /path/to/TopoRepair-Universal --lean /path/to/lean --output runs/math-release

The output must be new and outside source checkouts. The verifier checks a complete outer file inventory, reconstructs the fixed synthetic demo, replays the core and historical graphs, checks read-only SQLite integrity and the exact memory entry, freshly replays the pinned mathematical verifier and kernel, checks all four advisory plans and reconstructs the summary. A separately retained outer manifest digest may be provided with --expected-manifest-sha256 on verify. It is not a signature or authenticated timestamp. Database timestamps are retained rather than claimed to be identical across independent new runs.

## Acceptance ledger

| Gate | Evidence required | Boundary |
| --- | --- | --- |
| Core release and evidence topology | Fresh component replay | Synthetic records only |
| Mathematical preflight | Pinned upstream replay | Not a theorem certificate |
| Scoped actual kernel | Six named finite propositions, exact manifest binding, empty axiom reports, fresh replay | Selected graph cases; not full graph or H0 |
| Mathematical memory | One kernel entry, no quarantine, fresh replay matches stored bytes | No arbitrary theorem composition |
| Software gap advisory | Four exact scenario replays | All review gates open; no repair execution |
| Upstream eight-repository federation | Separate current-head integration CI | Not executed by mathematical_release |
| Toolchain trust | Independently pinned/authenticated compiler and runner evidence | Observed archive digest only |
| External held-out evaluation and independent review | Qualified separate review and retained original observations | Outstanding |
| Scientific acceptance | Independent physical evidence | Outstanding |
| Release publication | Reviewed exact commit and successful current-head CI | HOLD; no automatic publication |

The unified summary explicitly keeps the federation separate, scientific status UNASSURED, authorization NONE and release disposition HOLD. No scientific claim, physical model, experimental optimization or operational authorization is inferred from mathematical or software success.

CI invokes the unified run and verify in the dedicated kernel workflow and retains the artifact tree plus the separate observed toolchain archive digest and version. Five new tests exercise artifact inventory, digest comparison, extra entries, replay mismatch and rejection of a missing kernel. Current-revision success must be established by actual CI results, not the presence of workflow definitions.
