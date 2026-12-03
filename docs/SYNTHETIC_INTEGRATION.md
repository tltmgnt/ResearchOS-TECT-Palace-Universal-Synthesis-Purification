# Phase IX — Synthetic software integration

The predecessor Phase VIII source audit and offline assurance workflows completed successfully (PR #7, runs 47208072501 and 47208072373). This establishes that the eight pinned checkouts and their fixture and package metadata checks passed at that revision. It does not establish successful upstream example execution.

Phase IX configures a separate CI workflow for the eight existing fixed synthetic software examples and their verifiers. It does not add any physical modeling, laboratory procedures, equipment interfaces, target-specific methods, or scientific optimization.

## Dependency environment

The workflow targets CPython 3.12 on Linux x86_64 only. Six source examples have no declared mandatory project runtime dependencies and receive separate empty virtual environments. Two require runtime wheels. The committed requirements files pin the selected versions and SHA-256 values for four wheels (NumPy, cryptography, cffi and pycparser). Hashes were transcribed from the corresponding PyPI release file details:

- https://pypi.org/project/numpy/2.2.6/
- https://pypi.org/project/cryptography/46.0.7/
- https://pypi.org/project/cffi/2.0.0/
- https://pypi.org/project/pycparser/2.22/

CI downloads binary wheels with required hashes and prepares separate environments from the local wheelhouse without installing upstream projects or building package source. Installed distribution versions are checked against the selected runtime pins and the recorded bootstrap distribution inventory. The Python patch version and OS are recorded but are not binary-hash locked. These selections are not a security audit or a portable lock across other platforms.

## Evidence

The workflow runs the existing federation's fixed commands only, then checks the retained artifact manifest. It retains environment metadata and federation artifacts, including failures when available. A separate source-only audit remains unchanged. A passing run confirms software execution on the CI platform, not independent scientific evidence. The runner is not a network or process sandbox; no laboratory credentials or equipment are configured. Review source and environment trust before any local execution.

## Remaining gates

Phase IX execution and wheel installation must be confirmed by actual CI results. A resolved environment for other platforms, independent software observations, authenticated reviewer custody, publication and scientific validation remain outstanding. A failed or missing run cannot be counted as a passed acceptance gate. All scientific statuses remain UNASSURED and authorization NONE.
