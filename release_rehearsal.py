"""Unified synthetic Palace software release rehearsal and replay."""
import argparse
from contextlib import closing
import hashlib
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

import federation
import palace
import replay_benchmark
import tect_bridge
import workbench

VERSION = "0.1.0-rc.1"
RECORD = "demo-v1"

def inventory(root):
    root = Path(root)
    palace.require(root.is_dir() and not root.is_symlink(), "invalid release directory")
    entries = {}
    for path in sorted(root.rglob("*")):
        palace.require(not path.is_symlink(), "symlink in release")
        if path.is_dir():
            continue
        palace.require(path.is_file(), "nonregular release entry")
        name = path.relative_to(root).as_posix()
        if name == "release-manifest.json":
            continue
        h = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(65536), b""):
                h.update(chunk)
        entries[name] = h.hexdigest()
    return entries

def summary(benchmark):
    return {
        "schema_version": 1, "release_candidate": VERSION,
        "basis": "synthetic software rehearsal only",
        "scientific_status": "UNASSURED", "authorization": "NONE",
        "components": {"palace_bundle": "replayed", "canonical_bridge": "replayed",
                       "workbench": "history_and_export_checked", "benchmark": "replayed",
                       "upstream_federation": "not_executed"},
        "pinned_sources": federation.load_pins(),
        "benchmark_metrics": benchmark["metrics"],
        "external_blockers": [
            "Full upstream software execution and dependency locking",
            "Independently constructed held-out software evaluation",
            "Authenticated review and external provenance anchoring",
            "Independent scientific evidence and qualified external assessment"],
    }

def compare_tree(first, second):
    palace.require(inventory(first) == inventory(second), "export or demo differs")

def read_db(path):
    palace.require(path.is_file() and not path.is_symlink(), "missing or symlinked database")
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA query_only=ON")
    return db

def check_components(root, core):
    palace.verify(root / "demo")
    tect_bridge.verify(root / "demo", root / "tect", core)
    palace.verify(root / "export")
    compare_tree(root / "demo", root / "export")
    with closing(read_db(root / "workbench.sqlite")) as db:
        palace.require(db.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "SQLite integrity failed")
        palace.require(db.execute("PRAGMA foreign_key_check").fetchone() is None, "foreign key violation")
        palace.require(db.execute("SELECT COUNT(*) FROM revisions").fetchone()[0] == 1, "unexpected revisions")
        palace.require(workbench.verify_history(db, RECORD) == 1, "unexpected workbench history")
        _, files = workbench.load(db, RECORD, 1)
        for name, data in files.items():
            palace.require(palace.read(root / "export" / name) == data, "stored export mismatch")
        review = db.execute("SELECT reviewer,note,disposition FROM reviews").fetchall()
        palace.require(len(review) == 1 and tuple(review[0]) ==
                       ("demo-reviewer", "Synthetic release review", "question"), "unexpected review")
        with tempfile.TemporaryDirectory() as tmp:
            regenerated = Path(tmp) / "dashboard.html"
            workbench.dashboard(db, regenerated)
            palace.require(palace.read(regenerated) == palace.read(root / "workbench.html"), "dashboard replay mismatch")
    benchmark = replay_benchmark.verify(root / "benchmark")
    palace.require(benchmark["full_replay_matches_labels"], "benchmark regression")
    return summary(benchmark)

def run(output, core):
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    palace.demo(root / "demo")
    palace.write_bundle(tect_bridge.build(root / "demo", core), root / "tect")
    with closing(workbench.connect(root / "workbench.sqlite")) as db:
        workbench.save(db, root / "demo", 0)
        workbench.review(db, RECORD, 1, "demo-reviewer", "Synthetic release review", "question")
        workbench.export(db, RECORD, 1, root / "export")
        workbench.dashboard(db, root / "workbench.html")
    _, files = replay_benchmark.build()
    palace.write_bundle(files, root / "benchmark")
    report = check_components(root, core)
    (root / "release.json").write_bytes(palace.encode(report))
    (root / "release-manifest.json").write_bytes(palace.encode(inventory(root)))
    return report

def verify(output, core, expected_manifest_sha256=None):
    root = Path(output)
    observed = inventory(root)
    manifest_bytes = palace.read(root / "release-manifest.json")
    if expected_manifest_sha256 is not None:
        palace.require(palace.digest(manifest_bytes) == expected_manifest_sha256, "external manifest digest mismatch")
    expected = palace.decode(manifest_bytes)
    palace.require(expected == observed, "release manifest mismatch")
    top = {p.name for p in root.iterdir()}
    palace.require(top == {"demo", "tect", "export", "benchmark", "workbench.sqlite",
                           "workbench.html", "release.json", "release-manifest.json"}, "unexpected release entries")
    report = check_components(root, core)
    palace.require(palace.read(root / "release.json") == palace.encode(report), "release summary mismatch")
    palace.require(inventory(root) == observed, "release changed during verification")
    return report

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("run", "verify"))
    p.add_argument("--core", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--expected-manifest-sha256")
    args = p.parse_args(argv)
    try:
        root = Path(args.output).resolve()
        core_root = Path(args.core).resolve()
        palace.require(not root.is_relative_to(core_root), "output cannot be inside canonical checkout")
        core = tect_bridge.load_core(core_root)
        palace.require(args.mode == "verify" or args.expected_manifest_sha256 is None, "external digest is verification-only")
        report = run(root, core) if args.mode == "run" else verify(root, core, args.expected_manifest_sha256)
        print(palace.encode(report).decode())
        return 0
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, subprocess.SubprocessError) as exc:
        print("Blocked: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
