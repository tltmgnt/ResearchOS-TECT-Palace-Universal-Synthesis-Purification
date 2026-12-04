"""Synthetic credential and custody rehearsal; offline, no actual identities or control."""
import argparse
import hmac
import html
from pathlib import Path
import sys

import digital_shadow
import lab_evidence
import palace

DOMAIN = b"palace-rc23-custody-v1\x00"
MAX_EVENTS = 250
ZERO = "0" * 64


def sha(value):
    palace.require(isinstance(value, str) and palace.SHA.fullmatch(value), "invalid digest")
    return value


def registry(raw):
    doc = palace.decode(raw)
    palace.fields(doc, "schema_version basis actors")
    palace.require(type(doc["schema_version"]) is int and doc["schema_version"] == 1
                   and doc["basis"] == "synthetic", "synthetic registry required")
    actors = lab_evidence.registry(doc["actors"], "id role test_key_hex")
    keys = set()
    for actor in actors.values():
        palace.require(actor["role"] in ("custodian", "reviewer"), "invalid role")
        key = sha(actor["test_key_hex"])
        palace.require(key not in keys, "duplicate test credential")
        keys.add(key)
    return actors


def signature(body, actor):
    return hmac.new(bytes.fromhex(actor["test_key_hex"]), DOMAIN + palace.encode(body),
                    "sha256").hexdigest()


def event_digest(event):
    return palace.digest(palace.encode(event))


