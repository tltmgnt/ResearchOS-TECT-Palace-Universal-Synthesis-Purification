# Phase XL — kernel verification recovery (RC24)

RC21 run 47272726070 failed in the full projection kernel suite. In addition to the inherited RC20 failures addressed in RC23, the logs identified non-definitional empty-list XOR identities (lines 2070 and 2073), unapplied List.length_replicate arguments (2107, 2302, 2317), and unreduced recursive greedy-basis steps (2203 and 2247).

RC24 explicitly proves the empty-list identities by case analysis, supplies replicate lengths and elements, and uses the recursive equation theorem before splitting greedy-basis decisions. These are proof-script corrections, not newly added mathematical statements. The prior RC23 corrections remain included. No theorem statement, axiom policy or formal regression is intentionally removed.

The standalone preflight now checks the exact multiset of source-level axiom-print directives against the abstract inventory. A static comparison at the corrective revision found 140 configured abstract names, 140 directives, no missing, duplicate or extra directives. This is not evidence of kernel acceptance. The entire inventory remains 258 local declarations/instances plus six upstream names. Full projection failures preserve the complete compiler output rather than only its first 10,000 characters. Mocked software regression tests exercise version mismatch, source-inventory mismatch, failed compiler exit, warning, missing/duplicate/nonempty axiom reports and successful parsing. Those tests are not a substitute for actual Lean.

Run:
```sh
python -m unittest discover -s tests -p 'test_contract_preflight.py' -v
python -m contract_preflight --lean /path/to/lean
PALACE_LEAN=/path/to/lean python -m unittest discover -s tests -p 'test_formal_graph.py' -v
```

The existing scoped kernel workflow and complete mathematical release replay remain required. RC23 checks were still pending when this candidate was prepared; local Lean was unavailable and downloading it failed due to network resolution. Actual current-head kernel acceptance and integrated replay must be confirmed before any formal result is reported as verified. HOLD / UNASSURED / NONE remains unchanged. No merge, publication, independent review or new scientific claims.
