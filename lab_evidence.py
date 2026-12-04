"""Synthetic, offline laboratory evidence intake and replay. No equipment access."""
import argparse
from datetime import datetime
from decimal import Decimal, InvalidOperation
import html
from pathlib import Path
import re
import sys

import palace

MAX_SOURCE = 1024 * 1024
MAX_ROWS = 100
UNITS = {
    "length": ("m", "mm", "um", "nm"),
    "mass": ("kg", "g", "mg"),
    "temperature": ("K", "degC"),
    "dimensionless": ("1", "%"),
}
GATES = {"crystal": "characterization", "protein": "purity_evidence",
         "interfaces": "interface_characterization"}
DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,12})?")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def timestamp(value):
    palace.require(isinstance(value, str) and UTC.fullmatch(value), "expected UTC timestamp")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def number(value):
    palace.require(isinstance(value, str) and DECIMAL.fullmatch(value),
                   "expected bounded decimal string")
    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("invalid decimal") from exc


def registry(rows, keys):
    palace.require(isinstance(rows, list) and 0 < len(rows) <= MAX_ROWS,
                   "invalid registry size")
    result = {}
    for row in rows:
        palace.fields(row, keys)
        key = palace.identifier(row["id"])
        palace.require(key not in result, "duplicate id: " + key)
        result[key] = row
    return result


def validate(source):
    palace.require(len(source) <= MAX_SOURCE, "source too large")
    record = palace.decode(source)
    palace.fields(record, "schema_version basis record_id source_label instruments calibrations measurements")
    palace.require(type(record["schema_version"]) is int and record["schema_version"] == 1,
                   "unsupported schema")
    palace.require(record["basis"] == "synthetic", "only synthetic inputs permitted")
    palace.identifier(record["record_id"])
    palace.identifier(record["source_label"])
    instruments = registry(record["instruments"], "id model serial_label quantities")
    for inst in instruments.values():
        palace.string(inst["model"])
        palace.identifier(inst["serial_label"])
        q = inst["quantities"]
        palace.require(isinstance(q, list) and 0 < len(q) <= len(UNITS)
                       and all(isinstance(x, str) and x in UNITS for x in q)
                       and len(set(q)) == len(q), "invalid instrument quantities")
    calibrations = registry(record["calibrations"], "id instrument_id valid_from valid_until reference_label")
    for cal in calibrations.values():
        palace.require(palace.identifier(cal["instrument_id"]) in instruments,
                       "unknown calibration instrument")
        palace.identifier(cal["reference_label"])
        palace.require(timestamp(cal["valid_from"]) < timestamp(cal["valid_until"]),
                       "invalid calibration interval")
    measurements = registry(record["measurements"],
        "id theme instrument_id calibration_id measured_at quantity unit value standard_uncertainty sample_label")
    rows = []
    for key, row in sorted(measurements.items()):
        palace.require(isinstance(row["theme"], str) and row["theme"] in GATES, "invalid theme")
        inst = instruments.get(palace.identifier(row["instrument_id"]))
        palace.require(inst is not None, "unknown measurement instrument")
        cal = calibrations.get(palace.identifier(row["calibration_id"]))
        palace.require(cal is not None and cal["instrument_id"] == inst["id"],
                       "missing or mismatched calibration")
        quantity = row["quantity"]
        palace.require(isinstance(quantity, str) and quantity in inst["quantities"],
                       "unsupported instrument quantity")
        palace.require(row["unit"] in UNITS[quantity], "unit incompatible with quantity")
        number(row["value"])
        palace.require(number(row["standard_uncertainty"]) >= 0, "negative uncertainty")
        palace.identifier(row["sample_label"])
        measured = timestamp(row["measured_at"])
        in_window = timestamp(cal["valid_from"]) <= measured < timestamp(cal["valid_until"])
        rows.append({**row, "calibration_window": "within_declared_window" if in_window else "outside_declared_window",
                     "independent_review": "not_evaluated", "scientific_status": "UNASSURED"})
    return {"schema_version": 1, "record_id": record["record_id"], "basis": "synthetic",
            "source_label": record["source_label"], "source_sha256": palace.digest(source),
            "instrument_count": len(instruments), "calibration_count": len(calibrations),
            "measurements": rows,
            "software_status": "review_blocked" if any(r["calibration_window"] == "outside_declared_window" for r in rows) else "structurally_valid",
            "scientific_status": "UNASSURED", "authorization": "NONE", "release_disposition": "HOLD",
            "blockers": ["independent_measurement_validation", "instrument_and_calibration_authentication",
                         "uncertainty_method_review", "laboratory_safety_and_authorization"],
            "limitations": ["Fictional measurements only; declared metadata is not authenticated.",
                            "Calibration windows are checked against measurement time, not current validity.",
                            "No unit conversion, uncertainty propagation, scientific acceptance or equipment control."]}