def validate(source, credentials, ledger_bytes, checkpoint_bytes):
    original = palace.decode(source)
    report = digital_shadow.analyze(source)
    palace.require(original["reviews"] == [], "unsigned source reviews prohibited")
    actors = registry(credentials)
    source_sha = palace.digest(source)
    registry_sha = palace.digest(credentials)
    ledger = palace.decode(ledger_bytes)
    palace.fields(ledger, "schema_version basis source_sha256 registry_sha256 events")
    palace.require(type(ledger["schema_version"]) is int and ledger["schema_version"] == 1
                   and ledger["basis"] == "synthetic", "synthetic ledger required")
    palace.require(ledger["source_sha256"] == source_sha and ledger["registry_sha256"] == registry_sha,
                   "ledger context mismatch")
    checkpoint = palace.decode(checkpoint_bytes)
    palace.fields(checkpoint, "schema_version source_sha256 registry_sha256 event_count head_sha256")
    palace.require(type(checkpoint["schema_version"]) is int and checkpoint["schema_version"] == 1
                   and checkpoint["source_sha256"] == source_sha
                   and checkpoint["registry_sha256"] == registry_sha, "checkpoint context mismatch")
    events = ledger["events"]
    palace.require(isinstance(events, list) and 0 < len(events) <= MAX_EVENTS,
                   "invalid event count")
    palace.require(type(checkpoint["event_count"]) is int and checkpoint["event_count"] == len(events),
                   "checkpoint event count mismatch")
    sha(checkpoint["head_sha256"])
    previous = ZERO
    last_time = None
    snapshots = report["timeline"]
    findings = {f["id"]: f for f in report["findings"]}
    captured = set()
    custodian = None
    pending = None
    reviews = []
    history = []
    for index, event in enumerate(events, 1):
        palace.fields(event, "seq previous_sha256 source_sha256 registry_sha256 actor_id occurred_at action payload mac")
        palace.require(type(event["seq"]) is int and event["seq"] == index, "invalid event sequence")
        palace.require(event["previous_sha256"] == previous, "broken custody chain")
        palace.require(event["source_sha256"] == source_sha and event["registry_sha256"] == registry_sha,
                       "event context mismatch")
        actor_id = palace.identifier(event["actor_id"])
        palace.require(actor_id in actors, "unknown actor")
        actor = actors[actor_id]
        body = {k: v for k, v in event.items() if k != "mac"}
        palace.require(hmac.compare_digest(sha(event["mac"]), signature(body, actor)),
                       "invalid event authentication")
        when = lab_evidence.timestamp(event["occurred_at"])
        palace.require(last_time is None or when > last_time, "event times must increase")
        action, payload = event["action"], event["payload"]
        if pending is not None:
            palace.require(action == "accept_transfer", "transfer must be accepted next")
        if action == "capture":
            palace.fields(payload, "snapshot_id snapshot_sha256")
            palace.require(actor["role"] == "custodian", "capture requires custodian")
            palace.require(custodian is None or custodian == actor_id, "not current custodian")
            palace.require(len(captured) < len(snapshots), "extra capture")
            expected = snapshots[len(captured)]
            palace.require(payload["snapshot_id"] == expected["id"]
                           and payload["snapshot_sha256"] == expected["sha256"], "snapshot binding mismatch")
            palace.require(when >= lab_evidence.timestamp(expected["captured_at"]), "capture event predates snapshot")
            captured.add(expected["id"])
            custodian = actor_id
        elif action == "offer_transfer":
            palace.fields(payload, "recipient_id")
            target = palace.identifier(payload["recipient_id"])
            palace.require(custodian == actor_id and target != actor_id
                           and target in actors and actors[target]["role"] == "custodian",
                           "invalid transfer participants")
            pending = (actor_id, target, event_digest(event))
        elif action == "accept_transfer":
            palace.fields(payload, "offer_sha256")
            palace.require(pending is not None and actor_id == pending[1]
                           and payload["offer_sha256"] == pending[2], "invalid transfer acceptance")
            custodian = actor_id
            pending = None
        elif action == "review":
            palace.fields(payload, "finding_id finding_sha256 disposition note")
            fid = payload["finding_id"]
            palace.require(actor["role"] == "reviewer" and custodian is not None,
                           "review requires separate reviewer role")
            palace.require(isinstance(fid, str) and fid in findings, "unknown finding")
            finding = findings[fid]
            palace.require(finding["snapshot_id"] in captured and
                           payload["finding_sha256"] == finding["finding_sha256"], "uncaptured or stale finding")
            palace.require(payload["disposition"] in ("comment", "question", "challenge"),
                           "approval and closure prohibited")
            palace.string(payload["note"])
            reviews.append({"id": "event-" + str(index), "finding_id": fid,
                            "expected_finding_sha256": finding["finding_sha256"],
                            "reviewer_label": actor_id, "disposition": payload["disposition"],
                            "note": payload["note"]})
        else:
            raise ValueError("unknown custody action")
        previous = event_digest(event)
        last_time = when
        history.append({"seq": index, "actor_id": actor_id, "role": actor["role"],
                        "action": action, "event_sha256": previous, "occurred_at": event["occurred_at"],
                        "current_custodian": custodian})
    palace.require(pending is None and len(captured) == len(snapshots), "incomplete custody ledger")
    palace.require(hmac.compare_digest(previous, checkpoint["head_sha256"]), "checkpoint head mismatch")
    derived = palace.encode({**original, "reviews": reviews})
    reviewed = digital_shadow.analyze(derived)
    result = {"schema_version": 1, "basis": "synthetic", "scenario_id": report["scenario_id"],
              "source_sha256": source_sha, "registry_sha256": registry_sha,
              "ledger_sha256": palace.digest(ledger_bytes), "checkpoint_sha256": palace.digest(checkpoint_bytes),
              "head_sha256": previous, "event_count": len(events), "current_custodian": custodian,
              "authenticated_test_review_count": len(reviews), "history": history,
              "findings": reviewed["findings"], "counts": reviewed["counts"],
              "scientific_status": "UNASSURED", "release_disposition": "HOLD", "authorization": "NONE",
              "credential_scope": "public_synthetic_hmac_test_keys_only",
              "limitations": ["Public fixture keys authenticate test events only, not actual people.",
                              "Shared-key HMAC provides no nonrepudiation or independent timestamp.",
                              "Checkpoint comparison requires a separately trusted retained copy.",
                              "No live data, equipment access, approval, closure or authorization."]}
    return result, derived


