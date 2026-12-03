# Phase V — Reproducibility benchmark

The benchmark measures software bundle integrity on nine fixed synthetic fixtures. All three methods see the same fixture bytes. No experimental results, protein targets, material growth procedures, or laboratory operations are involved.

## Run

    python -m replay_benchmark run runs/benchmark
    python -m replay_benchmark verify runs/benchmark

Open runs/benchmark/report.html locally. The JSON report contains case-level outcomes, descriptive confusion counts, denominator-aware rates and limitations. Verification regenerates the benchmark and compares all report bytes, including the manifest. A nonmatching full-replay outcome returns exit 1; invalid inputs or report drift return exit 2.

## Fixed protocol

The methods are accept-all (unconditional), manifest-only (file set and digest checking), and full replay (original Palace validation and report reconstruction).

Seven fixtures contain deliberately inconsistent bytes, missing/extra files or inconsistent data with updated manifest entries. Two are internally consistent: the original demo and a completely consistent alternative synthetic record. The latter is deliberately labeled internally valid, because no external source of authenticity is available.

Expected counts (regression expectations, not independent observations):

| Method | Invalid rejected | Invalid accepted | Valid accepted | Valid rejected |
| --- | ---: | ---: | ---: | ---: |
| Accept all | 0 | 7 | 2 | 0 |
| Manifest only | 5 | 2 | 2 | 0 |
| Full replay | 7 | 0 | 2 | 0 |

These cases and labels are authored by the same implementation effort. They are small, fixed and not representative samples; rates are descriptive, not estimates of real-world performance. In particular, every method accepts the consistent replacement; a matching manifest is not authentication and full replay is not proof of scientific truth. The benchmark does not test physical performance, independent reproduction, calibrated confidence or generalizability. It does not benchmark the eight upstream adapters or the canonical controller's scientific semantics.

For independent software evaluation, a separate reviewer should freeze the implementation revision, construct held-out fixtures and expected outcomes independently, retain the full case-level observations and distinguish software consistency from source authenticity. Do not claim independent evaluation from the included tests.

All reports retain UNASSURED scientific status and NONE operational authorization.
