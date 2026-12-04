"""Offline, synthetic-only digital shadow: observe and review, never control."""
import argparse
import html
from pathlib import Path
import sys

import lab_evidence
import palace

MAX_SNAPSHOTS = 10
MAX_REVIEWS = 200
REGISTRIES = ("instruments", "calibrations", "measurements")


def analyze(source):
    palace.require(len(source) <= palace.MAX_BYTES, "scenario too large")
    scenario = palace.decode(source)
    palace.fields(scenario, "schema_version basis scenario_id snapshots reviews")
    palace.require(type(scenario["schema_version"]) is int and scenario["schema_version"] == 1,
                   "unsupported schema")
    palace.require(scenario["basis"] == "synthetic", "synthetic scenarios only")
    palace.identifier(scenario["scenario_id"])
    snapshots = scenario["snapshots"]
    palace.require(isinstance(snapshots, list) and 2 <= len(snapshots) <= MAX_SNAPSHOTS,
                   "expected 2–10 snapshots")
    seen = set()
    previous = None
    timeline = []
    findings = {}
    for snap in snapshots:
        palace.fields(snap, "id captured_at data")
        sid = palace.identifier(snap["id"])
        palace.require(sid not in seen, "duplicate snapshot id")
        seen.add(sid)
        captured = lab_evidence.timestamp(snap["captured_at"])
        data = snap["data"]
        payload = palace.encode(data)
        report = lab_evidence.validate(payload)
        sha = palace.digest(payload)
        palace.require(all(lab_evidence.timestamp(m["measured_at"]) <= captured
                           for m in report["measurements"]), "measurement after snapshot capture")
        if previous is not None:
            palace.require(captured > previous["captured"], "snapshot times not increasing")
            palace.require((data["record_id"], data["source_label"]) ==
                           (previous["data"]["record_id"], previous["data"]["source_label"]),
                           "snapshot identity changed")
        local = []

        def add(kind, registry, key, before, after):
            fid = ":".join((sid, registry, key, kind))
            finding = {"id": fid, "snapshot_id": sid, "kind": kind, "registry": registry,
                       "entry_id": key, "before": before, "after": after,
                       "previous_snapshot_sha256": previous["sha"] if previous else None,
                       "snapshot_sha256": sha}
            local.append(finding)
            findings[fid] = finding

        if previous is not None:
            for registry in REGISTRIES:
                old = {r["id"]: r for r in previous["data"][registry]}
                new = {r["id"]: r for r in data[registry]}
                for key in sorted(old.keys() | new.keys()):
                    if key not in old:
                        add("added", registry, key, None, new[key])
                    elif key not in new:
                        add("removed", registry, key, old[key], None)
                    elif old[key] != new[key]:
                        add("changed", registry, key, old[key], new[key])
        for row in report["measurements"]:
            if row["calibration_window"] == "outside_declared_window":
                add("calibration_window", "measurements", row["id"], None, row)
        timeline.append({"id": sid, "captured_at": snap["captured_at"],
                         "sha256": sha, "measurement_count": len(report["measurements"]),
                         "finding_ids": [f["id"] for f in local],
                         "software_status": report["software_status"]})
        previous = {"data": data, "captured": captured, "sha": sha}

    reviews = scenario["reviews"]
    palace.require(isinstance(reviews, list) and len(reviews) <= MAX_REVIEWS,
                   "invalid review list")
    review_ids = set()
    review_index = {key: [] for key in findings}
    review_rows = []
    for review in reviews:
        palace.fields(review, "id finding_id expected_finding_sha256 reviewer_label disposition note")
        rid = palace.identifier(review["id"])
        palace.require(rid not in review_ids, "duplicate review id")
        review_ids.add(rid)
        fid = review["finding_id"]
        palace.require(isinstance(fid, str) and fid in findings, "unknown finding")
        digest = palace.digest(palace.encode(findings[fid]))
        palace.require(review["expected_finding_sha256"] == digest, "stale or mismatched review binding")
        palace.identifier(review["reviewer_label"])
        palace.string(review["note"])
        palace.require(review["disposition"] in ("comment", "question", "challenge"),
                       "no review approval or closure permitted")
        review_rows.append(dict(review))
        review_index[fid].append(rid)
    queue = [{**f, "finding_sha256": palace.digest(palace.encode(f)),
              "review_ids": sorted(review_index[key]),
              "review_state": "declared_review_present" if review_index[key] else "awaiting_review",
              "resolution": "OPEN"} for key, f in sorted(findings.items())]
    return {"schema_version": 1, "basis": "synthetic", "scenario_id": scenario["scenario_id"],
            "source_sha256": palace.digest(source), "timeline": timeline, "findings": queue,
            "reviews": sorted(review_rows, key=lambda r: r["id"]),
            "counts": {"snapshots": len(timeline), "findings": len(queue),
                       "awaiting_review": sum(not f["review_ids"] for f in queue),
                       "open_findings": len(queue), "review_declarations": len(review_rows)},
            "scientific_status": "UNASSURED", "authorization": "NONE", "release_disposition": "HOLD",
            "mode": "offline_read_only_synthetic",
            "limitations": ["Snapshots are declared observations of fictional data, not live telemetry.",
                            "Changes are descriptive differences, not faults, predictions or causal inferences.",
                            "No unit conversion, threshold decisions, optimization, device access or execution.",
                            "Review labels are unauthenticated; review does not resolve findings or authorize action."]}


