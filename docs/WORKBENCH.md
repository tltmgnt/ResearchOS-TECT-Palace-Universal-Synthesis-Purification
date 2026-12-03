# Phase IV — Persistent research workbench

The local SQLite workbench stores immutable-by-API synthetic Palace bundle revisions, exact artifact bytes and declared reviewer comments, questions and challenges. It is not a scientific approval system or multi-user service. No network listener, equipment control, biological procedures or physical process optimization is included.

## Quick start

From the repository root with Python 3.11 or newer:

    python -m palace demo runs/demo
    python -m workbench --db runs/work.sqlite save runs/demo --expected-version 0
    python -m workbench --db runs/work.sqlite review demo-v1 1 --reviewer demo-reviewer --note "Synthetic review question" --disposition question
    python -m workbench --db runs/work.sqlite verify demo-v1
    python -m workbench --db runs/work.sqlite export demo-v1 1 runs/export
    python -m palace verify runs/export
    python -m workbench --db runs/work.sqlite dashboard runs/workbench.html

Open runs/workbench.html locally. Expand records and revisions to inspect their claim gates and review declarations. The dashboard is a generated, interactive disclosure view; edits and refreshes use the CLI. Export recreates the original Palace bundle, not the separate review history. Retain the SQLite database to preserve that history.

## Revision and review semantics

Save requires a replay-verified synthetic bundle. For a revised record with the same record ID, prepare a new bundle using the existing Palace record contract, then save with the current expected version. Stale writes and duplicate latest snapshots are rejected. Each revision retains its own complete claims, evidence artifacts and manifest. Revisions are linked by bundle digests; reviews are separately linked within each revision and never carried forward automatically. Review dispositions are comment, question or challenge, never approval. Reviewer identifiers are self-declared labels, not authenticated people.

SQLite transactions serialize writes. Integrity verification reconstructs snapshots and checks revision linkage and the stored review hash chain. It cannot prove that a database owner has not removed a tail or rewritten the entire history; there is no external anchoring, timestamp authority, encryption or trusted identity. Concurrent read/write snapshot isolation across an entire dashboard or export is not provided. Use one local operator and retain backups. Avoid confidential or real scientific data. All scientific statuses remain UNASSURED.

This phase does not persist canonical TECT ledger artifacts or automatically translate upstream federation results. Those remain separate replay workflows. Full upstream execution, dependency locking and independent scientific evaluation remain outstanding.
