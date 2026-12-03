"""Explicit v1 bridge for synthetic Palace records to canonical TECT v0.1.

The bridge registers candidate statements and retains declared verdicts as
UNCERTAIN metadata. It never creates passing scientific validation.
"""
import argparse
import base64
from pathlib import Path
import subprocess
import sys
import types

import palace

CORE_COMMIT = "f0a0f42d09b532ae797e0497d8e089f21f7cb2cd"
CORE_SHA256 = "f00f5c34be6d0e2cc107754b46da2f94fd2a2b43a7cf08a86cae4c114dec520e"
AS_OF = "2026-12-03T00:00:00Z"
EXPIRES = "2026-12-04T00:00:00Z"

def load_core(checkout):
    root = Path(checkout).resolve()
    head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                                   text=True, stderr=subprocess.STDOUT, timeout=30).strip()
    palace.require(head == CORE_COMMIT, "canonical checkout revision mismatch")
    path = root / "tect_runtime" / "core.py"
    palace.require(not path.parent.is_symlink(), "symlinked canonical module directory")
    code = palace.read(path)
    palace.require(palace.digest(code) == CORE_SHA256, "canonical core digest mismatch")
    module = types.ModuleType("palace_pinned_tect")
    exec(compile(code, str(path), "exec"), module.__dict__)
    palace.require(module.VERSION == "0.1.0", "unsupported canonical engine version")
    return module

def operation(op, actor, data):
    return {"op": op, "actor": actor, "data": data}

def scenario_from_bundle(bundle, core):
    root = Path(bundle)
    palace.verify(root)
    record_bytes = palace.read(root / "record.json")
    record = palace.decode(record_bytes)
    palace.require(record["basis"] == "synthetic", "v1 bridge accepts synthetic records only")
    record_digest = palace.digest(record_bytes)
    policy = core.policy_default()
    operations = []
    mapping = {}
    for claim in record["claims"]:
        cid = "palace:" + record["record_id"] + ":" + claim["id"]
        mapping[claim["id"]] = cid
        operations.append(operation("register", "author", {
            "id": cid, "statement": "Synthetic Palace declaration: " + claim["statement"].strip(),
            "provenance": ["urn:sha256:" + record_digest], "confidence": 0,
            "assurance_scope": ""}))
        operations.append(operation("transition", "validator", {"claim": cid, "target": "UNVERIFIED"}))
    for ev in record["evidence"]:
        # Do not reclassify an author's verdict as independent validation.
        # Canonical artifact is a metadata envelope, not the original sample.
        metadata = {"adapter_version": 1, "record_sha256": record_digest,
                    "basis": "synthetic", "original_declaration": ev,
                    "timestamp_semantics": "fixed synthetic bridge snapshot, not observation time"}
        content = palace.encode(metadata)
        cid = mapping[ev["claim_id"]]
        operations.append(operation("evidence", "validator", {
            "id": "declaration:" + ev["id"], "claim": cid, "claim_version": 1,
            "kind": "validation", "result": "UNCERTAIN", "source": "urn:sha256:" + ev["sha256"],
            "method": "palace-metadata-import-v1", "run_id": record["record_id"],
            "group": ev["source_group"], "weight": 0, "quality": 0,
            "reliability": 0, "independence": 0, "observed_at": AS_OF, "expires_at": EXPIRES,
            "content_base64": base64.b64encode(content).decode("ascii"),
            "sha256": palace.digest(content)}))
        if ev["verdict"] == "contradicts":
            operations.append(operation("challenge", "adversary", {
                "claim": cid, "id": "declared-conflict:" + ev["id"],
                "reason": "Synthetic record declares contradiction; not independently tested",
                "attack_class": "contradiction_injection"}))
    return {"schema_version": 1, "as_of": AS_OF, "policy": policy, "operations": operations}

def build(bundle, core):
    scenario = scenario_from_bundle(bundle, core)
    controller = core.replay(scenario)
    palace.require(all(e["outcome"] == "PASS" for e in controller.ledger),
                   "canonical engine rejected an adapter operation")
    report = controller.report()
    palace.require(all(c["state"] in ("UNVERIFIED", "CONTESTED")
                       for c in report["state"]["claims"].values()), "unexpected claim promotion")
    palace.require(report["execution_authorized"] is False, "unexpected authorization")
    envelope = {"adapter_version": 1, "core_commit": CORE_COMMIT, "core_sha256": CORE_SHA256,
                "scientific_status": "UNASSURED", "authorization": "NONE",
                "basis": "synthetic", "canonical_report": report}
    files = {"scenario.json": palace.encode(scenario), "report.json": palace.encode(envelope),
             "ledger.json": palace.encode(controller.ledger)}
    files["manifest.json"] = palace.encode({name: palace.digest(data) for name, data in files.items()})
    return files

def verify(bundle, output, core):
    root = Path(output)
    palace.require(root.is_dir() and not root.is_symlink(), "invalid bridge output")
    expected = build(bundle, core)
    actual = list(root.iterdir())
    palace.require(all(p.is_file() and not p.is_symlink() for p in actual), "invalid output entry")
    palace.require({p.name for p in actual} == set(expected), "bridge file set mismatch")
    for name, data in expected.items():
        palace.require(palace.read(root / name) == data, "bridge replay mismatch: " + name)
    return True

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("run", "verify"))
    p.add_argument("--bundle", required=True)
    p.add_argument("--core", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args(argv)
    try:
        core = load_core(args.core)
        if args.mode == "run":
            output = Path(args.output).resolve()
            palace.require(not output.is_relative_to(Path(args.bundle).resolve()) and
                           not output.is_relative_to(Path(args.core).resolve()),
                           "output must be outside input and canonical checkout")
            palace.write_bundle(build(args.bundle, core), output)
        else:
            verify(args.bundle, args.output, core)
        print("Canonical synthetic replay complete; scientific status UNASSURED.")
        return 0
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print("Blocked: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