def render(report):
    esc = lambda v: html.escape(str(v), quote=True)
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'>",
             "<title>Synthetic laboratory evidence</title><h1>Laboratory evidence — RC21 development</h1>",
             "<p>UNASSURED / HOLD / NONE — fictional data only</p>",
             "<p>Record: " + esc(report["record_id"]) + "</p>",
             "<p>Source SHA-256: " + esc(report["source_sha256"]) + "</p>",
             "<p>Software status: " + esc(report["software_status"]) + "</p>",
             "<table border='1'><thead><tr><th>ID</th><th>Theme</th><th>Instrument</th><th>Calibration</th><th>Quantity</th><th>Value</th><th>Standard uncertainty</th><th>Unit</th><th>Window</th></tr></thead><tbody>"]
    fields = ("id", "theme", "instrument_id", "calibration_id", "quantity", "value",
              "standard_uncertainty", "unit", "calibration_window")
    for row in report["measurements"]:
        parts.append("<tr>" + "".join("<td>" + esc(row[k]) + "</td>" for k in fields) + "</tr>")
    parts.append("</tbody></table><h2>Review blockers</h2><ul>")
    parts.extend("<li>" + esc(x) + "</li>" for x in report["blockers"] + report["limitations"])
    parts.append("</ul></html>")
    return "\n".join(parts).encode()


def build(source):
    report = validate(source)
    themes = sorted({row["theme"] for row in report["measurements"]})
    evidence = {"lab-" + theme: source for theme in themes}
    record = {"schema_version": 1, "record_id": report["record_id"], "basis": "synthetic",
              "claims": [{"id": theme, "theme": theme,
                          "statement": "Fictional measurement interoperability demonstration for " + theme}
                         for theme in themes],
              "evidence": [{"id": "lab-" + theme, "claim_id": theme, "gate": GATES[theme],
                            "source_group": report["source_label"], "sha256": report["source_sha256"],
                            "verdict": "inconclusive"} for theme in themes]}
    files = {"source.json": source, "report.json": palace.encode(report), "report.html": render(report)}
    files.update({"palace/" + k: v for k, v in palace.build(palace.encode(record), evidence).items()})
    files["manifest.json"] = palace.encode({k: palace.digest(v) for k, v in files.items()})
    return files


def run(source_path, output):
    source = palace.read(Path(source_path))
    palace.write_bundle(build(source), output)
    return True


def verify(source_path, output, expected_manifest_sha256=None):
    source = palace.read(Path(source_path))
    expected = build(source)
    root = Path(output)
    palace.require(root.is_dir() and not root.is_symlink(), "invalid output directory")
    actual = set()
    directories = set()
    for path in root.rglob("*"):
        palace.require(not path.is_symlink(), "symlink in output")
        name = path.relative_to(root).as_posix()
        if path.is_file():
            actual.add(name)
        else:
            palace.require(path.is_dir(), "nonregular output entry")
            directories.add(name)
    expected_dirs = {parent.as_posix() for name in expected for parent in Path(name).parents
                     if parent != Path(".")}
    palace.require(actual == set(expected) and directories == expected_dirs, "output inventory mismatch")
    for name, data in expected.items():
        palace.require(palace.read(root / name) == data, "replay mismatch: " + name)
    if expected_manifest_sha256 is not None:
        palace.require(palace.digest(expected["manifest.json"]) == expected_manifest_sha256,
                       "external manifest digest mismatch")
    palace.verify(root / "palace")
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
        print("Software operation completed; UNASSURED / HOLD / NONE.")
        return 0
    except (ValueError, OSError, TypeError, KeyError, RecursionError) as exc:
        print("Blocked: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
