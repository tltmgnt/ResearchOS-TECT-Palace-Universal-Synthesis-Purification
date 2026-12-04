# Phase XLII — Persistence interval rank reconstruction

## Verified baseline and remediation

RC21 revision 039747a0e3ca4afbae19a529410c3b80604134c7 passed all eight recorded push and pull-request workflows (kernel runs 47272191236 and 47272197653); its 260 named release checks remain the confirmed baseline at authoring. RC22 verification is incomplete. RC23 revision 5fc211588c94846d338a86e8a9a2e288aeebac64 failed PR kernel run 47273244285 because a rewrite did not expose the beta-reduced matrix action of a supplied split identity. The corrected RC23 8dd0b48e841a58c0936a93a2a1dfa475e33abbe6 explicitly exposes the action; RC24 126390de413ffff46a8f0f06da50f4aabb23b23b and RC25 d7860ce56091a0117c6c079d25eada1e2fc847f0 inherit that change, with analogous explicit action reductions in RC25. RC26 inherits all corrections. Fresh actual kernel verification remains necessary. The bounded 300-second full replay limit and zero-transitive-axiom policy are unchanged.

## Rank inversion and endpoint convention

A forward finite persistence sequence is supplied explicitly using the Phase XLI chain map contracts. At degree k, rho(i,j) denotes the rank of the induced map from stage i to stage j, for 0 <= i <= j < N. Extend rho(-1,j) and rho(i,N) by zero. A closed discrete interval [birth,last] is observed at both endpoints. Multiplicity is

    mu(i,j) = rho(i,j) - rho(i-1,j) - rho(i,j+1) + rho(i-1,j+1).

The producer uses exact signed Python arithmetic and rejects negative multiplicities; the checker independently sums interval coverage for every degree and ordered stage pair:

    rho(i,j) = sum { mu(b,e) | b <= i and j <= e }.

Strict diagonal, dimension, inventory, integer-type and canonical ordering checks precede acceptance. The full certificate verifier replays the upstream chain maps and rank table, then independently checks coverage and canonical reconstruction. A standalone rank table is only a declared numeric input until this replay. The maximum inventory is eight stages and sixteen degrees, inherited from the prior implementation. Last-stage endpoints are right-censored by the observation window; they do not establish indefinite survival.

## Formal rank-grid contract

Reverse the last-stage axis: cell(i,N-1-j)=mu(i,j). rectangleRank cell I J sums the first I birth rows and first J reversed-last columns. Its two zero-axis propositions and mixed-difference cross-sum identity avoid truncated subtraction. rectangleRankDeterminesCell proves pointwise multiplicity uniqueness when all cumulative grid entries agree. rectangleRankUnique proves pointwise uniqueness of a rank grid with the given zero axes and local square equations, by nested induction. These are general arithmetic propositions on rectangular cumulative grids. They do not prove that arbitrary persistence-module ranks have nonnegative multiplicities, or that every module is isomorphic to its interval sum.

The three-stage synthetic fixture has one H0 interval [0,2], one H1 interval [0,0], and one H2 interval [2,2]. Eighteen concrete rank identities and eighteen mixed-difference identities are added to the audit, instantiating the rectangleRank construction and square theorem for all degrees and ordered stage pairs. Together with five abstract propositions, this adds 41 configured checks.

## Evaluation and acceptance

Five new regression methods cover the fixture and exact replay, all 64 supports of the six three-stage intervals, repeated multiplicities and multidegree endpoints, impossible rank tables, and malformed or tampered inventories. These are developer tests, not independent evaluation.

RC26 (0.2.0-rc.26) configures 402 formal_graph names plus six scoped REMETHEON names (408 total). Current-head actual Lean execution, zero transitive axioms, exact named inventory and unified replay remain mandatory. Current candidate acceptance is unconfirmed at authoring.

Interval-module basis isomorphisms, general interval decomposition existence, formal producer refinement, stability, zigzag persistence, authenticated evidence and independent physical validation remain outstanding. The interval summaries describe encoded synthetic algebra, not experimental material/protein behavior. Release HOLD; scientific status UNASSURED; authorization NONE.
