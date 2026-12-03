# Phase XVIII — Full projected graph software assurance

The Phase XVII candidate at 2a4e39b79e17056532c2294befc633d3330f41dd passed all eight push and pull request workflow runs. In particular, run 47215803068 completed actual Lean controls, scoped kernel replay, kernel memory replay, unified release rehearsal and artifact upload. That evidence applies to that exact commit.

Phase XVIII adds an explicit spanning forest and a fundamental cycle basis for each complete simple undirected projection of the fixed synthetic evidence graph. Every vertex and edge is included, rather than only the bounded Lean subgraphs. This is a software-checked mathematical witness, not a full-graph kernel theorem. No physical model is added.

## Mathematical argument

For a simple graph with n vertices and m edges, a spanning forest F is acyclic and spans every connected component. A separate checker traverses F, checks each tree has size minus one edges, and checks that every original edge has endpoints in the same forest component. Thus the component count is the number of forest trees (including isolated vertices).

For each chord e outside F, the generator joins its endpoints by a forest path, forming a cycle. The checker requires zero mod-2 incidence boundary and exactly one nonforest edge, that chord. It requires exactly one cycle per chord. Restricting the cycle vectors to chord coordinates gives the identity matrix, establishing linear independence. Subtracting (over F2, adding) the corresponding basis vectors from any cycle cancels all chords. A forest has no nonzero even-incidence chain, so the residual is zero. Hence these witnesses span the cycle space. This argument is documented mathematics; the implementation and its correctness have not been proved in Lean.

The generator uses disjoint sets; the checker uses independent traversal, forest edge counts and parity. Limits are 2048 vertices, 4096 edges and an 8 MiB serialized witness artifact; oversized outputs are rejected. The typed edge direction and scientific meaning are not certified by these projections.

## Reproduce

    python -m palace demo runs/demo
    python -m graph_witnesses run --bundle runs/demo --output runs/witnesses
    python -m graph_witnesses verify --bundle runs/demo --output runs/witnesses

Outputs include the exact vertex mapping, indexed edges, forest and cycle witnesses, metrics and manifest. The unified mathematical_release candidate label advances to 0.2.0-rc.2 and requires the witness checks on run and verify; existing scoped Lean proof and memory checks remain mandatory and distinct.

## Developer evaluation

Seven additional tests include exhaustive enumeration of all 1024 labeled five-vertex simple graphs. The separate oracle enumerates every edge subset, counts zero-boundary chains and derives the cycle-space dimension from that count. Larger disconnected graph, isolated vertices, cyclic or nonspanning forest, missing or invalid cycle, malformed edge and changed artifact controls are also included. Expected fixed demo results: full projection 18 vertices, 18 edges, beta0=1, beta1=1; evidence-only projection 17 vertices, 15 edges, beta0=3, beta1=1. Execution requires current-head CI confirmation. The tests were developed alongside the implementation, not by an independent evaluator.

## Independent evaluation handoff

Freeze the reviewed candidate commit before external testing. An independent software reviewer should construct unseen graph fixtures and malformed witnesses, declare expected results before execution, reproduce the full software workflow in a reviewed environment, retain original logs and archive digests outside project custody, and inspect implementation, licensing, resource limits and toolchain origin. Report failures and coverage limitations separately from success. The existing external_evaluation tool may bind opaque software evidence bytes to declared observations; it cannot authenticate reviewers or establish independence.

Full-graph Lean certification, independent mathematical review, semantic fidelity, authenticated provenance and physical scientific evidence remain outstanding. All scientific statuses UNASSURED, authorization NONE, release disposition HOLD.
