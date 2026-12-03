from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import federation
import synthetic_envs as envs


class SyntheticEnvironmentTests(unittest.TestCase):
    def test_lock_scope_and_versions(self):
        self.assertEqual(set(envs.LOCKS), {"biology_records", "idealized_materials"})
        self.assertTrue(set(envs.LOCKS) <= set(federation.SPECS))
        for filename, expected in envs.LOCKS.values():
            path = Path(envs.__file__).with_name("locks") / filename
            parsed = {}
            for line in path.read_text().splitlines():
                if line.strip() and not line.startswith("#"):
                    m = re.fullmatch(r"([a-z0-9-]+)==([0-9.]+) --hash=sha256:([0-9a-f]{64})", line)
                    self.assertIsNotNone(m)
                    self.assertNotIn(m[1], parsed)
                    parsed[m[1]] = m[2]
            self.assertEqual(parsed, expected)

    def test_unsupported_platform_fails_before_execution(self):
        with patch.object(envs, "supported", return_value=False):
            with self.assertRaisesRegex(ValueError, "only CPython"):
                envs.prepare("missing", "missing", "missing", "missing")

    def test_missing_checkout_fails_before_environment_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(envs, "supported", return_value=True):
                with self.assertRaisesRegex(ValueError, "source preflight blocked"):
                    envs.prepare(root/"sources", root/"envs", root, root/"output")
            self.assertFalse((root/"envs").exists())
            self.assertFalse((root/"output").exists())

    def test_duplicate_package_metadata_rejected(self):
        with patch.object(envs, "command", return_value='[["Some_Package","1"],["some-package","1"]]'):
            with self.assertRaisesRegex(ValueError, "duplicate"):
                envs.installed("unused")

    def test_inventory_normalizes_package_names(self):
        with patch.object(envs, "command", return_value='[["Some_Package","1"]]'):
            self.assertEqual(envs.installed("unused"), {"some-package":"1"})


if __name__ == "__main__":
    unittest.main()
