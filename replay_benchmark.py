"""Matched synthetic software-integrity benchmark; no scientific inference."""
import argparse
import html
import json
from pathlib import Path
import sys
import tempfile

import palace

VERSION = 1
METHODS = ("accept_all", "manifest_only", "full_replay")
# Fixed labels describe software integrity relative to the supplied bundle,
# not authenticity, experimental correctness, or independently observed truth.
CASES = (
    ("clean", True),
    ("evidence_byte_change", False),
    ("report_byte_change", False),
    ("manifest_byte_change", False),
    ("missing_report", False),
    ("extra_file", False),
    ("rewritten_manifest_report", False),
    ("rewritten_manifest_evidence", False),
    ("consistent_replacement", True),
)

def rehash(root):
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p != root / "manifest.json")
    (root / "manifest.json").write_bytes(palace.encode({
        p.relative_to(root).as_posix(): palace.digest(p.read_bytes()) for p in paths
    }))

def fixture(name, root):
    palace.demo(root)
    if name == "clean":
        return
    if name in ("evidence_byte_change", "rewritten_manifest_evidence"):
        (root / "evidence/e1.bin").write_bytes(b"Changed fictional evidence bytes.\n")
    elif name in ("report_byte_change", "rewritten_manifest_report"):
        (root / "report.json").write_bytes(b"{}\n")
    elif name == "manifest_byte_change":
        (root / "manifest.json").write_bytes(b"{}\n")
    elif name == "missing_report":
        (root / "report.html").unlink()
    elif name == "extra_file":
        (root / "extra.txt").write_bytes(b"Unexpected fictional file.\n")
    elif name == "consistent_replacement":
        # A wholly internally consistent replacement is not distinguishable
        # without an external trust anchor. Explicitly a valid integrity case.
        record = palace.decode((root / "record.json").read_bytes())
        record["claims"][0]["statement"] = "Different fictional statement"
        evidence = {e["id"]: (root / "evidence" / (e["id"] + ".bin")).read_bytes()
                    for e in record["evidence"]}
        for path, data in palace.build(palace.encode(record), evidence).items():
            (root / path).write_bytes(data)
    else:
        raise ValueError("unknown benchmark case")
    if name.startswith("rewritten_manifest_"):
        rehash(root)

def manifest_only(root):
    """Explicit baseline: compare manifest bytes and file set, not semantics."""
    claimed = palace.decode(palace.read(root / "manifest.json"))
    actual = {}
    for path in root.rglob("*"):
        palace.require(not path.is_symlink(), "symlink")
        if path.is_file() and path != root / "manifest.json":
            actual[path.relative_to(root).as_posix()] = palace.digest(palace.read(path))
        elif not path.is_dir() and not path.is_file():
            raise ValueError("nonregular entry")
    palace.require(claimed == actual, "manifest mismatch")
    return True

def evaluate(method, root):
    try:
        if method == "accept_all":
            return True
        if method == "manifest_only":
            return manifest_only(root)
        if method == "full_replay":
            return palace.verify(root)
        raise RuntimeError("unknown benchmark method")
    except (ValueError, OSError, TypeError, KeyError):
        return False

def score(rows, method):
    accepted_valid = rejected_valid = accepted_invalid = rejected_invalid = 0
    for row in rows:
        valid, accepted = row["expected_integrity_valid"], row["accepted"][method]
        if valid and accepted:
            accepted_valid += 1
        elif valid:
            rejected_valid += 1
        elif accepted:
            accepted_invalid += 1
        else:
            rejected_invalid += 1
    invalid = accepted_invalid + rejected_invalid
    valid = accepted_valid + rejected_valid
    return {"accepted_valid": accepted_valid, "rejected_valid": rejected_valid,
            "accepted_invalid": accepted_invalid, "rejected_invalid": rejected_invalid,
            "invalid_detection_rate": rejected_invalid / invalid if invalid else None,
            "valid_acceptance_rate": accepted_valid / valid if valid else None}

def run():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, valid in CASES:
            root = Path(tmp) / name
            fixture(name, root)
            rows.append({"case": name, "expected_integrity_valid": valid,
                         "accepted": {m: evaluate(m, root) for m in METHODS}})
    metrics = {m: score(rows, m) for m in METHODS}
    return {"schema_version": VERSION, "basis": "fixed synthetic software fixtures",
            "scientific_status": "UNASSURED", "authorization": "NONE",
            "cases": rows, "metrics": metrics,
            "full_replay_matches_labels": all(r["accepted"]["full_replay"] == r["expected_integrity_valid"] for r in rows),
            "limitations": ["Labels are authored from fixture construction, not independently adjudicated.",
                            "Matched cases are intentionally small and nonrandom; rates are descriptive only.",
                            "A consistent replacement can pass every method; authenticity is not established.",
                            "No experimental, scientific, or operational performance is measured."]}

def render(report):
    esc = lambda v: html.escape(str(v), quote=True)
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'><title>Palace replay benchmark</title>",
             "<meta name='viewport' content='width=device-width,initial-scale=1'>",
             "<style>body{font:16px system-ui;max-width:1000px;margin:2rem auto;padding:1rem}table{border-collapse:collapse;width:100%}th,td{border:1px solid #b8c4d0;padding:.6rem;text-align:left}th{background:#eaf0f6}div{overflow-x:auto}</style>",
             "<h1>Palace software integrity benchmark</h1><p>Synthetic fixtures only. UNASSURED. No authorization.</p>",
             "<div><table><thead><tr><th>Case</th><th>Expected valid</th>" +
             "".join("<th>"+esc(m)+"</th>" for m in METHODS)+"</tr></thead><tbody>"]
    for row in report["cases"]:
        parts.append("<tr><td>"+esc(row["case"])+"</td><td>"+str(row["expected_integrity_valid"])+"</td>"+
                     "".join("<td>"+("Accepted" if row["accepted"][m] else "Rejected")+"</td>" for m in METHODS)+"</tr>")
    parts.append("</tbody></table></div><h2>Descriptive counts</h2><ul>")
    for m in METHODS:
        s=report["metrics"][m]
        parts.append("<li>"+esc(m)+": "+str(s["rejected_invalid"])+" invalid rejected; "+str(s["accepted_invalid"])+" invalid accepted; "+str(s["accepted_valid"])+" valid accepted.</li>")
    parts.append("</ul><h2>Limitations</h2><ul>")
    parts.extend("<li>"+esc(x)+"</li>" for x in report["limitations"])
    parts.append("</ul></html>")
    return "\n".join(parts).encode()

def build():
    report = run()
    files = {"report.json": palace.encode(report), "report.html": render(report)}
    files["manifest.json"] = palace.encode({k:palace.digest(v) for k,v in files.items()})
    return report, files

def verify(output):
    root=Path(output)
    palace.require(root.is_dir() and not root.is_symlink(), "invalid output")
    report, expected=build()
    actual=list(root.iterdir())
    palace.require(all(p.is_file() and not p.is_symlink() for p in actual), "invalid output entry")
    palace.require({p.name for p in actual} == set(expected), "benchmark file set mismatch")
    for name,data in expected.items():
        palace.require(palace.read(root/name)==data, "benchmark replay mismatch: "+name)
    return report

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("run","verify"))
    p.add_argument("output")
    args=p.parse_args(argv)
    try:
        if args.mode=="run":
            report,files=build()
            palace.write_bundle(files,args.output)
        else:
            report=verify(args.output)
        print(json.dumps(report["metrics"],indent=2))
        return 0 if report["full_replay_matches_labels"] else 1
    except (ValueError,OSError,TypeError,KeyError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
