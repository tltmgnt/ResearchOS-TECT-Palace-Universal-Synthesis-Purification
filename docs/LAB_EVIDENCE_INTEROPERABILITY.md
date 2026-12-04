# Phase XXXVII — Read-only laboratory evidence interoperability (RC21 development)

This is a provisional development extension based on RC20 commit b4ef10941c8e3cf39c57676c4dfaad8a07de35e5. Development proceeded before RC20's verification gate was established. It does not waive any kernel, release or scientific acceptance check. No merge, release approval, or laboratory deployment is authorized.

## Run locally

Python 3.11+; standard library and the existing Palace module only.

    python -m lab_evidence run fixtures/lab_evidence/synthetic.json runs/lab-demo
    python -m lab_evidence verify fixtures/lab_evidence/synthetic.json runs/lab-demo
    python -m palace verify runs/lab-demo/palace
    python -m unittest discover -s tests -p test_lab_evidence.py -v

Use a new output directory. Open report.html offline. The command reads only a local input file, writes a new artifact tree, and never connects to instruments, networks or external services. The fixture is fictional, not experimental results. Actual data is out of scope.

## Version 1 data contract

The input is UTF-8 JSON with exactly schema_version, basis (synthetic), record_id, source_label, instruments, calibrations and measurements. Each registry contains 1–100 entries with unique identifiers. Input is bounded to 1 MiB. The exact input bytes, including formatting, are retained and SHA-256 bound.

| Registry | Required fields |
| --- | --- |
| instruments | id, model, serial_label, quantities |
| calibrations | id, instrument_id, valid_from, valid_until, reference_label |
| measurements | id, theme, instrument_id, calibration_id, measured_at, quantity, unit, value, standard_uncertainty, sample_label |

Quantities and unit tokens are restricted to length (m/mm/um/nm), mass (kg/g/mg), temperature (K/degC), and dimensionless (1/%). Values and nonnegative standard uncertainties are bounded decimal strings, not floating-point JSON numbers. Units are checked for compatibility; no conversion or uncertainty propagation is performed. Timestamps must be UTC to whole seconds. The declared calibration interval is half-open [valid_from, valid_until), checked against measurement time. Out-of-window records are retained and explicitly review-blocked; missing or mismatched calibration links are rejected. A date window is not evidence of metrological traceability or instrument performance.

## Outputs and replay

source.json retains the exact input; report.json and report.html show measurement rows, calibration window checks and independent review blockers. The nested palace/ bundle maps each represented theme to an existing evidence gate with an explicitly inconclusive verdict, using the same source bytes. It can be checked with the existing Palace verifier and used in synthetic workbench or topology workflows. It does not establish purity, recovery, material properties or scientific support. manifest.json binds the complete generated file inventory. Verification regenerates every byte from the original source and rejects extra entries, symbolic links, tampering or source drift. An optional separately retained --expected-manifest-sha256 is supported; it is not an authenticated signature or custody guarantee.

The fixture covers three research themes, two fictional instruments, two calibrations, and three measurements including one exactly at the excluded interval endpoint. Regression tests cover deterministic replay, Palace adapter, boundary cases, malformed schemas, dangling references, uncertainty, units, input/output tampering, symlinks, extra inventory and existing output rejection.

## Acceptance boundaries

RC21 is not integrated into or a replacement for the RC20 mathematical release rehearsal. The existing theorem inventory, workflow definitions and audit criteria remain unchanged. This module is a synthetic software interoperability pilot; real instrument format adapters, calibration authenticity, qualified uncertainty evaluation, independent review, secure custody, laboratory safety and deployment authorization remain outstanding. Scientific status UNASSURED; release disposition HOLD; authorization NONE.
