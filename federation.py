"""Palace research-assurance pilot: synthetic, offline, review-only.

Runs documented example workflows in separate caller-prepared environments.
No equipment, biological protocols, materials recipes, or scientific acceptance.
"""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys

# Fixture blobs and source revisions are pinned separately. Actual HEADs are recorded.
# Each step is a fixed upstream CLI; no commands are accepted from input records.
SPECS = {
    "interfaces": (
        "ResearchOS-TECT-Atomic-Precision-Synthesis-and-Heterogeneous-Integration",
        {"examples/synthetic-stack.json": "adda7a0a5f043ac1dfbec854473fa6bb479e65f5"},
        [["-m", "researchos_hi", "run", "examples/synthetic-stack.json", "--output", "{out}/bundle"],
         ["-m", "researchos_hi", "verify", "{out}/bundle"]]),
    "biology_records": (
        "ResearchOS-AI-Assisted-Biological-Research-Verification-Reproducibility-infrastructure",
        {"examples/synthetic_record.json": "8d9ab858451576e0be551e567ece3c192b40b5af"},
        [["-m", "researchos_bio", "evaluate", "examples/synthetic_record.json", "--output", "{out}/report.json"],
         ["-m", "researchos_bio", "verify", "examples/synthetic_record.json", "{out}/report.json"]]),
    "idealized_materials": (
        "-Topology-in-Physics-and-Materials-Science",
        {"examples/model.json": "c1754dc9636413ff88b1a611a30cd779de467840",
         "examples/requirements.json": "1783e79a050030014066cbc43b12b047652a1fa5"},
        [["-m", "materials_topology", "analyze", "examples/model.json", "--requirements", "examples/requirements.json", "--output", "{out}/bundle"],
         ["-m", "materials_topology", "verify", "{out}/bundle"]]),
    "molecular_graph": (
        "-Topology-for-Molecular-Structures-and-Chemistry",
        {"examples/reference.json": "61a40797b87431f3fc9dfa79a906ee320618fc8e"},
        [["-m", "molecular_topology", "analyze", "examples/reference.json", "--output", "{out}/bundle"],
         ["-m", "molecular_topology", "verify", "{out}/bundle"]]),
    "calibration": (
        "TruthAI-Uncertainty-and-Calibration",
        {"examples/binary.json": "50311a4f0e3dfda5694c8374769245e77b056476"},
        [["-m", "uncertainty_calibration", "analyze", "examples/binary.json", "--output", "{out}/bundle"],
         ["-m", "uncertainty_calibration", "verify", "{out}/bundle"]]),
    "review": (
        "TruthAI-Human-Review",
        {"examples/review.json": "cc1fc388c410afa779f70a2f939ae7bb8da1adbf"},
        [["-m", "human_review", "analyze", "examples/review.json", "--output", "{out}/bundle"],
         ["-m", "human_review", "verify", "{out}/bundle"]]),
    "manufacturing": (
        "ManufacturingOS",
        {"examples/offline_suite.py": "acac8386fbc4a7d4556c226e809e758a48b8e15c"},
        [["-m", "examples.offline_suite", "--output", "{out}/bundle"],
         ["-m", "examples.offline_suite_integrity", "{out}/bundle"]]),
    "finite_model": (
        "-Topology-for-Computation-and-Formal-Verification",
        {"examples/model.json": "9a5806207dab3943b36b8bc04477ae088319a1d6",
         "examples/requirements.json": "1505d0ca72fa04e02478dbb9b97f188e0386247e"},
        [["-m", "formal_topology", "analyze", "examples/model.json", "--requirements", "examples/requirements.json", "--output", "{out}/bundle"],
         ["-m", "formal_topology", "verify", "{out}/bundle"]]),
}

EXTERNAL_GATES = {
    "crystal": ["measured single-crystal quality and spatial uniformity",
                "independent characterization and repeatability", "substrate compatibility and generality"],
    "protein": ["target-specific safety and scope review",
                "independent purity, recovery and functional characterization",
                "cross-feedstock reproducibility"],
    "interfaces": ["measured interfacial performance and repeatability",
                   "independent verification of transition-zone behavior"],
}