def render(report):
    esc = lambda value: html.escape(str(value), quote=True)
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'>",
             "<meta name='viewport' content='width=device-width, initial-scale=1'>",
             "<title>Synthetic digital shadow</title>",
             "<style>body{font:16px system-ui;margin:2rem;max-width:1100px}table{border-collapse:collapse;width:100%}th,td{padding:.5rem;border:1px solid #bbb;text-align:left}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style>",
             "<h1>Digital shadow laboratory — synthetic only</h1><p>UNASSURED / HOLD / NONE</p>",
             "<p>Scenario: " + esc(report["scenario_id"]) + "</p>",
             "<h2>Snapshot timeline</h2><table><tr><th>Snapshot</th><th>Captured UTC</th><th>Measurements</th><th>Findings</th></tr>"]
    for snap in report["timeline"]:
        parts.append("<tr>" + "".join("<td>" + esc(v) + "</td>" for v in
            (snap["id"], snap["captured_at"], snap["measurement_count"], len(snap["finding_ids"]))) + "</tr>")
    parts.append("</table><h2>Open review queue</h2>")
    for f in report["findings"]:
        parts.append("<details><summary>" + esc(f["id"]) + " — " + esc(f["review_state"]) +
                     "</summary><pre>" + esc(palace.encode(f).decode()) + "</pre></details>")
    parts.append("<h2>Review declarations</h2>")
    for review in report["reviews"]:
        parts.append("<pre>" + esc(palace.encode(review).decode()) + "</pre>")
    parts.append("<h2>Limitations</h2><ul>")
    parts.extend("<li>" + esc(x) + "</li>" for x in report["limitations"])
    parts.append("</ul></html>")
    return "\n".join(parts).encode()


def build(source):
    report = analyze(source)
    files = {"scenario.json": source, "report.json": palace.encode(report), "report.html": render(report)}
    for snap in palace.decode(source)["snapshots"]:
        prefix = "snapshots/" + snap["id"] + "/"
        files.update({prefix + k: v for k, v in lab_evidence.build(palace.encode(snap["data"])).items()})
    files["manifest.json"] = palace.encode({k: palace.digest(v) for k, v in files.items()})
    return files


def run(source_path, output):
    palace.write_bundle(build(palace.read(Path(source_path))), output)
    return True


def verify(source_path, output, expected_manifest_sha256=None):
    source = palace.read(Path(source_path))
    expected = build(source)
    root = Path(output)
    palace.require(root.is_dir() and not root.is_symlink(), "invalid output root")
    files, directories = set(), set()
    for path in root.rglob("*"):
        palace.require(not path.is_symlink(), "symlink in output")
        name = path.relative_to(root).as_posix()
        if path.is_file():
            files.add(name)
        else:
            palace.require(path.is_dir(), "nonregular output entry")
            directories.add(name)
    expected_dirs = {p.as_posix() for name in expected for p in Path(name).parents if p != Path(".")}
    palace.require(files == set(expected) and directories == expected_dirs, "output inventory mismatch")
    for name, data in expected.items():
        palace.require(palace.read(root / name) == data, "replay mismatch: " + name)
    if expected_manifest_sha256 is not None:
        palace.require(palace.digest(expected["manifest.json"]) == expected_manifest_sha256,
                       "external manifest digest mismatch")
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode in ("run", "verify"):
        cmd = sub.add_parser(mode)
        cmd.add_argument("source")
        cmd.add_argument("output")
        if mode == "verify":
            cmd.add_argument("--expected-manifest-sha256")
    args = parser.parse_args(argv)
    try:
        if args.mode == "run":
            run(args.source, args.output)
        else:
            verify(args.source, args.output, args.expected_manifest_sha256)
        print("Synthetic shadow replay; UNASSURED / HOLD / NONE.")
        return 0
    except (ValueError, OSError, TypeError, KeyError, RecursionError) as exc:
        print("Blocked: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
