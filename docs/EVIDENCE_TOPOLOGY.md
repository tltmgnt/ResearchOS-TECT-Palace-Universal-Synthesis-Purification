# Phase XII — Typed evidence and provenance topology

This extension addresses the information-topology gaps in ResearchOS / TECT Palace. It is an offline software analysis of fictional research records, not a molecular or physical model, a purification mechanism, or a scientific acceptance engine.

## Data contracts

The graph is derived from either a replay-verified Palace v1 synthetic bundle or a verified local SQLite workbench history. Existing schemas and canonical TECT state semantics are unchanged.

| Node type | Identity and meaning |
| --- | --- |
| revision | Record ID and version; bundle digest |
| claim | Revision-scoped claim ID, theme and statement |
| gate | Claim-specific required evidence gate |
| evidence | Revision-scoped evidence declaration and verdict |
| source_label | Revision-local declared source group, not an authenticated identity |
| artifact_digest | SHA-256 byte identity, not proof of common origin |
| review | Revision-specific hash-linked review declaration |
| reviewer_label | Revision-local declared reviewer, not an authenticated identity |

Directed typed edges encode revision membership, required gates, evidence-to-gate declarations, source labels, artifact references, reviews and previous revision/review links. Matching claim IDs in adjacent revisions receive a continuity edge; the edge does not assert identical meaning. Reviews attach to the revision, not individual claims. No scientific promotion or automatic review resolution occurs.

## Mathematical diagnostics

For the simple undirected projection (parallel edges collapsed, self-loops prohibited), beta0 counts connected components, beta1 = E - V + beta0 counts independent graph cycles, and Euler characteristic = V - E. The full graph includes administrative links. The evidence-only projection omits revision/review nodes and temporal claim-ID links, retaining evidence, gates, source labels, and byte identities. These are graph invariants, not persistent homology, directed causal cycles or physical topology.

The per-gate report distinguishes contradictions, declared support and missing or inconclusive evidence. It reports declared supporting source-label count and distinct supporting digest count separately. Reused digests and shared revision-local labels are listed as observations, not inferred independence or misconduct. A fully connected graph can still lack all independent scientific evidence.

## Usage

    python -m palace demo runs/demo
    python -m evidence_topology run --bundle runs/demo --output runs/topology
    python -m evidence_topology verify --bundle runs/demo --output runs/topology

For existing synthetic workbench history:

    python -m evidence_topology run --db runs/work.sqlite --record-id demo-v1 --output runs/history-topology
    python -m evidence_topology verify --db runs/work.sqlite --record-id demo-v1 --output runs/history-topology

Open report.html locally. graph.json retains typed nodes and edges, report.json retains diagnostics, and manifest.json records their exact SHA-256 digests. Verification reconstructs all output bytes from the original inputs. The workbench reader uses a read-only SQLite transaction. Up to twenty revisions and one hundred reviews per revision are supported, subject to output size limits; larger inputs are rejected, not silently truncated. A historical report may cease to replay against a later database snapshot; retain the matching snapshot.

## Fixed regression expectations

The original three-claim demo has nine required gates. Eight have no established evidence, and one has a declared contradiction. It has eighteen nodes and eighteen edges in the full projection (beta0=1, beta1=1); removing the administrative revision hub yields seventeen nodes and fifteen edges (beta0=3, beta1=1). These are expectations for fictional fixtures, not independent observations or biological performance.

## Remaining gaps

This is a versioned Palace/workbench-to-graph adapter, not a complete cross-repository semantic merger or W3C PROV conformance implementation. Upstream federation outputs are not automatically interpreted as domain claims. Canonical TECT ledger persistence and direct graph import/export remain separate. Source and reviewer authentication, external custody, independent scientific assessment and validated physical representations remain outstanding. All scientific statuses are UNASSURED and operational authorization NONE.
