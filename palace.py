"""Offline research record capture and replay. No experimental execution."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import sys

THEMES = {
    "crystal": ("characterization", "uniformity", "independent_reproduction"),
    "protein": ("purity_evidence", "recovery_evidence", "independent_reproduction"),
    "interfaces": ("interface_characterization", "performance_evidence", "independent_reproduction"),
}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}")
SHA = re.compile(r"[0-9a-f]{64}")
MAX_BYTES = 8 * 1024 * 1024

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def encode(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result

def decode(data):
    return json.loads(data, object_pairs_hook=unique_pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError("invalid constant " + x)))

def read(path):
    require(path.is_file() and not path.is_symlink(), "not a regular non-symlink file: " + str(path))
    require(path.stat().st_size <= MAX_BYTES, "file too large: " + str(path))
    data = path.read_bytes()
    require(len(data) <= MAX_BYTES, "file too large")
    return data

def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()), "unexpected or missing fields: " + names)

def identifier(value):
    require(isinstance(value, str) and ID.fullmatch(value), "invalid identifier")
    return value

def string(value):
    require(isinstance(value, str) and 0 < len(value.strip()) <= 2000 and len(value) <= 2000,
            "invalid text")
    return value

def validate(record, evidence):
    fields(record, "schema_version record_id basis claims evidence")
    require(type(record["schema_version"]) is int and record["schema_version"] == 1, "unsupported schema")
    identifier(record["record_id"])
    require(record["basis"] in ("synthetic", "declared_observation"), "invalid evidence basis")
    require(isinstance(record["claims"], list) and 0 < len(record["claims"]) <= 100, "invalid claims")
    require(isinstance(record["evidence"], list) and len(record["evidence"]) <= 100, "invalid evidence")
    claims = {}
    for claim in record["claims"]:
        fields(claim, "id theme statement")
        key = identifier(claim["id"])
        require(key not in claims, "duplicate claim")
        require(isinstance(claim["theme"], str) and claim["theme"] in THEMES, "invalid theme")
        string(claim["statement"])
        claims[key] = claim
    rows = []
    ids = set()
    for ev in record["evidence"]:
        fields(ev, "id claim_id gate source_group sha256 verdict")
        key = identifier(ev["id"])
        require(key not in ids, "duplicate evidence id")
        ids.add(key)
        claim_id = identifier(ev["claim_id"])
        require(claim_id in claims, "dangling claim reference")
        require(ev["gate"] in THEMES[claims[claim_id]["theme"]], "invalid gate for theme")
        identifier(ev["source_group"])
        require(isinstance(ev["sha256"], str) and SHA.fullmatch(ev["sha256"]), "invalid digest")
        require(ev["verdict"] in ("supports", "contradicts", "inconclusive"), "invalid verdict")
        require(key in evidence and digest(evidence[key]) == ev["sha256"], "evidence digest mismatch: " + key)
        rows.append(dict(ev))
    require(set(evidence) == ids, "unexpected evidence")
    result = []
    for key, claim in claims.items():
        gates = []
        for gate in THEMES[claim["theme"]]:
            relevant = [e for e in rows if e["claim_id"] == key and e["gate"] == gate]
            groups = sorted({e["source_group"] for e in relevant if e["verdict"] == "supports"})
            conflicts = [e["id"] for e in relevant if e["verdict"] == "contradicts"]
            state = ("contradicted" if conflicts else
                     "declared_support" if groups else "not_established")
            gates.append({"gate": gate, "state": state, "declared_source_groups": groups,
                          "contradictions": conflicts, "independent_verification": "not_evaluated"})
        result.append({**claim, "gates": gates, "scientific_status": "UNASSURED"})
    return {"schema_version": 1, "record_id": record["record_id"], "basis": record["basis"],
            "software_status": "structurally_valid", "scientific_status": "UNASSURED",
            "authorization": "NONE", "claims": result,
            "limitations": ["Digests establish byte consistency, not authenticity.",
                            "Source groups and verdicts are declarations, not proven independence.",
                            "No scientific or operational acceptance is computed."]}

def render(report):
    esc = lambda v: html.escape(str(v), quote=True)
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'>",
             "<meta name='viewport' content='width=device-width,initial-scale=1'>",
             "<title>Palace research record</title>",
             "<style>body{font:16px system-ui;max-width:900px;margin:2rem auto;padding:1rem;color:#192b3d}section{border:1px solid #b7c5d3;border-radius:8px;padding:1rem;margin:1rem 0}li{margin:.5rem 0}h1{color:#213d62}</style>",
             "<h1>ResearchOS / TECT Palace</h1>",
             "<p>Record: " + esc(report["record_id"]) + " | Basis: " + esc(report["basis"]) + "</p>",
             "<p><strong>UNASSURED — no operational authorization</strong></p>"]
    for claim in report["claims"]:
        parts.append("<section><h2>" + esc(claim["theme"]) + " / " + esc(claim["id"]) + "</h2>")
        parts.append("<p>" + esc(claim["statement"]) + "</p><ul>")
        for gate in claim["gates"]:
            parts.append("<li>" + esc(gate["gate"]) + ": <strong>" + esc(gate["state"]) +
                         "</strong>; independent verification not evaluated</li>")
        parts.append("</ul></section>")
    parts.append("<h2>Limitations</h2><ul>")
    parts.extend("<li>" + esc(x) + "</li>" for x in report["limitations"])
    parts.append("</ul></html>")
    return "\n".join(parts).encode()

def build(record_bytes, evidence):
    record = decode(record_bytes)
    report = validate(record, evidence)
    files = {"record.json": record_bytes, "report.json": encode(report), "report.html": render(report)}
    files.update({"evidence/" + key + ".bin": value for key, value in evidence.items()})
    files["manifest.json"] = encode({name: digest(data) for name, data in files.items()})
    return files

def write_bundle(files, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

def intake(record_path, evidence_dir, output):
    record_bytes = read(Path(record_path))
    record = decode(record_bytes)
    require(isinstance(record, dict) and isinstance(record.get("evidence"), list)
            and len(record["evidence"]) <= 100, "invalid evidence list")
    evidence = {}
    root = Path(evidence_dir)
    require(root.is_dir() and not root.is_symlink(), "invalid evidence directory")
    for ev in record["evidence"]:
        require(isinstance(ev, dict), "invalid evidence entry")
        key = identifier(ev.get("id"))
        require(key not in evidence, "duplicate evidence id")
        evidence[key] = read(root / (key + ".bin"))
    write_bundle(build(record_bytes, evidence), output)

def verify(output):
    root = Path(output)
    require(root.is_dir() and not root.is_symlink(), "invalid bundle directory")
    for path in root.rglob("*"):
        require(not path.is_symlink(), "symlink in bundle")
        require(path.is_dir() or path.is_file(), "nonregular bundle entry")
    record_bytes = read(root / "record.json")
    record = decode(record_bytes)
    require(isinstance(record, dict) and isinstance(record.get("evidence"), list)
            and len(record["evidence"]) <= 100, "invalid evidence list")
    evidence = {}
    for ev in record["evidence"]:
        require(isinstance(ev, dict), "invalid evidence entry")
        key = identifier(ev.get("id"))
        require(key not in evidence, "duplicate evidence id")
        evidence[key] = read(root / "evidence" / (key + ".bin"))
    expected = build(record_bytes, evidence)
    actual = set()
    for path in root.rglob("*"):
        require(not path.is_symlink(), "symlink in bundle")
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
        else:
            require(path.is_dir(), "nonregular bundle entry")
    require(actual == set(expected), "bundle file set mismatch")
    for name, data in expected.items():
        require(read(root / name) == data, "bundle replay mismatch: " + name)
    return True

def demo(output):
    evidence = {"e1": b"Fictional characterization record; no physical measurement.\n",
                "e2": b"Fictional review challenge; no physical measurement.\n"}
    record = {"schema_version": 1, "record_id": "demo-v1", "basis": "synthetic",
              "claims": [{"id": theme, "theme": theme,
                          "statement": "Illustrative evidence workflow for " + theme}
                         for theme in THEMES],
              "evidence": [
                  {"id": "e1", "claim_id": "crystal", "gate": "characterization",
                   "source_group": "demo", "sha256": digest(evidence["e1"]), "verdict": "supports"},
                  {"id": "e2", "claim_id": "crystal", "gate": "characterization",
                   "source_group": "demo", "sha256": digest(evidence["e2"]), "verdict": "contradicts"}]}
    write_bundle(build(encode(record), evidence), output)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode in ("demo", "verify"):
        sub.add_parser(mode).add_argument("output")
    run = sub.add_parser("intake")
    run.add_argument("record")
    run.add_argument("evidence")
    run.add_argument("output")
    args = parser.parse_args(argv)
    try:
        if args.mode == "demo":
            demo(args.output)
        elif args.mode == "intake":
            intake(args.record, args.evidence, args.output)
        else:
            verify(args.output)
        print("Software operation completed; scientific status UNASSURED.")
        return 0
    except (ValueError, OSError, TypeError, KeyError, RecursionError) as exc:
        print("Blocked: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
