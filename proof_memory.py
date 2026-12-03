"""Content-addressed mathematical evidence memory for synthetic software graphs.

Retrieval is not proof reuse. Every usable read replays the pinned bridge.
No physical research decisions or arbitrary theorem admission.
"""
import argparse
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys

import evidence_topology as topo
import palace
import remetheon_bridge as bridge

PROFILE = "palace-graph-evidence/v1"
SCHEMA = """
CREATE TABLE IF NOT EXISTS entries(
 id TEXT PRIMARY KEY, subject TEXT NOT NULL, mode TEXT NOT NULL, descriptor BLOB NOT NULL);
CREATE INDEX IF NOT EXISTS entries_subject ON entries(subject,mode,id);
CREATE TABLE IF NOT EXISTS artifacts(
 id TEXT NOT NULL REFERENCES entries(id), name TEXT NOT NULL, data BLOB NOT NULL,
 PRIMARY KEY(id,name));
CREATE TABLE IF NOT EXISTS quarantine(
 id TEXT PRIMARY KEY REFERENCES entries(id), reason TEXT NOT NULL);
PRAGMA user_version=1;
"""

def connect(path):
    db=sqlite3.connect(path,timeout=10)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    version=db.execute("PRAGMA user_version").fetchone()[0]
    if version not in (0,1):
        db.close()
        raise ValueError("unsupported memory schema")
    if version==0:
        db.executescript(SCHEMA)
    return db

def subject(snapshots):
    return palace.digest(palace.encode(snapshots))

def descriptor(snapshots,files,lean):
    return {"profile":PROFILE,"subject":subject(snapshots),
            "upstream_commit":bridge.COMMIT,"source_blobs":bridge.FILES,
            "mode":"kernel" if lean else "preflight",
            "artifacts":{k:palace.digest(v) for k,v in files.items()}}

def identity(desc):
    return palace.digest(palace.encode(desc))

def obligations(files):
    report=palace.decode(files["report.json"])
    upstream=palace.decode(files["upstream-report.json"])
    has_cases=bool(report["mapping"])
    kernel=report["kernel_checked_selected_cases"] is True
    palace.require(kernel == (upstream["kernel_checked"] is True),"kernel status disagreement")
    coverage=(has_cases and not report["omitted_components"]
              and all(not m["excluded_vertices"] for m in report["mapping"]))
    # Status is intentionally not transitive: a checked dependency does not
    # prove the dependent proposition.
    rows=[
      ("rank","Python incidence rank agrees with Palace graph",[],"software_check_passed"),
      ("bounded_cases","Selected finite graph cases checked by upstream Python",["rank"],"software_check_passed" if has_cases else "not_applicable"),
      ("kernel","Exact selected cycle-space propositions",["bounded_cases"],"kernel_replay_passed" if kernel else "not_established"),
      ("coverage","All vertices included in selected cases",["bounded_cases"],"structural_coverage" if coverage else "partial_or_missing"),
      ("whole_graph","Full-graph formal theorem and composition",["kernel","coverage"],"not_established"),
      ("semantics","Faithfulness of authored graph relationships",["whole_graph"],"not_established"),
      ("independence","Independent review and source authenticity",[],"not_established"),
      ("science","Independent scientific validation",["semantics","independence"],"not_established"),
    ]
    return {"schema_version":1,"scientific_status":"UNASSURED","authorization":"NONE",
            "formal_status":report["formal_status"],
            "obligations":[{"id":i,"statement":s,"depends_on":d,"status":t} for i,s,d,t in rows],
            "limitations":["Dependency edges represent declared prerequisites, not logical implications.",
                           "No theorem composition or scientific promotion follows from graph coverage.",
                           "Memory hits are hints; every usable read performs fresh bridge replay."]}

def load(db,rid):
    palace.require(isinstance(rid,str) and palace.SHA.fullmatch(rid),"invalid memory ID")
    row=db.execute("SELECT * FROM entries WHERE id=?",(rid,)).fetchone()
    palace.require(row is not None,"memory entry missing")
    palace.require(db.execute("SELECT 1 FROM quarantine WHERE id=?",(rid,)).fetchone() is None,
                   "memory entry quarantined")
    desc=palace.decode(row["descriptor"])
    palace.require(identity(desc)==rid and desc["profile"]==PROFILE
                   and desc["subject"]==row["subject"] and desc["mode"]==row["mode"],
                   "memory descriptor mismatch")
    files={r["name"]:r["data"] for r in db.execute("SELECT name,data FROM artifacts WHERE id=?",(rid,))}
    palace.require(desc["artifacts"]=={k:palace.digest(v) for k,v in files.items()},
                   "memory artifact mismatch")
    return desc,files

