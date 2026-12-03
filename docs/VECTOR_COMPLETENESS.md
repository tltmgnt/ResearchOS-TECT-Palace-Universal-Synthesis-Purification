# Phase XXVII — Constructive finite-vector completeness

Phase XXVI revision 36f05529515e7f58564cc5ff17251c6bf16de67f passed its source, offline and integration checks but failed actual Lean CI (47222944415). The empty-vector dotAdd branch was corrected by splitting the second operand. At revision 0b3f9bc78407204ec97055a8d5911876884e6378, the small kernel fixtures passed but the full-projection check still failed (47223700564); its truncated diagnostic ended with an unknown full_graph_linear_right_on_words constant. A further correction 56134221f42fde9a54fd180a495b55c7c33530d6 retains initial error diagnostics and increases the bounded local elaboration heartbeat limit for the generated split-map proofs. Run 47223954547 then identified the actual remaining error as Lean's maximum recursion depth. The predecessor correction 45aa244d5a59130ccd7249dbabefab3b9538f1c6 and the RC11 branch now set a bounded local maxRecDepth of 4096 for the generated split-map proofs. All corrections are incorporated in this candidate. Full corrected RC10 execution is not yet confirmed. The zero-transitive-axiom requirement is unchanged.

## Constructive representation

A finite Boolean vector is encoded as a word containing the indices of its true coordinates. The recursive basis-vector definition uses a leading true coordinate at index zero, zero padding, and recursive shifts for successor indices. Seven additional abstract Lean statements are audited:

- zeroVectorLeft: the matching zero vector is a left identity for XOR.
- shiftWord: shifting all word indices by one shifts the decoded vector by a leading zero.
- wordComplete: decoding the constructive encoding of a vector of its own length returns the vector.
- mappedMember and mappedInclusion: constructive list-map membership and inclusion.
- encodeSupported: encoded indices belong to the complete recursive coordinate inventory.
- mapsAgreeOnVectors: additive maps agreeing on zero and all unit vectors agree on every vector of the specified length.

The generated source adds three full-vector identities per fixed projection. In addition to the prior basis-word theorems, the factorization and left/right inverse maps are quantified over all Boolean lists of the required input dimension. The proofs use the above completeness theorem, not enumeration of all bit assignments.

The release inventory is 84 formal_graph propositions plus six REMETHEON propositions. The 13 new audited propositions do not prove a dimension theorem, general rank-nullity, or an arbitrary graph's schedule existence. Basis independence at the matrix-action level remains a distinct obligation beyond the prior concrete inverse identities. The typed graph extraction remains a Python responsibility.

## Evaluation and replay

A new actual-kernel control checks empty, sparse and dense vector encodings and decoding. Existing fixtures exercise the newly generated full-vector identities through the exact theorem-name inventory.

    python -m palace demo runs/demo
    python -m formal_graph run --bundle runs/demo --lean /path/to/lean --output runs/formal
    python -m formal_graph verify --bundle runs/demo --lean /path/to/lean --output runs/formal

RC11 requires actual Lean 4.14.0 replay and zero transitive axioms. The increased local heartbeat budget and recursion depth are finite; subprocess timeouts and graph size bounds remain unchanged. No current-head result may be credited before real CI succeeds. The tests are developer-authored, not independent external evaluation.

Release disposition HOLD; scientific status UNASSURED; authorization NONE. Independent review, toolchain provenance, general homology dimension theory, verified Python refinement and physical scientific evidence remain outstanding.
