"""Prepare and audit isolated software-demo environments from a local wheelhouse.

Only fixed public synthetic software examples are in scope. No hardware or
laboratory access, package source builds, or upstream project installation.
"""
import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import venv

import federation
import palace

LOCKS = {
    "biology_records": ("cp312-linux-x86_64-biology-records.txt",
                        {"cryptography": "46.0.7", "cffi": "2.0.0", "pycparser": "2.22"}),
    "idealized_materials": ("cp312-linux-x86_64-materials.txt", {"numpy": "2.2.6"}),
}

def supported():
    return (sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.platform == "linux" and platform.machine() == "x86_64")

def command(python, *args):
    return subprocess.check_output([str(python), "-I", "-B", *args],
                                   text=True, stderr=subprocess.STDOUT, timeout=180)

def installed(python):
    raw = command(python, "-c", "import importlib.metadata as m,json; print(json.dumps([(d.metadata['Name'],d.version) for d in m.distributions()]))")
    rows = json.loads(raw)
    result = {}
    for name, version in rows:
        key = name.lower().replace("_", "-")
        palace.require(key not in result, "duplicate installed distribution")
        result[key] = version
    return result

def prepare(checkouts, envs, wheelhouse, output):
    palace.require(supported(), "only CPython 3.12 Linux x86_64 is supported")
    checkouts, envs, wheelhouse, output = (Path(x).resolve() for x in (checkouts, envs, wheelhouse, output))
    palace.require(not envs.exists() and not output.exists(), "new environment and output paths required")
    palace.require(not envs.is_relative_to(checkouts) and not output.is_relative_to(checkouts)
                   and not output.is_relative_to(envs), "keep source, environment and output trees separate")
    palace.require(wheelhouse.is_dir(), "wheelhouse missing")
    preflight = federation.preflight(checkouts)
    palace.require(preflight["software_status"] == "source_matches", "source preflight blocked")
    from dependency_audit import inspect
    palace.require(inspect(checkouts)["software_status"] == "metadata_matches", "metadata audit blocked")
    output.mkdir(parents=True, exist_ok=False)
    envs.mkdir(parents=True, exist_ok=False)
    rows = {}
    for key, spec in federation.SPECS.items():
        name = spec[0]
        target = envs / name
        config = LOCKS.get(key)
        venv.EnvBuilder(with_pip=bool(config), system_site_packages=False).create(target)
        python = target / "bin" / "python"
        baseline = installed(python)
        expected = dict(baseline)
        lock_digest = None
        if config:
            lock, packages = config
            path = Path(__file__).with_name("locks") / lock
            lock_digest = palace.digest(palace.read(path))
            command(python, "-m", "pip", "--isolated", "install", "--no-index",
                    "--find-links", str(wheelhouse), "--only-binary=:all:",
                    "--require-hashes", "-r", str(path))
            command(python, "-m", "pip", "--isolated", "check")
            expected.update(packages)
        actual = installed(python)
        palace.require(actual == expected, "unexpected installed packages: " + name)
        rows[key] = {"repository": name, "bootstrap_distributions": baseline,
                     "installed_distributions": actual, "runtime_lock_sha256": lock_digest}
    report = {"schema_version": 1, "scope": "fixed synthetic software examples",
              "python": sys.version, "platform": platform.platform(),
              "scientific_status": "UNASSURED", "authorization": "NONE",
              "components": rows,
              "limits": ["Runtime wheels locked for this platform only.",
                         "Python, OS and bootstrap installer are recorded, not binary-hash locked.",
                         "No scientific or operational capability is evaluated."]}
    (output / "environments.json").write_bytes(palace.encode(report))
    return report

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("checkouts", "envs", "wheelhouse", "output"):
        p.add_argument("--"+field, required=True)
    a = p.parse_args(argv)
    try:
        prepare(a.checkouts, a.envs, a.wheelhouse, a.output)
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print("Blocked: "+str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