def build(snapshots,checkout,lean=None):
    files=bridge.build(snapshots,checkout,lean)
    files["obligations.json"]=palace.encode(obligations(files))
    # Preserve the bridge manifest; add a separate enclosing inventory.
    files["memory-manifest.json"]=palace.encode({k:palace.digest(v) for k,v in files.items()})
    return files

def admit(db,snapshots,checkout,lean=None):
    files=build(snapshots,checkout,lean)
    desc=descriptor(snapshots,files,lean)
    rid=identity(desc)
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing=db.execute("SELECT 1 FROM entries WHERE id=?",(rid,)).fetchone()
        if existing:
            old,stored=load(db,rid)
            palace.require(old==desc and stored==files,"existing memory entry differs")
        else:
            db.execute("INSERT INTO entries VALUES(?,?,?,?)",(rid,desc["subject"],desc["mode"],palace.encode(desc)))
            db.executemany("INSERT INTO artifacts VALUES(?,?,?)",[(rid,k,v) for k,v in files.items()])
    return rid

def candidates(db,snapshots,lean=None):
    # Lookup is deliberately not a trusted read of proof evidence.
    return [r[0] for r in db.execute("SELECT id FROM entries WHERE subject=? AND mode=? AND id NOT IN (SELECT id FROM quarantine) ORDER BY id",
                                      (subject(snapshots),"kernel" if lean else "preflight"))]

def replay(db,rid,snapshots,checkout,lean=None):
    with db:
        db.execute("BEGIN")
        old,stored=load(db,rid)
        palace.require(old["subject"]==subject(snapshots) and old["mode"]==("kernel" if lean else "preflight"),
                       "subject or replay mode mismatch")
        fresh=build(snapshots,checkout,lean)
        palace.require(descriptor(snapshots,fresh,lean)==old and stored==fresh,"fresh replay differs")
    return fresh

def quarantine(db,rid,reason):
    palace.string(reason)
    with db:
        db.execute("BEGIN IMMEDIATE")
        load(db,rid)
        db.execute("INSERT INTO quarantine VALUES(?,?)",(rid,reason))

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    sub=p.add_subparsers(dest="mode",required=True)
    for name in ("admit","candidates","replay"):
        s=sub.add_parser(name)
        s.add_argument("--bundle",required=True)
        s.add_argument("--lean")
        if name!="candidates":
            s.add_argument("--remetheon",required=True)
        if name=="replay":
            s.add_argument("id")
            s.add_argument("--output",required=True)
    q=sub.add_parser("quarantine");q.add_argument("id");q.add_argument("--reason",required=True)
    a=p.parse_args(argv)
    try:
        dbpath=Path(a.db).resolve()
        if a.mode!="quarantine":
            sources=[Path(a.bundle).resolve()]
            if hasattr(a,"remetheon"):
                sources.append(Path(a.remetheon).resolve())
            palace.require(not any(dbpath.is_relative_to(x) for x in sources),"database inside source")
            if a.mode=="replay":
                output=Path(a.output).resolve()
                palace.require(not any(output.is_relative_to(x) for x in sources),"output inside source")
        if a.mode!="admit":
            palace.require(dbpath.is_file(),"memory database missing")
        with closing(connect(dbpath)) as db:
            if a.mode=="quarantine":
                quarantine(db,a.id,a.reason)
                return 0
            lean=shutil.which(a.lean) if a.lean else None
            palace.require(not a.lean or lean is not None,"requested Lean not found")
            if lean:
                lean=str(Path(lean).absolute())
            snapshots=topo.bundle_snapshots(a.bundle)
            if a.mode=="admit":
                print(admit(db,snapshots,a.remetheon,lean))
            elif a.mode=="candidates":
                print(palace.encode({"candidate_ids":candidates(db,snapshots,lean),"status":"lookup_hints_only"}).decode())
            else:
                files=replay(db,a.id,snapshots,a.remetheon,lean)
                palace.write_bundle(files,a.output)
                print("Fresh scoped replay matches; scientific status UNASSURED.")
        return 0
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error,subprocess.SubprocessError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
