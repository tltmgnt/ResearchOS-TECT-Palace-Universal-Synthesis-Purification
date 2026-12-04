# Phase XLI — Homology class operations and persistence ranks

## Baseline

Corrected RC21 revision 039747a0e3ca4afbae19a529410c3b80604134c7 passed all four push and four pull-request workflows, including scoped Lean kernel runs 47272191236 and 47272197653. It is the confirmed 260-name release baseline at authoring. RC22 and RC23 corrected kernel workflows are still running; RC24 verification is queued. No claim of acceptance for those candidates or RC25. The bounded 300-second full projection replay allowance and strict zero-transitive-axiom policy are inherited without change.

## Explicit chain maps

For finite Boolean complexes C and C' with the same degree inventory, an explicitly supplied rectangular map F_k:C_k -> C'_k is accepted only if each adjacent square commutes: d'_k F_k = F_(k-1) d_k. Zero-degree and zero-dimensional spaces are allowed. No map is inferred from evidence additions, revisions or deletions. In particular a deletion is not assumed to be a forward inclusion.

The previously checked chain-pair certificates describe homology classes using representative matrices J and quotient-coordinate matrices Q. Define the induced matrix M_k = Q'_k F_k J_k. The Python checker validates each chain certificate, exact matrix product, induced rank and the equality Q'_k F_k Z_k = M_k Q_k Z_k on a full source cycle basis Z_k. It thus checks coordinate independence from representative choice in the encoded finite setting. The generator and checker are not formally refined Python implementations.

## Formal contracts

Six new abstract Lean statements target coordinate addition, preservation of cycles by commuting squares, preservation of boundaries, class invariance under boundary differences, induced map action on cycles via a supplied chain decomposition, and conditional composition. They describe class operations via coordinates, not a Lean quotient-space type, category-theoretic functor or a general persistence decomposition theorem.

Nineteen concrete named statements audit induced matrix products, cycle basis factorization, commuting squares and composition identities for the three-stage fixture.

## Finite persistence ranks

A sequence has at most eight stages, each bounded by the previous finite complex limits. Each adjacent chain map is explicit. For every ordered pair i <= j the implementation composes the chain maps and independently recomputes the induced coordinate map from the composite. It checks this equals the composition of adjacent induced maps and records ranks in all degrees. The full sequence certificate is deterministically replayed; consistent replacement is not authenticated.

The synthetic fixture is an unfilled triangle, a filled triangle, then a double-face abstract complex, padded to three degrees. Betti vectors are [1,1,0], [1,0,0], [1,0,1]. The H0 class persists throughout. The H1 class disappears under filling, and a new H2 class exists at the final stage. These are abstract matrices and not inferred physical topology. No barcode classification, zigzag persistence, stability or data-to-complex theorem is claimed.

## Acceptance

Five new regression methods check all small cycles in the fixture, the exact three-stage rank table and replay, all sixteen 2-by-2 maps in degree zero, noncommuting and corrupted maps, and degenerate inputs and bounds. RC25 (0.2.0-rc.25) configures 361 formal_graph names and six scoped REMETHEON names (367 total). Fresh actual Lean 4.14.0 execution, exact theorem inventory, zero transitive axioms and unified replay remain mandatory. Current-head verification is unconfirmed.

General quotient-space formalization, general interval decomposition and persistent homology stability, executable refinement, authenticated provenance and independent physical validation remain open. Release HOLD; scientific status UNASSURED; authorization NONE. No experimental procedure or physical performance is certified.
