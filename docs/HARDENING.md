# Phase VII — Release hardening

## Dependency metadata

All eight pinned upstream pyproject.toml blobs were fetched from their exact source revisions and recorded in dependency-metadata.lock.json. Six declare no mandatory project runtime dependencies (explicit empty list or omitted dependencies); two declare cryptography>=43,<47 and numpy>=1.26,<3 respectively. Build requirements and optional requirements are separate. These are declared ranges, not resolved package versions, verified wheels, or a complete dependency closure.

With previously prepared trusted checkouts:

    python -m dependency_audit --checkouts /path/to/checkouts

The command checks the source revision and existing synthetic fixture pins, checks package metadata bytes and parses TOML without executing upstream code or installing anything. Missing or changed metadata blocks the audit. Installed environments, transitive dependency resolution and full upstream execution remain outstanding.

## External software evaluation

A separate reviewer can supply a JSON record with schema_version 1, study_id, implementation_commit (40 lowercase hex characters), reviewer_label and observations. Each observation has case (unique identifier), expected_integrity_valid (boolean), accepted (booleans for accept_all, manifest_only and full_replay), and evidence_sha256 (64 lowercase hex characters). All three methods must have results on each case. Use held-out software fixtures and retain the original evidence separately.

    python -m external_evaluation observations.json report.json

The scorer does not run cases, inspect the referenced evidence, verify commit identity, or authenticate reviewer independence. It computes descriptive counts and denominator-aware rates from declarations. No independent observations have been supplied in this development phase.

## Separately retained manifest digest

Obtain the SHA-256 of the generated release-manifest.json through a trusted separate channel and retain it outside the release directory. Then:

    python -m release_rehearsal verify --core /path/to/ResearchOs --output runs/release --expected-manifest-sha256 DIGEST

The additional check detects differences relative to the externally supplied digest; it does not establish identity or authenticity if the digest comes from the same untrusted source. Existing verification without the optional digest remains supported.

This phase remains synthetic research-assurance software. No physical process control, scientific acceptance or operational authorization is provided.
