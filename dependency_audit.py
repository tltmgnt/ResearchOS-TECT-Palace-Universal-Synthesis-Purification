"""Read-only declared dependency metadata inventory for pinned synthetic sources."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib

import federation
import palace

def load_lock():
    data = palace.decode(palace.read(Path(__file__).with_name("dependency-metadata.lock.json")))
    palace.fields(data, "schema_version scope repositories")
    palace.require(type(data["schema_version"]) is int and data["schema_version"] == 1, "metadata schema mismatch")
    pins = federation.load_pins()
    rows = data["repositories"]
    palace.require(set(rows) == set(pins), "metadata lock coverage mismatch")
    for name, row in rows.items():
        palace.fields(row, "commit pyproject_blob")
        palace.require(row["commit"] == pins[name], "metadata/source revision mismatch")
        palace.require(isinstance(row["pyproject_blob"], str) and re.fullmatch(r"[0-9a-f]{40}",row["pyproject_blob"]), "invalid metadata blob")
    return rows

def describe(raw):
    data = tomllib.loads(raw.decode("utf-8"))
    project = data["project"]
    build = data["build-system"]
    dynamic = project.get("dynamic", [])
    return {"package": project["name"], "version": project.get("version"),
            "requires_python": project.get("requires-python"),
            "runtime_requirements": None if "dependencies" in dynamic else project.get("dependencies", []),
            "build_requirements": build["requires"],
            "optional_requirements": project.get("optional-dependencies", {}),
            "dynamic_fields": dynamic}

def inspect(checkouts):
    root = Path(checkouts).resolve()
    pins = federation.load_pins()
    metadata = load_lock()
    rows = {}
    for key, spec in federation.SPECS.items():
        name = spec[0]
        row = {"repository": name, "commit": pins[name], "status": "blocked"}
        try:
            federation.check_source(spec, root, pins)
            path = root / name / "pyproject.toml"
            raw = palace.read(path)
            palace.require(federation.blob_id(path) == metadata[name]["pyproject_blob"], "package metadata drift")
            # Check the exact bytes used for parsing as well.
            import hashlib
            blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            palace.require(blob == metadata[name]["pyproject_blob"], "package metadata changed during read")
            row.update(describe(raw))
            row["status"] = "declared_metadata_matches"
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            row["reason"] = str(exc)
        rows[key] = row
    return {"schema_version": 1, "scope": "declared package metadata; no imports or installs",
            "software_status": "metadata_matches" if all(r["status"] == "declared_metadata_matches" for r in rows.values()) else "blocked",
            "resolved_dependency_lock": "not_established",
            "installed_environment": "not_evaluated",
            "scientific_status": "UNASSURED", "authorization": "NONE", "components": rows}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkouts", required=True)
    args = p.parse_args(argv)
    try:
        report = inspect(args.checkouts)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["software_status"] == "metadata_matches" else 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("Blocked: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
