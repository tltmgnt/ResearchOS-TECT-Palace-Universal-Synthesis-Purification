from contextlib import closing
from pathlib import Path
import tempfile
import unittest

import evidence_topology as topo
import palace
import workbench


class EvidenceTopologyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.bundle = self.root / "demo"
        palace.demo(self.bundle)

    def test_demo_projection_invariants(self):
        graph, report = topo.analyze(topo.bundle_snapshots(self.bundle))
        full = report["full_graph"]
        ev = report["evidence_projection"]
        self.assertEqual((full["vertices"],full["undirected_edges"],full["beta0"],full["beta1"]),(18,18,1,1))
        self.assertEqual((ev["vertices"],ev["undirected_edges"],ev["beta0"],ev["beta1"]),(17,15,3,1))
        self.assertEqual(len(graph["edges"]),18)
        self.assertEqual(report["scientific_status"],"UNASSURED")
        self.assertEqual(report["authorization"],"NONE")

    def test_missing_gates_and_contradiction(self):
        _,report = topo.analyze(topo.bundle_snapshots(self.bundle))
        self.assertEqual(len(report["gates"]),9)
        self.assertEqual(sum(g["state"]=="not_established" for g in report["gates"]),8)
        gate = next(g for g in report["gates"] if g["state"]=="contradicted")
        self.assertEqual(gate["evidence_count"],2)
        self.assertEqual(gate["support_source_label_count"],1)
        self.assertEqual(gate["independence"],"not_established")
        self.assertEqual(len(report["shared_source_labels"]),1)

    def test_reused_bytes_under_two_labels(self):
        obj,files = workbench.captured(self.bundle)
        raw = b"Fictional software record only"
        obj["evidence"] = [
            {"id":key,"claim_id":"protein","gate":"purity_evidence","source_group":group,
             "sha256":palace.digest(raw),"verdict":"supports"}
            for key,group in (("a","alpha"),("b","beta"))]
        target = self.root / "duplicate"
        palace.write_bundle(palace.build(palace.encode(obj),{"a":raw,"b":raw}),target)
        _,report=topo.analyze(topo.bundle_snapshots(target))
        gate=next(g for g in report["gates"] if g["state"]=="declared_support")
        self.assertEqual(gate["support_source_label_count"],2)
        self.assertEqual(gate["support_distinct_digest_count"],1)
        self.assertEqual(len(report["reused_digests"]),1)
        self.assertEqual(gate["independence"],"not_established")

    def test_temporal_graph_and_reviews(self):
        dbpath=self.root/"history.sqlite"
        with closing(workbench.connect(dbpath)) as db:
            workbench.save(db,self.bundle,0)
            workbench.review(db,"demo-v1",1,"reviewer","Fictional question","question")
            workbench.review(db,"demo-v1",1,"reviewer","Fictional challenge","challenge")
            obj,files=workbench.captured(self.bundle)
            obj["claims"][0]["statement"]="Revised fictional statement"
            target=self.root/"revision"
            evidence={e["id"]:files["evidence/"+e["id"]+".bin"] for e in obj["evidence"]}
            palace.write_bundle(palace.build(palace.encode(obj),evidence),target)
            workbench.save(db,target,1)
        graph,report=topo.analyze(topo.history_snapshots(dbpath,"demo-v1"))
        relations=[e["relation"] for e in graph["edges"]]
        self.assertEqual(relations.count("previous_revision"),1)
        self.assertEqual(relations.count("same_claim_id_previous"),3)
        self.assertEqual(relations.count("previous_review"),1)
        self.assertEqual(relations.count("reviews_revision"),2)
        self.assertEqual(len(report["reused_digests"]),2)
        self.assertEqual(report["independent_verification"],"not_established")

    def test_graph_type_and_dangling_validation(self):
        g=topo.Graph()
        a=g.node("a","claim")
        b=g.node("b","gate")
        g.edge(a,"requires_gate",b)
        with self.assertRaisesRegex(ValueError,"invalid typed"):
            g.edge(b,"requires_gate",a)
        with self.assertRaisesRegex(ValueError,"dangling"):
            g.edge(a,"requires_gate","absent")

    def test_exact_replay_and_tamper(self):
        snapshots=topo.bundle_snapshots(self.bundle)
        self.assertEqual(topo.build(snapshots),topo.build(snapshots))
        target=self.root/"topology"
        palace.write_bundle(topo.build(snapshots),target)
        self.assertTrue(topo.verify(snapshots,target))
        (target/"graph.json").write_text("{}")
        with self.assertRaisesRegex(ValueError,"replay mismatch"):
            topo.verify(snapshots,target)

    def test_non_synthetic_blocked(self):
        obj,files=workbench.captured(self.bundle)
        obj["basis"]="declared_observation"
        target=self.root/"observation"
        ev={e["id"]:files["evidence/"+e["id"]+".bin"] for e in obj["evidence"]}
        palace.write_bundle(palace.build(palace.encode(obj),ev),target)
        with self.assertRaisesRegex(ValueError,"synthetic"):
            topo.bundle_snapshots(target)

    def test_tampered_bundle_blocked(self):
        (self.bundle/"evidence"/"e1.bin").write_text("changed")
        with self.assertRaises(ValueError):
            topo.bundle_snapshots(self.bundle)

    def test_missing_database_not_created(self):
        path=self.root/"missing.sqlite"
        with self.assertRaises(ValueError):
            topo.history_snapshots(path,"demo-v1")
        self.assertFalse(path.exists())


if __name__=="__main__":
    unittest.main()
