"""Local synthetic research workbench: versioned snapshots and review declarations."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import html
from pathlib import Path
import sqlite3
import sys

import palace

SCHEMA = """
CREATE TABLE IF NOT EXISTS revisions(
 record_id TEXT NOT NULL, version INTEGER NOT NULL, record BLOB NOT NULL,
 bundle_digest TEXT NOT NULL, previous_digest TEXT NOT NULL, created TEXT NOT NULL,
 PRIMARY KEY(record_id,version));
CREATE TABLE IF NOT EXISTS artifacts(
 record_id TEXT NOT NULL, version INTEGER NOT NULL, name TEXT NOT NULL, data BLOB NOT NULL,
 PRIMARY KEY(record_id,version,name),
 FOREIGN KEY(record_id,version) REFERENCES revisions(record_id,version));
CREATE TABLE IF NOT EXISTS reviews(
 record_id TEXT NOT NULL, version INTEGER NOT NULL, seq INTEGER NOT NULL,
 reviewer TEXT NOT NULL, note TEXT NOT NULL, disposition TEXT NOT NULL,
 created TEXT NOT NULL, previous_digest TEXT NOT NULL, digest TEXT NOT NULL,
 PRIMARY KEY(record_id,version,seq),
 FOREIGN KEY(record_id,version) REFERENCES revisions(record_id,version));
