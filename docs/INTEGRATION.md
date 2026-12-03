# Palace research-assurance integration pilot

Independent ResearchOS/TECT proposal-support software, inspired by the supplied public-release briefing images and Crystal Palace description. This is not a DARPA performer system, an award, an experimental result, or a universal synthesis/purification platform.

## Shared architecture, separate domain gates

- Crystal Palace: the supplied description calls for scalable control of composition and crystal structure and then generalization across multiple materials over 36 months. Track the resulting characterization evidence and blockers independently; the existing interface and idealized topology examples do not establish growth capability.
- Protein Palace: the supplied slides contrast bespoke purification with a generalizable platform; purity and yield are distinct measures. The pilot tracks synthetic biological evidence and review records, not purification methods or executable laboratory instructions.
- Dissimilar interfaces: the supplied slide emphasizes multiscale, multi-mechanism transition zones. Existing interface records can hold measurements and uncertainty, but simple nominal mismatch is not a transition-zone model.

This independent repository hosts a federation of eight upstream example adapters. Each runs its documented synthetic workflow and verifier in its own environment. No conflicting legacy Python namespaces are combined. The aggregate JSON retains domain-specific logs, exact observed fixture blob IDs, actual checkout HEADs, component exit codes, and explicit external blockers. This is a common execution/reporting layer, not a data-schema merger or shared physical optimizer.

| Component | Existing upstream contribution |
| --- | --- |
| Atomic Precision Synthesis and Heterogeneous Integration | Fictional layer-stack evidence and replay |
| Biological Research Verification and Reproducibility | Synthetic evidence records and consistency checks |
| Topology in Physics and Materials Science | Idealized SSH chain model and replay |
| Topology for Molecular Structures and Chemistry | Neutral small-molecule graph example, not protein modeling |
| TruthAI Uncertainty and Calibration | Synthetic binary probability evaluation |
| TruthAI Human Review | Fictional snapshot-bound review declarations |
| ManufacturingOS | Existing synthetic offline manufacturing suite |
| Topology for Computation and Formal Verification | Example finite-state checks, not proofs of real process safety |

The Industrial Engineering and Architecture and Advanced Systems Engineering repositories were also reviewed at README level and inform the claim/evidence gating design; they are not runtime dependencies. Other portfolio repositories are not imported by this pilot. All selected runtime sources are public. Do not add private sources to a public branch without reviewing disclosure and access.

## Run

Use Python 3.11+ and Git. Prepare clean, trusted checkouts in a common directory, each named exactly as its GitHub repository name (including leading hyphens). Prepare a separate virtual environment for each under another directory with the same naming convention, and install that repository's documented dependencies in its own environment. The eight source commits in sources.lock.json are pinned, and all ten referenced fixture blobs were checked against those commits through GitHub. Review the full source and pin dependency versions separately before execution. The lock establishes expected revision identity, not trust, authenticity, or environment reproducibility. It does not fetch, install, or execute any code automatically on import. Run in an isolated, network-disabled local environment without lab credentials or facility access; the runner is not a network or process sandbox.

From this repository root, perform read-only source preflight before any optional execution:

    python -m federation preflight --checkouts /path/to/checkouts

Preflight only checks Git HEAD, tracked/untracked working-tree status and fixture bytes. Exit 0 means these checks match; exit 1 means at least one is blocked. It does not install dependencies, execute upstream examples, inspect ignored files or establish scientific validity. The runner also checks the pinned revision before execution.


    python -m federation run --checkouts /path/to/checkouts --envs /path/to/envs --output /path/to/new-run
    python -m federation verify /path/to/new-run
    python -m unittest discover -s tests -v

The output directory must be new and outside source/environment trees. Missing repositories, dirty checkouts, source revision drift, fixture drift, absent environments, timeouts and upstream nonzero exits block the relevant adapter. The runner continues to capture other adapters. Exit 0 means all upstream software commands returned zero, 1 means one or more adapters were blocked, and 2 means the aggregate operation failed. An aggregate manifest check detects byte changes relative to the stored manifest, not authenticity or malicious replacement of both manifest and contents.

## Scientific acceptance is intentionally separate

A green software status never changes UNASSURED or authorizes a physical operation. Every external requirement is marked not_evaluated. Any future experimental evidence must be independently obtained, scoped, reviewed and characterized by qualified authorized teams, with appropriate target restrictions. The synthetic example timestamps remain historical; no expiry is extended.

Remaining work: execute this integration on clean pinned checkouts with dependency locks; inspect upstream reports for semantic compatibility; connect explicit versioned claim adapters to the canonical TECT runtime; add independently reviewed external evidence only in an appropriate research environment. No claims of purity, yield, growth, defect control, throughput, generality, or physical validation follow from this prototype.
