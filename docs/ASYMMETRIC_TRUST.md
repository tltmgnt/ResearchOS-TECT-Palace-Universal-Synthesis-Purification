# Phase XL — Asymmetric evidence trust (RC24 development)

Provisional stacked extension of RC23 commit 1a64cb753d4510343716674a8ea47743b0345f39. RC23 offline tests passed on Python 3.11–3.13 (175 total in the inspected 3.12 run; ten custody methods). Inherited mathematical verification remains a separate acceptance gate. HOLD / UNASSURED / NONE.

## Runtime

Python 3.11+ and a trusted OpenSSL 3.x executable on PATH supporting Ed25519 pkeyutl -rawin. This introduces an external tool requirement for RC24 and its tests, not a Python package dependency. Verification fails closed if OpenSSL is absent or fails. Standard RFC 8410 DER key envelopes are used; cryptographic operations are performed by OpenSSL, not by custom arithmetic. Use a reviewed local environment. No network access or equipment control.

    python -m asymmetric_trust demo fixtures/digital_shadow/synthetic.json fixtures/asymmetric_trust/public_test_seeds.json runs/trust-input
    python -m asymmetric_trust run fixtures/digital_shadow/synthetic.json runs/trust-input/trust.json runs/trust-input/revocations.json runs/trust-input/ledger.json runs/trust-input/checkpoint.json runs/trust-input/anchor.json runs/trust-report
    python -m asymmetric_trust verify fixtures/digital_shadow/synthetic.json runs/trust-input/trust.json runs/trust-input/revocations.json runs/trust-input/ledger.json runs/trust-input/checkpoint.json runs/trust-input/anchor.json runs/trust-report
    python -m unittest discover -s tests -p test_asymmetric_trust.py -v

Open runs/trust-report/report.html. Retain the anchor and trust registry separately from the generated ledger and report; the demo creates all inputs solely to rehearse the trust contract. No output path may already exist.

## Trust contract

The registry contains unique actor identifiers, distinct raw Ed25519 public keys, validity intervals and four disjoint roles: custodian, reviewer, revocation_authority, checkpoint_witness. There must be exactly one authority and witness. The public fixture signing seeds are intentionally known and must never be used for real security. They are used only by the demo signing helpers, not by the verifier. The public-key registry and source are byte-bound by SHA-256.

Each custody event has a consecutive sequence number, previous signed-event digest, source and registry digests, actor, declared UTC time, action, and payload. Separate domain prefixes bind canonical Palace JSON bodies for event, revocation and checkpoint signatures. Capture, two-party transfer, and finding-bound comment/question/challenge retain the RC23 semantics. No unsigned source review, approval or closure is accepted. The RC24 implementation independently implements the state checks rather than replacing the earlier HMAC module.

The separate revocation authority signs a registry-bound revocation snapshot with issued_at, expires_at and unique revoked actor entries. The verifier checks the snapshot at an explicit evaluation_at from the externally retained anchor. Every participating credential must be within its validity interval at its signed action time and at evaluation. Conservative fail-closed policy: any credential revoked as of evaluation is rejected for the entire reviewed ledger, even for earlier events; a retired unused credential is permitted. This avoids pretending that self-declared event times establish historical validity. No online revocation lookup, historical timestamp validation, certificate issuance, or live expiry clock is supplied.

The separate checkpoint witness signs the exact source, registry, revocation snapshot and ledger byte digests, event count, chain head and declared checkpoint time. Events cannot postdate the checkpoint; the checkpoint must fall within the revocation snapshot and evaluation window. The externally retained anchor pins source, registry, revocation and checkpoint byte digests and evaluation time; stale or replaced material is rejected relative to that trusted anchor. The verifier does not authenticate the anchor itself. Replacing the anchor and trust policy together defeats rollback protection. Independent witness here means distinct test role/key, not an independent institution.

## Fixture and verification

The fixture uses six publicly reproducible test identities: two custodians, active reviewer, retired unused reviewer, revocation authority, checkpoint witness. The deterministic demo produces five custody events, one revoked unused credential, one reviewer question and six open findings. The output contains public verification inputs, report.json, HTML, derived RC22/Palace bundles and manifest; no private fixture seeds are copied. Verification reconstructs exact bytes and rejects extra files, directories and symlinks.

Fourteen regression methods cover valid operation, event/checkpoint/revocation signature tampering, role separation, revoked historical signer rejection, expiry, rewritten and truncated chains against retained anchor, approval prohibition, duplicate public keys, signature domain separation, replay/tampering and deterministic fixture generation. Current-head CI must establish results.

## Boundary

No production PKI, actual authenticated identities, secure key storage, trusted clock, external notarization, independent witness organization, real laboratory data, operational approval or scientific validation is provided. Public test keys demonstrate signature mechanics only. Deployment requires independently provisioned keys, a reviewed trust and revocation lifecycle, independently retained anchor storage and qualified review. No mathematical release integration or gate waiver.