def blob_id(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args],
                                   text=True, stderr=subprocess.STDOUT, timeout=30).strip()

def load_pins():
    lock = json.loads(Path(__file__).with_name("sources.lock.json").read_text(encoding="utf-8"))
    pins = lock["repositories"]
    if lock["schema_version"] != 1 or set(pins) != {spec[0] for spec in SPECS.values()}:
        raise ValueError("source lock coverage mismatch")
    if not all(isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40}", sha) for sha in pins.values()):
        raise ValueError("invalid source revision")
    return pins

def check_source(spec, checkout, pins):
    name, fixtures, _ = spec
    root = checkout / name
    if not root.is_dir() or root.is_symlink():
        raise ValueError("checkout missing or symlinked")
    if git(root, "rev-parse", "--show-toplevel") != str(root.resolve()):
        raise ValueError("not an independent checkout")
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("checkout has uncommitted or untracked changes")
    head = git(root, "rev-parse", "HEAD")
    if head != pins[name]:
        raise ValueError("source revision mismatch: " + head)
    observed = {}
    for path in fixtures:
        item = root / path
        if not item.is_file() or any(p.is_symlink() for p in (item, *item.parents) if p != root.parent):
            raise ValueError("fixture missing or symlinked: " + path)
        observed[path] = blob_id(item)
    if observed != fixtures:
        raise ValueError("reviewed fixture drift")
    return {"commit": head, "fixtures": observed}

def preflight(checkouts):
    """Read-only checkout inspection; does not run upstream code."""
    checkout = Path(checkouts).resolve()
    pins = load_pins()
    rows = {}
    for key, spec in SPECS.items():
        name = spec[0]
        row = {"repository": name, "expected_commit": pins[name], "status": "blocked"}
        try:
            row.update(check_source(spec, checkout, pins))
            row["status"] = "source_matches"
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            row["reason"] = str(exc)
        rows[key] = row
    return {"scope": "source metadata and fixture bytes only",
            "software_status": "source_matches" if all(r["status"] == "source_matches" for r in rows.values()) else "blocked",
            "scientific_status": "UNASSURED", "authorization": "NONE", "components": rows}