PRAGMA user_version=1;
"""

def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version not in (0,1):
        db.close()
        raise ValueError("unsupported workbench schema")
    if version == 0:
        db.executescript(SCHEMA)
    return db

def now():
    return datetime.now(timezone.utc).isoformat()

def bundle_digest(files):
    return palace.digest(palace.encode({k: palace.digest(v) for k,v in files.items()}))

def captured(bundle):
    root = Path(bundle)
    palace.verify(root)
    record = palace.read(root / "record.json")
    obj = palace.decode(record)
    palace.require(obj["basis"] == "synthetic", "workbench accepts synthetic records only")
    ev = {e["id"]: palace.read(root / "evidence" / (e["id"]+".bin")) for e in obj["evidence"]}
    return obj, palace.build(record, ev)

def save(db, bundle, expected_version):
    obj, files = captured(bundle)
    key = obj["record_id"]
    palace.require(type(expected_version) is int and expected_version >= 0, "invalid expected version")
    with db:
        db.execute("BEGIN IMMEDIATE")
        old = db.execute("SELECT version,bundle_digest FROM revisions WHERE record_id=? ORDER BY version DESC LIMIT 1",(key,)).fetchone()
        latest = old["version"] if old else 0
        palace.require(latest == expected_version, "stale expected version")
        if old:
            verify_history(db,key)
        digest = bundle_digest(files)
        palace.require(not old or old["bundle_digest"] != digest, "identical latest snapshot")
        version = latest+1
        db.execute("INSERT INTO revisions VALUES(?,?,?,?,?,?)",(key,version,files["record.json"],digest,old["bundle_digest"] if old else "",now()))
        db.executemany("INSERT INTO artifacts VALUES(?,?,?,?)",[(key,version,n,b) for n,b in files.items()])
    return version

def load(db,key,version):
    palace.identifier(key)
    palace.require(type(version) is int and version > 0,"invalid version")
    row = db.execute("SELECT * FROM revisions WHERE record_id=? AND version=?",(key,version)).fetchone()
    palace.require(row is not None,"revision not found")
    files = {r["name"]:r["data"] for r in db.execute("SELECT name,data FROM artifacts WHERE record_id=? AND version=?",(key,version))}
    obj = palace.decode(row["record"])
    palace.require(obj["record_id"] == key and obj["basis"] == "synthetic","record identity or basis mismatch")
    ev = {e["id"]:files["evidence/"+palace.identifier(e["id"])+".bin"] for e in obj["evidence"]}
    expected = palace.build(row["record"],ev)
    palace.require(files == expected and bundle_digest(files) == row["bundle_digest"],"stored snapshot mismatch")
    return row,files

def review_digest(row):
    return palace.digest(palace.encode({k:row[k] for k in ("record_id","version","seq","reviewer","note","disposition","created","previous_digest")}))

def verify_history(db,key):
    palace.identifier(key)
    rows = db.execute("SELECT version FROM revisions WHERE record_id=? ORDER BY version",(key,)).fetchall()
    palace.require(bool(rows),"record not found")
    previous = ""
    for i,r in enumerate(rows,1):
        palace.require(r["version"] == i,"revision gap")
        row,_ = load(db,key,i)
        palace.require(row["previous_digest"] == previous,"revision linkage mismatch")
        previous = row["bundle_digest"]
        prior = previous
        for j,review in enumerate(db.execute("SELECT * FROM reviews WHERE record_id=? AND version=? ORDER BY seq",(key,i)),1):
            palace.require(review["seq"] == j and review["previous_digest"] == prior and review_digest(review) == review["digest"],"review chain mismatch")
            prior = review["digest"]
    return len(rows)

def review(db,key,version,reviewer,note,disposition):
    palace.identifier(reviewer)
    palace.string(note)
    palace.require(disposition in ("comment","question","challenge"),"invalid disposition")
    with db:
        db.execute("BEGIN IMMEDIATE")
        verify_history(db,key)
        row,_ = load(db,key,version)
        old = db.execute("SELECT seq,digest FROM reviews WHERE record_id=? AND version=? ORDER BY seq DESC LIMIT 1",(key,version)).fetchone()
        item = dict(record_id=key,version=version,seq=old["seq"]+1 if old else 1,reviewer=reviewer,note=note,disposition=disposition,created=now(),previous_digest=old["digest"] if old else row["bundle_digest"])
        item["digest"] = review_digest(item)
        db.execute("INSERT INTO reviews VALUES(:record_id,:version,:seq,:reviewer,:note,:disposition,:created,:previous_digest,:digest)",item)
    return item["seq"]

def export(db,key,version,output):
    verify_history(db,key)
    _,files = load(db,key,version)
    palace.write_bundle(files,output)

def dashboard(db,output):
    esc = lambda s: html.escape(str(s),quote=True)
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Palace workbench</title>",
             "<style>body{font:16px system-ui;max-width:950px;margin:2rem auto;padding:1rem;color:#193047}details{border:1px solid #aab9c8;border-radius:8px;padding:1rem;margin:1rem 0}summary{cursor:pointer;font-weight:bold}li{margin:.4rem 0}</style>",
             "<h1>Palace research workbench</h1><p><strong>Synthetic only. UNASSURED. No operational authorization.</strong></p><p>Expand each record and revision to inspect gates and review declarations.</p>"]
    for k in db.execute("SELECT DISTINCT record_id FROM revisions ORDER BY record_id"):
        key=k[0]
        count=verify_history(db,key)
        parts.append("<details><summary>"+esc(key)+" — "+str(count)+" revisions</summary>")
        for v in range(count,0,-1):
            row,files=load(db,key,v)
            report=palace.decode(files["report.json"])
            parts.append("<details><summary>Revision "+str(v)+" · "+esc(row["created"])+"</summary>")
            for claim in report["claims"]:
                parts.append("<h3>"+esc(claim["theme"])+" / "+esc(claim["id"])+"</h3><p>"+esc(claim["statement"])+"</p><ul>")
                for g in claim["gates"]:
                    parts.append("<li>"+esc(g["gate"])+": "+esc(g["state"])+"</li>")
                parts.append("</ul>")
            parts.append("<h3>Declared reviews</h3><ul>")
            for rev in db.execute("SELECT * FROM reviews WHERE record_id=? AND version=? ORDER BY seq",(key,v)):
                parts.append("<li>"+esc(rev["reviewer"])+" — "+esc(rev["disposition"])+": "+esc(rev["note"])+"</li>")
            parts.append("</ul></details>")
        parts.append("</details>")
    parts.append("<p>Local integrity checks are not authenticated review or scientific validation.</p></html>")
    with Path(output).open("x",encoding="utf-8") as stream:
        stream.write("\n".join(parts))

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    sub=p.add_subparsers(dest="mode",required=True)
    s=sub.add_parser("save");s.add_argument("bundle");s.add_argument("--expected-version",required=True,type=int)
    v=sub.add_parser("verify");v.add_argument("record_id")
    r=sub.add_parser("review");r.add_argument("record_id");r.add_argument("version",type=int);r.add_argument("--reviewer",required=True);r.add_argument("--note",required=True);r.add_argument("--disposition",choices=("comment","question","challenge"),required=True)
    e=sub.add_parser("export");e.add_argument("record_id");e.add_argument("version",type=int);e.add_argument("output")
    d=sub.add_parser("dashboard");d.add_argument("output")
    a=p.parse_args(argv)
    try:
        with closing(connect(a.db)) as db:
            if a.mode=="save": print(save(db,a.bundle,a.expected_version))
            elif a.mode=="verify": print(verify_history(db,a.record_id))
            elif a.mode=="review": print(review(db,a.record_id,a.version,a.reviewer,a.note,a.disposition))
            elif a.mode=="export": export(db,a.record_id,a.version,a.output)
            else: dashboard(db,a.output)
        return 0
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
