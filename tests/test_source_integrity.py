import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import federation


class SourceIntegrityTests(unittest.TestCase):
    def test_lock_covers_all_components(self):
        pins = federation.load_pins()
        self.assertEqual(set(pins), {spec[0] for spec in federation.SPECS.values()})
        self.assertEqual(len(pins), 8)

    def test_missing_sources_block_preflight(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = federation.preflight(tmp)
            self.assertEqual(report["software_status"], "blocked")
            self.assertEqual(report["scientific_status"], "UNASSURED")
            self.assertEqual(report["authorization"], "NONE")
            self.assertTrue(all(x["status"] == "blocked" for x in report["components"].values()))

    def test_synthetic_git_repository_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp).resolve()
            root = checkout / "fixture"
            root.mkdir()
            def git(*args):
                return subprocess.check_output(["git", "-C", str(root), *args],
                                               stderr=subprocess.STDOUT, text=True).strip()
            git("init")
            git("config", "user.name", "Synthetic Test")
            git("config", "user.email", "synthetic@example.invalid")
            path = root / "sample.txt"
            path.write_bytes(b"synthetic software-only fixture")
            git("add", "sample.txt")
            git("commit", "-m", "fixture")
            head = git("rev-parse", "HEAD")
            spec = ("fixture", {"sample.txt": federation.blob_id(path)}, [])
            self.assertEqual(federation.check_source(spec, checkout, {"fixture": head})["commit"], head)
            with self.assertRaisesRegex(ValueError, "source revision mismatch"):
                federation.check_source(spec, checkout, {"fixture": "0" * 40})
            wrong = ("fixture", {"sample.txt": "0" * 40}, [])
            with self.assertRaisesRegex(ValueError, "fixture drift"):
                federation.check_source(wrong, checkout, {"fixture": head})
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "uncommitted"):
                federation.check_source(spec, checkout, {"fixture": head})

    def test_manifest_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "target"
            target.write_text("synthetic")
            try:
                (root / "alias").symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            with self.assertRaisesRegex(ValueError, "symlink"):
                federation.inventory(root)


if __name__ == "__main__":
    unittest.main()
