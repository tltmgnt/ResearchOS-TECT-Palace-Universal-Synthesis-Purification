import os
from pathlib import Path
import tempfile
import unittest

import palace
import release_rehearsal as release
import tect_bridge


@unittest.skipUnless(os.environ.get("PALACE_CANONICAL_CORE"), "canonical checkout not configured")
class ReleaseRehearsalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = tect_bridge.load_core(os.environ["PALACE_CANONICAL_CORE"])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "release"
        self.report = release.run(self.root, self.core)

    def test_full_rehearsal_and_read_only_replay(self):
        before = release.inventory(self.root)
        self.assertEqual(release.verify(self.root, self.core), self.report)
        self.assertEqual(release.inventory(self.root), before)
        self.assertEqual(self.report["scientific_status"], "UNASSURED")
        self.assertEqual(self.report["authorization"], "NONE")
        self.assertEqual(self.report["components"]["upstream_federation"], "not_executed")
        self.assertEqual(len(self.report["pinned_sources"]), 8)

    def test_external_manifest_digest(self):
        digest = palace.digest((self.root / "release-manifest.json").read_bytes())
        self.assertEqual(release.verify(self.root, self.core, digest), self.report)
        with self.assertRaisesRegex(ValueError, "external manifest digest mismatch"):
            release.verify(self.root, self.core, "0" * 64)

    def test_manifest_detects_tamper(self):
        (self.root / "release.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "manifest mismatch"):
            release.verify(self.root, self.core)

    def test_rewritten_manifest_does_not_hide_report_tamper(self):
        (self.root / "tect" / "report.json").write_text("{}")
        (self.root / "release-manifest.json").write_bytes(palace.encode(release.inventory(self.root)))
        with self.assertRaises(ValueError):
            release.verify(self.root, self.core)

    def test_existing_output_rejected(self):
        with self.assertRaises(FileExistsError):
            release.run(self.root, self.core)


if __name__ == "__main__":
    unittest.main()
