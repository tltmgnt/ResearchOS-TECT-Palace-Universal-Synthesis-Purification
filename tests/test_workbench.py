import json
from contextlib import closing
from pathlib import Path
import tempfile
import unittest

import palace
import workbench as w


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.path=self.root/"work.sqlite"
        self.db=w.connect(self.path)
        self.addCleanup(self.db.close)
        self.bundle=self.root/"demo"
        palace.demo(self.bundle)

    def modified(self):
        record,files=w.captured(self.bundle)
        record["claims"][0]["statement"]="Revised fictional statement"
        evidence={e["id"]:files["evidence/"+e["id"]+".bin"] for e in record["evidence"]}
        out=self.root/"modified"
        palace.write_bundle(palace.build(palace.encode(record),evidence),out)
        return out

    def test_restart_and_export(self):
        self.assertEqual(w.save(self.db,self.bundle,0),1)
        with closing(w.connect(self.path)) as db:
            self.assertEqual(w.verify_history(db,"demo-v1"),1)
            target=self.root/"export"
            w.export(db,"demo-v1",1,target)
            self.assertTrue(palace.verify(target))
            self.assertEqual((target/"manifest.json").read_bytes(),(self.bundle/"manifest.json").read_bytes())

    def test_revision_history_and_stale_write(self):
        w.save(self.db,self.bundle,0)
        target=self.modified()
        with self.assertRaisesRegex(ValueError,"stale"):
            w.save(self.db,target,0)
        self.assertEqual(w.save(self.db,target,1),2)
        self.assertEqual(w.verify_history(self.db,"demo-v1"),2)
        _,old=w.load(self.db,"demo-v1",1)
        _,new=w.load(self.db,"demo-v1",2)
        self.assertNotEqual(old["record.json"],new["record.json"])

    def test_duplicate_snapshot(self):
        w.save(self.db,self.bundle,0)
        with self.assertRaisesRegex(ValueError,"identical"):
            w.save(self.db,self.bundle,1)
        self.assertEqual(w.verify_history(self.db,"demo-v1"),1)

    def test_review_chain_and_dashboard_escaping(self):
        w.save(self.db,self.bundle,0)
        self.assertEqual(w.review(self.db,"demo-v1",1,"reviewer-a","<script>bad</script>","challenge"),1)
        self.assertEqual(w.review(self.db,"demo-v1",1,"reviewer-b","Fictional question","question"),2)
        self.assertEqual(w.verify_history(self.db,"demo-v1"),1)
        output=self.root/"dashboard.html"
        w.dashboard(self.db,output)
        page=output.read_text()
        self.assertIn("UNASSURED",page)
        self.assertIn("&lt;script&gt;",page)
        self.assertNotIn("<script>",page)
        self.assertIn("Fictional question",page)

    def test_review_tamper(self):
        w.save(self.db,self.bundle,0)
        w.review(self.db,"demo-v1",1,"reviewer-a","Fictional note","comment")
        with self.db:
            self.db.execute("UPDATE reviews SET note='modified'")
        with self.assertRaisesRegex(ValueError,"review chain"):
            w.verify_history(self.db,"demo-v1")

    def test_artifact_tamper(self):
        w.save(self.db,self.bundle,0)
        with self.db:
            self.db.execute("UPDATE artifacts SET data=? WHERE name='report.json'",(b"{}",))
        with self.assertRaisesRegex(ValueError,"snapshot mismatch"):
            w.verify_history(self.db,"demo-v1")

    def test_non_synthetic_rejected(self):
        record,files=w.captured(self.bundle)
        record["basis"]="declared_observation"
        evidence={e["id"]:files["evidence/"+e["id"]+".bin"] for e in record["evidence"]}
        target=self.root/"observation"
        palace.write_bundle(palace.build(palace.encode(record),evidence),target)
        with self.assertRaisesRegex(ValueError,"synthetic"):
            w.save(self.db,target,0)

    def test_review_cannot_approve(self):
        w.save(self.db,self.bundle,0)
        with self.assertRaisesRegex(ValueError,"disposition"):
            w.review(self.db,"demo-v1",1,"reviewer-a","Fictional approval","approve")

if __name__=="__main__":
    unittest.main()
