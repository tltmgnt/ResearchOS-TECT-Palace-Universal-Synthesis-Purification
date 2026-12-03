# Phase XIV — Mathematical evidence memory

This local Palace registry is inspired by REMETHEON's theorem-memory architecture but is deliberately not its general theorem store. It persists exact artifacts from the Phase XIII pinned REMETHEON graph bridge, not arbitrary mathematical statements or biological models. The upstream TheoremMemory API, formal theorem composition and ATGA-R repair execution are not integrated.

## Reproduce

With a trusted reviewed pinned REMETHEON checkout, generate a new synthetic bundle and a local SQLite database:

    python -m palace demo runs/demo
    python -m proof_memory --db runs/math-memory.sqlite admit --bundle runs/demo --remetheon /path/to/REMETHEON-AI
    python -m proof_memory --db runs/math-memory.sqlite candidates --bundle runs/demo
    python -m proof_memory --db runs/math-memory.sqlite replay RECORD_ID --bundle runs/demo --remetheon /path/to/REMETHEON-AI --output runs/math-memory

Use the exact returned record ID. The candidate index is a hint, never proof acceptance. Every admission and usable replay actually calls the pinned bridge, reconstructs the mathematical and obligation reports, and checks all retained bytes. Record identity hashes the subject snapshot, upstream revision and blob pins, mode and complete artifact inventory. The bridge manifest is preserved; a separate memory-manifest.json covers the enclosing output. The database can be reopened across processes.

Optional --lean /path/to/lean on admit and replay requests the existing scoped Lean 4.14.0 interface; candidate queries can select kernel mode using the same option. Preflight and kernel entries are distinct. Current CI exercises actual upstream Python preflight only, not Lean. No stored flag bypasses a fresh replay.

To block a local entry:

    python -m proof_memory --db runs/math-memory.sqlite quarantine RECORD_ID --reason "Review required"

Quarantine excludes the ID from candidates and blocks usable reads. It does not alter the content ID or authenticate the reviewer. This is a single trusted local operator store, not protection against malicious database ownership or external custody.

## Proof-obligation ledger

The eight explicit prerequisites distinguish incidence rank, selected bounded cases, selected kernel propositions, vertex coverage, full-graph theorem/composition, semantic faithfulness, independent review and scientific validation. A prerequisite edge is not a logical implication; no automatic propagation of proof status occurs. Whole-graph formal verification, faithfulness, independence and scientific validation stay unestablished even if selected kernel checks pass. Scientific status remains UNASSURED and authorization NONE.

## Tests and limitations

Seven tests cover restart, lookup mode separation, tamper rejection, quarantine, changed subject, fresh replay disagreement, obligation boundaries and actual pinned upstream preflight (the last needs PALACE_REMETHEON). CI also exercises three separate CLI processes and retains synthetic artifacts. Mocked storage tests are not kernel results. The bridge is bounded, proof memory has no arbitrary theorem admission or theorem dependency composition, and no physical research decisions or procedures are part of the implementation.
