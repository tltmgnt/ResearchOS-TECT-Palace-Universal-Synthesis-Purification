import tempfile
from pathlib import Path
import unittest

import mathematical_release as release
import palace
import release_rehearsal as base


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        for name in release.TOP-{"release-manifest.json"}:
            if name.endswith((".json",".sqlite")):
                (self.root/name).write_bytes(b"fixture")
            else:
                (self.root/name).mkdir()
        self.seal()

    def seal(self):
        (self.root/"release-manifest.json").write_bytes(palace.encode(base.inventory(self.root)))

    def test_inventory_and_external_digest(self):
        raw=palace.read(self.root/"release-manifest.json")
        self.assertEqual(release.check_inventory(self.root,palace.digest(raw)),base.inventory(self.root))
        with self.assertRaisesRegex(ValueError,"external manifest"):
            release.check_inventory(self.root,"0"*64)

    def test_changed_bytes(self):
        (self.root/"release.json").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError,"manifest mismatch"):
            release.check_inventory(self.root)

    def test_extra_entry_even_if_resealed(self):
        (self.root/"extra").mkdir()
        self.seal()
        with self.assertRaisesRegex(ValueError,"unexpected unified"):
            release.check_inventory(self.root)

    def test_component_exact_replay(self):
        path=self.root/"topology"
        (path/"report.json").write_bytes(b"original")
        release.exact_files(path,{"report.json":b"original"})
        with self.assertRaisesRegex(ValueError,"replay mismatch"):
            release.exact_files(path,{"report.json":b"changed"})

    def test_no_preflight_substitute(self):
        with self.assertRaisesRegex(ValueError,"actual Lean required"):
            release.run(self.root/"new",None,None,None,None)
        self.assertFalse((self.root/"new").exists())


if __name__=="__main__":
    unittest.main()