def demo_ledger(source, credentials):
    """Create a deterministic test ledger, never a production signing service."""
    report = digital_shadow.analyze(source)
    actors = registry(credentials)
    palace.require(set(actors) == {"demo-custodian-a", "demo-custodian-b", "demo-reviewer"},
                   "expected fixture actors")
    source_sha, registry_sha = palace.digest(source), palace.digest(credentials)
    events = []
    def append(actor, when, action, payload):
        body = {"seq": len(events) + 1, "previous_sha256": event_digest(events[-1]) if events else ZERO,
                "source_sha256": source_sha, "registry_sha256": registry_sha, "actor_id": actor,
                "occurred_at": when, "action": action, "payload": payload}
        events.append({**body, "mac": signature(body, actors[actor])})
    for snap in report["timeline"]:
        append("demo-custodian-a", snap["captured_at"], "capture",
               {"snapshot_id": snap["id"], "snapshot_sha256": snap["sha256"]})
    append("demo-custodian-a", "2025-02-05T00:00:00Z", "offer_transfer",
           {"recipient_id": "demo-custodian-b"})
    append("demo-custodian-b", "2025-02-05T00:00:01Z", "accept_transfer",
           {"offer_sha256": event_digest(events[-1])})
    f = report["findings"][0]
    append("demo-reviewer", "2025-02-05T00:00:02Z", "review",
           {"finding_id": f["id"], "finding_sha256": f["finding_sha256"],
            "disposition": "question", "note": "Fictional credential-bound review."})
    ledger = palace.encode({"schema_version": 1, "basis": "synthetic", "source_sha256": source_sha,
                            "registry_sha256": registry_sha, "events": events})
    checkpoint = palace.encode({"schema_version": 1, "source_sha256": source_sha, "registry_sha256": registry_sha,
                                "event_count": len(events), "head_sha256": event_digest(events[-1])})
    validate(source, credentials, ledger, checkpoint)
    return ledger, checkpoint


def render(report):
    esc = lambda v: html.escape(str(v), quote=True)
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'><title>RC23 custody</title>",
             "<h1>Synthetic custody and supervision</h1><p>UNASSURED / HOLD / NONE</p>",
             "<p>Public test credentials only. No real identity authentication.</p>",
             "<p>Current custodian: " + esc(report["current_custodian"]) + "</p>",
             "<p>Checkpoint head: " + esc(report["head_sha256"]) + "</p><h2>Custody events</h2><ol>"]
    parts.extend("<li>" + esc(e["occurred_at"]) + " — " + esc(e["actor_id"]) +
                 " — " + esc(e["action"]) + "</li>" for e in report["history"])
    parts.append("</ol><h2>Open findings</h2><ul>")
    parts.extend("<li>" + esc(f["id"]) + " — " + esc(f["review_state"]) + " — OPEN</li>"
                 for f in report["findings"])
    parts.append("</ul><h2>Limitations</h2><ul>")
    parts.extend("<li>" + esc(v) + "</li>" for v in report["limitations"])
    return "\n".join(parts + ["</ul></html>"]).encode()


def build(source, credentials, ledger, checkpoint):
    report, derived = validate(source, credentials, ledger, checkpoint)
    files = {"source.json": source, "ledger.json": ledger, "checkpoint.json": checkpoint,
             "report.json": palace.encode(report), "report.html": render(report)}
    files.update({"shadow/" + k: v for k, v in digital_shadow.build(derived).items()})
    files["manifest.json"] = palace.encode({k: palace.digest(v) for k, v in files.items()})
    return files


def verify(source, credentials, ledger, checkpoint, output):
    expected = build(source, credentials, ledger, checkpoint)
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
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    demo = sub.add_parser("demo")
    demo.add_argument("source")
    demo.add_argument("credentials")
    demo.add_argument("output")
    for mode in ("run", "verify"):
        cmd = sub.add_parser(mode)
        for name in ("source", "credentials", "ledger", "checkpoint", "output"):
            cmd.add_argument(name)
    args = parser.parse_args(argv)
    try:
        source, credentials = palace.read(Path(args.source)), palace.read(Path(args.credentials))
        if args.mode == "demo":
            ledger, checkpoint = demo_ledger(source, credentials)
            palace.write_bundle({"ledger.json": ledger, "checkpoint.json": checkpoint}, args.output)
        else:
            ledger, checkpoint = palace.read(Path(args.ledger)), palace.read(Path(args.checkpoint))
            if args.mode == "run":
                palace.write_bundle(build(source, credentials, ledger, checkpoint), args.output)
            else:
                verify(source, credentials, ledger, checkpoint, args.output)
        print("Synthetic custody operation; UNASSURED / HOLD / NONE.")
        return 0
    except (ValueError, OSError, TypeError, KeyError, RecursionError) as exc:
        print("Blocked: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