def inventory(root):
    hashes = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("symlink in output: " + str(path))
        if path.is_file() and path != root / "manifest.json":
            hashes[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes

def verify(root):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("invalid federation directory")
    if (root / "manifest.json").is_symlink():
        raise ValueError("symlinked manifest")
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if manifest != inventory(root):
        raise ValueError("artifact manifest mismatch")
    return True

def verify_completed(root):
    """Verify retained successful software-run metadata, not execution authenticity."""
    import palace
    root = Path(root)
    verify(root)
    report = palace.decode(palace.read(root / "report.json"))
    palace.fields(report, "schema_version basis scientific_status authorization software_status components external_gates")
    palace.require(type(report["schema_version"]) is int and report["schema_version"] == 1
                   and report["basis"] == "synthetic examples only"
                   and report["scientific_status"] == "UNASSURED"
                   and report["authorization"] == "NONE"
                   and report["software_status"] == "passed", "not a completed synthetic software run")
    palace.require(report["external_gates"] == {
        k: [{"requirement": x, "status": "not_evaluated"} for x in v]
        for k, v in EXTERNAL_GATES.items()}, "external gate mismatch")
    rows = report["components"]
    palace.require(isinstance(rows, dict) and set(rows) == set(SPECS), "component coverage mismatch")
    pins = load_pins()
    for key, (name, fixtures, steps) in SPECS.items():
        row = rows[key]
        palace.fields(row, "repository status steps scientific_status expected_commit commit fixtures")
        palace.require(row["repository"] == name and row["status"] == "software_checks_passed"
                       and row["scientific_status"] == "UNASSURED"
                       and row["expected_commit"] == pins[name] and row["commit"] == pins[name]
                       and row["fixtures"] == fixtures, "component metadata mismatch: " + key)
        observed = row["steps"]
        palace.require(isinstance(observed, list) and len(observed) == len(steps),
                       "step coverage mismatch: " + key)
        for i, step in enumerate(observed):
            palace.fields(step, "args returncode log")
            log = "step-%d.log" % i
            palace.require(step["args"] == steps[i] and type(step["returncode"]) is int
                           and step["returncode"] == 0 and step["log"] == log,
                           "step metadata mismatch: " + key)
            palace.require((root / key / log).is_file(), "missing step log: " + key)
        artifacts = root / key / ("report.json" if key == "biology_records" else "bundle")
        palace.require(artifacts.is_file() if key == "biology_records" else
                       artifacts.is_dir() and any(p.is_file() for p in artifacts.rglob("*")),
                       "missing upstream artifacts: " + key)
    return {"components_checked": len(rows), "steps_checked": sum(len(s[2]) for s in SPECS.values()),
            "software_status": "retained_completion_metadata_matches",
            "scientific_status": "UNASSURED", "authorization": "NONE",
            "execution_authenticity": "not_established"}

def execute(spec, checkout, envdir, out):
    name, fixtures, steps = spec
    root = checkout / name
    row = {"repository": name, "status": "blocked", "steps": [], "scientific_status": "UNASSURED"}
    try:
        pins = load_pins()
        row["expected_commit"] = pins[name]
        row.update(check_source(spec, checkout, pins))
        venv = envdir / name
        python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if not python.is_file() or not (venv / "pyvenv.cfg").is_file():
            raise ValueError("dedicated virtual environment missing")
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        for i, args in enumerate(steps):
            command = [str(python), "-E", "-s", "-B"] + [a.replace("{out}", str(out)) for a in args]
            log = out / ("step-%d.log" % i)
            with log.open("wb") as stream:
                result = subprocess.run(command, cwd=root, env=env, stdout=stream,
                                        stderr=subprocess.STDOUT, timeout=300, check=False)
            row["steps"].append({"args": args, "returncode": result.returncode, "log": log.name})
            if result.returncode:
                raise ValueError("upstream check returned nonzero; inspect log")
        if git(root, "rev-parse", "HEAD") != row["commit"] or git(root, "status", "--porcelain", "--untracked-files=all"):
            raise ValueError("checkout changed during execution")
        row["status"] = "software_checks_passed"
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        row["reason"] = str(exc)
    return row

def run(checkouts, envs, output):
    checkouts, envs, output = (Path(p).resolve() for p in (checkouts, envs, output))
    if output.is_relative_to(checkouts) or output.is_relative_to(envs):
        raise ValueError("output must be outside source and environment trees")
    output.mkdir(parents=True, exist_ok=False)
    rows = {}
    for key, spec in SPECS.items():
        target = output / key
        target.mkdir()
        rows[key] = execute(spec, checkouts, envs, target)
    report = {
        "schema_version": 1,
        "basis": "synthetic examples only",
        "scientific_status": "UNASSURED",
        "authorization": "NONE",
        "software_status": "passed" if all(r["status"] == "software_checks_passed" for r in rows.values()) else "blocked",
        "components": rows,
        "external_gates": {k: [{"requirement": x, "status": "not_evaluated"} for x in v]
                           for k, v in EXTERNAL_GATES.items()},
    }
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (output / "manifest.json").write_text(json.dumps(inventory(output), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    r = sub.add_parser("run")
    r.add_argument("--checkouts", required=True)
    r.add_argument("--envs", required=True)
    r.add_argument("--output", required=True)
    pre = sub.add_parser("preflight")
    pre.add_argument("--checkouts", required=True)
    v = sub.add_parser("verify")
    v.add_argument("output")
    v.add_argument("--require-completed", action="store_true")
    args = p.parse_args()
    try:
        if args.mode == "preflight":
            report = preflight(args.checkouts)
            print(json.dumps(report, indent=2))
            return 0 if report["software_status"] == "source_matches" else 1
        if args.mode == "verify":
            root = Path(args.output)
            if args.require_completed:
                print(json.dumps(verify_completed(root), indent=2))
            else:
                verify(root)
                print("Byte manifest consistent; scientific status unchanged.")
            return 0
        report = run(args.checkouts, args.envs, args.output)
        print(json.dumps(report, indent=2))
        return 0 if report["software_status"] == "passed" else 1
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
