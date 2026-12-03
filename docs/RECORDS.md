# Evidence record format (v1)

Use `python -m palace intake record.json evidence/ new-run`. Output must not exist. A record is UTF-8 JSON with exactly these top-level keys:

- schema_version: integer 1
- record_id: identifier (ASCII letters/digits, underscore or hyphen, 1–80 characters, starting with a letter or digit)
- basis: synthetic or declared_observation
- claims: array of 1–100 objects with id, theme, statement
- evidence: array of 0–100 objects with id, claim_id, gate, source_group, sha256, verdict

Themes and their permitted gate names are defined in palace.THEMES. A verdict is supports, contradicts, or inconclusive. A source group is an identifier declared by the record author; multiple groups do not prove independence. For each evidence ID, supply an exact local file named ID.bin in the evidence directory, with its SHA-256 digest in the record. Files are copied, not executed. Use only evidence you have authorization to retain. Do not include confidential data in public GitHub or demo artifacts.

Contradictory declarations take precedence over supportive declarations. Empty or inconclusive gates are not established. No gate or combination of gates promotes a claim to scientific assurance. This is a record system, not a scientific or operational decision engine.

The output contains record.json, report.json, report.html, evidence bytes and manifest.json. Verify reconstructs the report from captured inputs, compares the exact file set and bytes, and detects accidental drift. It does not authenticate authors or detect wholesale replacement of an internally consistent bundle. A failed write may leave a partial directory; use a new directory for retry. The implementation is local and single-user; it is not a sandbox, network service, database or regulated records system.
