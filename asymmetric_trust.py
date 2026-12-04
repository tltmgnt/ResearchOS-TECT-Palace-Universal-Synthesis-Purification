"""Offline Ed25519 trust rehearsal. Public fixture seeds are NOT real credentials."""
import argparse
import html
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import digital_shadow
import evidence_custody
import lab_evidence
import palace

# RFC 8410 DER envelopes for raw Ed25519 keys; OpenSSL performs all cryptography.
PRIVATE_PREFIX = bytes.fromhex("302e020100300506032b657004220420")
PUBLIC_PREFIX = bytes.fromhex("302a300506032b6570032100")
DOMAINS = {kind: ("palace-rc24-" + kind + "-v1").encode() + b"\x00"
           for kind in ("event", "revocations", "checkpoint")}
ROLES = ("custodian", "reviewer", "revocation_authority", "checkpoint_witness")
ZERO = "0" * 64


def hex_bytes(value, size):
    palace.require(isinstance(value, str) and re.fullmatch("[0-9a-f]{" + str(size * 2) + "}", value),
                   "invalid hexadecimal field")
    return bytes.fromhex(value)


def openssl(args):
    # Trusted local executable, no shell, no network, bounded operation.
    result = subprocess.run(["openssl", *args], capture_output=True, timeout=10, check=False)
    palace.require(result.returncode == 0, "OpenSSL operation rejected")
    return result.stdout


def public_key(seed):
    with tempfile.TemporaryDirectory() as tmp:
        key = Path(tmp) / "key.der"
        key.write_bytes(PRIVATE_PREFIX + hex_bytes(seed, 32))
        data = openssl(["pkey", "-inform", "DER", "-in", str(key), "-pubout", "-outform", "DER"])
        palace.require(data.startswith(PUBLIC_PREFIX) and len(data) == len(PUBLIC_PREFIX) + 32,
                       "unexpected Ed25519 public key encoding")
        return data[len(PUBLIC_PREFIX):].hex()


