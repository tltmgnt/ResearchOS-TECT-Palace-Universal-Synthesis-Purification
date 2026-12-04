# Phase XXXIX — Lean proof stabilization (RC23)

This is a corrective candidate, not a kernel-verified release. RC20 run 47272217730 failed at the actual full-projection contract checks. Synthetic integration and pinned source audit succeeded but cannot substitute for kernel acceptance. The logged errors at RC20 contract lines 1665–1689 concern unreduced insertUnique branches; those at 2014–2036 concern a let-bound greedyBasis branch not reduced in the proof goal. RC23 explicitly unfolds insertUnique and rewrites the greedy recursive step before case splitting, including the analogous fixed-length proof. It also corrects the false-pivot branch in RC22 to use if_neg instead of if_pos. The theorem statements and audited-name inventory are not reduced.

A standalone contract preflight checks Lean 4.14.0, rejects nonzero exit or warning, verifies every configured abstract name has exactly one axiom-free report and preserves full compiler diagnostics. It uses the existing formal_graph parser. It neither generates the fixed graph instances nor replays the integrated scientific bundle. Full existing kernel CI, all regression controls and release replay remain mandatory.

```sh
python -m contract_preflight --lean /path/to/lean
PALACE_LEAN=/path/to/lean python -m unittest discover -s tests -p 'test_formal_graph.py' -v
```

No new theorem names or scientific claims. The configured inventory remains 258 local plus six upstream names. The standalone check is an additional diagnostic gate, not a replacement for existing CI. Current-head acceptance is outstanding; the local execution environment lacks Lean. Do not interpret source changes as confirmed proof recovery. HOLD / UNASSURED / NONE unchanged. No merge or publication.