def sign(kind, body, seed):
    """Deterministic fixture signing only; never use publicly known seeds for real data."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        key, message = root / "key.der", root / "message"
        key.write_bytes(PRIVATE_PREFIX + hex_bytes(seed, 32))
        message.write_bytes(DOMAINS[kind] + palace.encode(body))
        sig = openssl(["pkeyutl", "-sign", "-rawin", "-keyform", "DER", "-inkey", str(key),
                       "-in", str(message)])
        palace.require(len(sig) == 64, "unexpected Ed25519 signature length")
        return sig.hex()


def check_signature(kind, signed, key):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        pub, msg, sig = root / "pub.der", root / "message", root / "signature"
        pub.write_bytes(PUBLIC_PREFIX + hex_bytes(key, 32))
        msg.write_bytes(DOMAINS[kind] + palace.encode({k: v for k, v in signed.items() if k != "signature"}))
        sig.write_bytes(hex_bytes(signed["signature"], 64))
        openssl(["pkeyutl", "-verify", "-rawin", "-pubin", "-keyform", "DER", "-inkey", str(pub),
                 "-in", str(msg), "-sigfile", str(sig)])


def digest(value):
    return palace.digest(palace.encode(value))


def version(doc):
    palace.require(type(doc["schema_version"]) is int and doc["schema_version"] == 1,
                   "unsupported schema")


def read_trust(raw):
    doc = palace.decode(raw)
    palace.fields(doc, "schema_version basis actors")
    version(doc)
    palace.require(doc["basis"] == "synthetic", "synthetic trust registry required")
    actors = lab_evidence.registry(doc["actors"], "id role public_key_hex valid_from valid_until")
    keys = set()
    for actor in actors.values():
        palace.require(actor["role"] in ROLES, "invalid role")
        key = actor["public_key_hex"]
        hex_bytes(key, 32)
        palace.require(key not in keys, "duplicate public key across roles")
        keys.add(key)
        palace.require(lab_evidence.timestamp(actor["valid_from"]) < lab_evidence.timestamp(actor["valid_until"]),
                       "invalid key validity interval")
    for role in ("revocation_authority", "checkpoint_witness"):
        palace.require(sum(a["role"] == role for a in actors.values()) == 1, "expected distinct authority role")
    return actors


def validate(source, trust_raw, rev_raw, ledger_raw, checkpoint_raw, anchor_raw):
    original = palace.decode(source)
    shadow = digital_shadow.analyze(source)
    palace.require(original["reviews"] == [], "unsigned source reviews prohibited")
    actors = read_trust(trust_raw)
    source_sha, trust_sha = palace.digest(source), palace.digest(trust_raw)
    rev_sha, checkpoint_sha = palace.digest(rev_raw), palace.digest(checkpoint_raw)
    anchor = palace.decode(anchor_raw)
    palace.fields(anchor, "schema_version source_sha256 trust_sha256 revocations_sha256 checkpoint_sha256 evaluation_at")
    version(anchor)
    palace.require((anchor["source_sha256"], anchor["trust_sha256"], anchor["revocations_sha256"],
                    anchor["checkpoint_sha256"]) == (source_sha, trust_sha, rev_sha, checkpoint_sha),
                   "independently retained anchor mismatch")
    evaluation = lab_evidence.timestamp(anchor["evaluation_at"])

    def actor_for(actor_id, role, when, revoked):
        palace.require(isinstance(actor_id, str) and actor_id in actors, "unknown actor")
        actor = actors[actor_id]
        palace.require(actor["role"] == role, "unauthorized role")
        start, end = lab_evidence.timestamp(actor["valid_from"]), lab_evidence.timestamp(actor["valid_until"])
        palace.require(start <= when < end and start <= evaluation < end, "credential outside validity")
        palace.require(actor_id not in revoked, "credential revoked at evaluation")
        return actor

    rev = palace.decode(rev_raw)
    palace.fields(rev, "schema_version trust_sha256 issuer_id issued_at expires_at entries signature")
    version(rev)
    palace.require(rev["trust_sha256"] == trust_sha, "revocation registry mismatch")
    issued, expires = lab_evidence.timestamp(rev["issued_at"]), lab_evidence.timestamp(rev["expires_at"])
    palace.require(issued <= evaluation < expires, "revocation snapshot not current at evaluation")
    issuer = actor_for(rev["issuer_id"], "revocation_authority", issued, set())
    check_signature("revocations", rev, issuer["public_key_hex"])
    entries = rev["entries"]
    palace.require(isinstance(entries, list) and len(entries) <= len(actors), "invalid revocation list")
    revoked, seen = set(), set()
    for entry in entries:
        palace.fields(entry, "actor_id effective_at reason")
        aid = palace.identifier(entry["actor_id"])
        palace.require(aid in actors and aid not in seen, "unknown or duplicate revocation")
        seen.add(aid)
        palace.string(entry["reason"])
        effective = lab_evidence.timestamp(entry["effective_at"])
        if effective <= evaluation:
            revoked.add(aid)
    palace.require(issuer["id"] not in revoked, "revocation authority revoked")

    cp = palace.decode(checkpoint_raw)
    palace.fields(cp, "schema_version source_sha256 trust_sha256 revocations_sha256 ledger_sha256 event_count head_sha256 witness_id issued_at signature")
    version(cp)
    palace.require((cp["source_sha256"], cp["trust_sha256"], cp["revocations_sha256"], cp["ledger_sha256"]) ==
                   (source_sha, trust_sha, rev_sha, palace.digest(ledger_raw)), "checkpoint context mismatch")
    cp_time = lab_evidence.timestamp(cp["issued_at"])
    palace.require(issued <= cp_time <= evaluation < expires, "checkpoint outside evaluation window")
    witness = actor_for(cp["witness_id"], "checkpoint_witness", cp_time, revoked)
    check_signature("checkpoint", cp, witness["public_key_hex"])
    ledger = palace.decode(ledger_raw)
    palace.fields(ledger, "schema_version basis source_sha256 trust_sha256 events")
    version(ledger)
    palace.require(ledger["basis"] == "synthetic" and ledger["source_sha256"] == source_sha
                   and ledger["trust_sha256"] == trust_sha, "ledger context mismatch")
    events = ledger["events"]
    palace.require(isinstance(events, list) and 0 < len(events) <= evidence_custody.MAX_EVENTS
                   and type(cp["event_count"]) is int and cp["event_count"] == len(events), "checkpoint event count mismatch")
    hex_bytes(cp["head_sha256"], 32)
    previous, last_time, custodian, pending = ZERO, None, None, None
    captured, reviews, history = set(), [], []
    snapshots = shadow["timeline"]
    findings = {f["id"]: f for f in shadow["findings"]}
    for index, event in enumerate(events, 1):
        palace.fields(event, "seq previous_sha256 source_sha256 trust_sha256 actor_id occurred_at action payload signature")
        palace.require(type(event["seq"]) is int and event["seq"] == index
                       and event["previous_sha256"] == previous, "broken custody sequence")
        palace.require(event["source_sha256"] == source_sha and event["trust_sha256"] == trust_sha,
                       "event context mismatch")
        when = lab_evidence.timestamp(event["occurred_at"])
        palace.require((last_time is None or last_time < when) and when <= cp_time,
                       "event time outside ordered checkpoint history")
        action, payload, aid = event["action"], event["payload"], event["actor_id"]
        palace.require(action in ("capture", "offer_transfer", "accept_transfer", "review"), "unknown action")
        role = "reviewer" if action == "review" else "custodian"
        actor = actor_for(aid, role, when, revoked)
        check_signature("event", event, actor["public_key_hex"])
        if pending is not None:
            palace.require(action == "accept_transfer", "transfer must be accepted next")
        if action == "capture":
            palace.fields(payload, "snapshot_id snapshot_sha256")
            palace.require(custodian is None or custodian == aid, "not current custodian")
            palace.require(len(captured) < len(snapshots), "extra capture")
            expected = snapshots[len(captured)]
            palace.require(payload["snapshot_id"] == expected["id"]
                           and payload["snapshot_sha256"] == expected["sha256"], "snapshot binding mismatch")
            palace.require(when >= lab_evidence.timestamp(expected["captured_at"]), "capture predates snapshot")
            captured.add(expected["id"])
            custodian = aid
        elif action == "offer_transfer":
            palace.fields(payload, "recipient_id")
            target = palace.identifier(payload["recipient_id"])
            actor_for(target, "custodian", when, revoked)
            palace.require(custodian == aid and target != aid, "invalid transfer participants")
            pending = (target, digest(event))
        elif action == "accept_transfer":
            palace.fields(payload, "offer_sha256")
            palace.require(pending is not None and aid == pending[0]
                           and payload["offer_sha256"] == pending[1], "invalid transfer acceptance")
            custodian, pending = aid, None
        else:
            palace.fields(payload, "finding_id finding_sha256 disposition note")
            fid = payload["finding_id"]
            palace.require(isinstance(fid, str) and fid in findings and custodian is not None, "unknown finding")
            f = findings[fid]
            palace.require(f["snapshot_id"] in captured and payload["finding_sha256"] == f["finding_sha256"],
                           "uncaptured or stale finding")
            palace.require(payload["disposition"] in ("comment", "question", "challenge"), "approval prohibited")
            palace.string(payload["note"])
            reviews.append({"id": "event-" + str(index), "finding_id": fid,
                            "expected_finding_sha256": f["finding_sha256"], "reviewer_label": aid,
                            "disposition": payload["disposition"], "note": payload["note"]})
        previous, last_time = digest(event), when
        history.append({"seq": index, "actor_id": aid, "role": role, "action": action,
                        "event_sha256": previous, "occurred_at": event["occurred_at"]})
    palace.require(pending is None and len(captured) == len(snapshots), "incomplete custody history")
    palace.require(previous == cp["head_sha256"], "checkpoint head mismatch")
    derived = palace.encode({**original, "reviews": reviews})
    reviewed = digital_shadow.analyze(derived)
    return {"schema_version": 1, "basis": "synthetic", "source_sha256": source_sha,
            "trust_sha256": trust_sha, "revocations_sha256": rev_sha, "checkpoint_sha256": checkpoint_sha,
            "anchor_sha256": palace.digest(anchor_raw), "evaluation_at": anchor["evaluation_at"],
            "algorithm": "Ed25519", "checkpoint_witness": witness["id"], "revocation_authority": issuer["id"],
            "revoked_actor_ids": sorted(revoked), "event_count": len(events), "head_sha256": previous,
            "current_custodian": custodian, "history": history, "counts": reviewed["counts"],
            "findings": reviewed["findings"], "scientific_status": "UNASSURED", "authorization": "NONE",
            "release_disposition": "HOLD", "limitations": [
                "Public synthetic signing seeds do not authenticate real people.",
                "Evaluation time and anchor must be trusted externally; no trusted clock or network lookup.",
                "Conservative revocation rejects any credential revoked at evaluation, including historical events.",
                "No production PKI, key storage, timestamp service, independent institutional witness or physical control."]}, derived


def demo(source, seeds_raw):
    seeds = palace.decode(seeds_raw)
    palace.fields(seeds, "schema_version basis actors")
    version(seeds)
    palace.require(seeds["basis"] == "synthetic", "synthetic seeds only")
    actors = lab_evidence.registry(seeds["actors"], "id role public_test_seed_hex")
    expected = {"demo-a": "custodian", "demo-b": "custodian", "demo-reviewer": "reviewer",
                "demo-retired": "reviewer", "demo-authority": "revocation_authority",
                "demo-witness": "checkpoint_witness"}
    palace.require({key: a["role"] for key, a in actors.items()} == expected, "unexpected demo actors")
    trust = palace.encode({"schema_version": 1, "basis": "synthetic", "actors": [
        {"id": key, "role": a["role"], "public_key_hex": public_key(a["public_test_seed_hex"]),
         "valid_from": "2025-01-01T00:00:00Z", "valid_until": "2025-03-01T00:00:00Z"}
        for key, a in sorted(actors.items())]})
    source_sha, trust_sha = palace.digest(source), palace.digest(trust)

    def signed(kind, body, aid):
        return {**body, "signature": sign(kind, body, actors[aid]["public_test_seed_hex"])}

    rev = palace.encode(signed("revocations", {"schema_version": 1, "trust_sha256": trust_sha,
        "issuer_id": "demo-authority", "issued_at": "2025-02-05T00:00:03Z",
        "expires_at": "2025-02-10T00:00:00Z", "entries": [
            {"actor_id": "demo-retired", "effective_at": "2025-02-01T00:00:00Z", "reason": "Fictional retirement"}]},
        "demo-authority"))
    shadow = digital_shadow.analyze(source)
    events = []

    def append(aid, when, action, payload):
        body = {"seq": len(events) + 1, "previous_sha256": digest(events[-1]) if events else ZERO,
                "source_sha256": source_sha, "trust_sha256": trust_sha, "actor_id": aid,
                "occurred_at": when, "action": action, "payload": payload}
        events.append(signed("event", body, aid))

    for snap in shadow["timeline"]:
        append("demo-a", snap["captured_at"], "capture",
               {"snapshot_id": snap["id"], "snapshot_sha256": snap["sha256"]})
    append("demo-a", "2025-02-05T00:00:00Z", "offer_transfer", {"recipient_id": "demo-b"})
    append("demo-b", "2025-02-05T00:00:01Z", "accept_transfer", {"offer_sha256": digest(events[-1])})
    f = shadow["findings"][0]
    append("demo-reviewer", "2025-02-05T00:00:02Z", "review",
           {"finding_id": f["id"], "finding_sha256": f["finding_sha256"], "disposition": "question",
            "note": "Fictional asymmetric review."})
    ledger = palace.encode({"schema_version": 1, "basis": "synthetic", "source_sha256": source_sha,
                            "trust_sha256": trust_sha, "events": events})
    cp = palace.encode(signed("checkpoint", {"schema_version": 1, "source_sha256": source_sha,
         "trust_sha256": trust_sha, "revocations_sha256": palace.digest(rev), "ledger_sha256": palace.digest(ledger),
         "event_count": len(events), "head_sha256": digest(events[-1]), "witness_id": "demo-witness",
         "issued_at": "2025-02-05T00:00:04Z"}, "demo-witness"))
    anchor = palace.encode({"schema_version": 1, "source_sha256": source_sha, "trust_sha256": trust_sha,
                           "revocations_sha256": palace.digest(rev), "checkpoint_sha256": palace.digest(cp),
                           "evaluation_at": "2025-02-06T00:00:00Z"})
    validate(source, trust, rev, ledger, cp, anchor)
    return {"trust.json": trust, "revocations.json": rev, "ledger.json": ledger,
            "checkpoint.json": cp, "anchor.json": anchor}


def build(source, trust, rev, ledger, cp, anchor):
    report, derived = validate(source, trust, rev, ledger, cp, anchor)
    page = ("<!doctype html><html lang='en'><meta charset='utf-8'><title>RC24 trust</title>"
            "<h1>Synthetic Ed25519 trust rehearsal</h1><p>UNASSURED / HOLD / NONE</p>"
            "<pre>" + html.escape(palace.encode(report).decode()) + "</pre></html>").encode()
    files = {"source.json": source, "trust.json": trust, "revocations.json": rev, "ledger.json": ledger,
             "checkpoint.json": cp, "anchor.json": anchor, "report.json": palace.encode(report), "report.html": page}
    files.update({"shadow/" + k: v for k, v in digital_shadow.build(derived).items()})
    files["manifest.json"] = palace.encode({k: palace.digest(v) for k, v in files.items()})
    return files


def verify(source, trust, rev, ledger, cp, anchor, output):
    expected = build(source, trust, rev, ledger, cp, anchor)
    root = Path(output)
    palace.require(root.is_dir() and not root.is_symlink(), "invalid output root")
    files, dirs = set(), set()
    for path in root.rglob("*"):
        palace.require(not path.is_symlink(), "symlink in output")
        name = path.relative_to(root).as_posix()
        if path.is_file():
            files.add(name)
        else:
            palace.require(path.is_dir(), "nonregular output entry")
            dirs.add(name)
    expected_dirs = {p.as_posix() for name in expected for p in Path(name).parents if p != Path(".")}
    palace.require(files == set(expected) and dirs == expected_dirs, "output inventory mismatch")
    for name, data in expected.items():
        palace.require(palace.read(root / name) == data, "replay mismatch: " + name)
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    cmd = sub.add_parser("demo")
    for name in ("source", "public_test_seeds", "output"):
        cmd.add_argument(name)
    for mode in ("run", "verify"):
        cmd = sub.add_parser(mode)
        for name in ("source", "trust", "revocations", "ledger", "checkpoint", "anchor", "output"):
            cmd.add_argument(name)
    args = parser.parse_args(argv)
    try:
        source = palace.read(Path(args.source))
        if args.mode == "demo":
            palace.write_bundle(demo(source, palace.read(Path(args.public_test_seeds))), args.output)
        else:
            inputs = [source] + [palace.read(Path(getattr(args, name))) for name in
                                 ("trust", "revocations", "ledger", "checkpoint", "anchor")]
            if args.mode == "run":
                palace.write_bundle(build(*inputs), args.output)
            else:
                verify(*inputs, args.output)
        print("Synthetic asymmetric trust rehearsal; UNASSURED / HOLD / NONE.")
        return 0
    except (ValueError, OSError, TypeError, KeyError, RecursionError, subprocess.SubprocessError) as exc:
        print("Blocked: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
