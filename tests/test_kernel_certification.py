"""Tests of exact certificate binding; only opt-in tests execute actual Lean."""
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import evidence_topology as topo
import palace
import proof_memory
import remetheon_bridge as bridge


class KernelReportContractTests(unittest.TestCase):
    def setUp(self):
        self.manifest={"cases":[{"id":"component_0"}]}
        names=["MathOS.TECTX.GraphCertificates.component_0"+s
               for s in ("_cycles_exact","_basis_independent")]
        self.report={
            "ok":True,"kernel_checked":True,
            "formal_status":"LEAN_KERNEL_CHECKED_EXACT_FINITE_GRAPH_CYCLE_SPACES",
            "formal_theorem_count":2,"transitive_axioms":{n:[] for n in names},
            "manifest_sha256":palace.digest(json.dumps(self.manifest,sort_keys=True,separators=(",",":")).encode()),
            "lean_version":"Lean (version 4.14.0, test fixture)",
            "mathematical_theorem_certification":False,
            "scientific_claims_closed":[],"closed_conjecture_obligations":[]}
        # This fabricated report tests only field validation, never kernel truth.

    def test_exact_contract_fixture(self):
        bridge.validate_kernel_report(self.manifest,self.report)

    def test_wrong_theorem_inventory(self):
        self.report["transitive_axioms"]={"unrelated.one":[],"unrelated.two":[]}
        with self.assertRaisesRegex(ValueError,"exact subject"):
            bridge.validate_kernel_report(self.manifest,self.report)

    def test_wrong_subject(self):
        self.report["manifest_sha256"]="0"*64
        with self.assertRaises(ValueError):
            bridge.validate_kernel_report(self.manifest,self.report)

    def test_axiom_rejected(self):
        self.report["transitive_axioms"][next(iter(self.report["transitive_axioms"]))]=["sorryAx"]
        with self.assertRaises(ValueError):
            bridge.validate_kernel_report(self.manifest,self.report)

    def test_no_scientific_promotion(self):
        self.report["scientific_claims_closed"]=["fictional claim"]
        with self.assertRaises(ValueError):
            bridge.validate_kernel_report(self.manifest,self.report)

    def test_wrong_version_and_preflight_rejected(self):
        for key,value in (("lean_version","Lean (version 4.15.0, fixture)"),
                          ("kernel_checked",False),("formal_status","NOT_RUN")):
            with self.subTest(key=key):
                row=copy.deepcopy(self.report)
                row[key]=value
                with self.assertRaises(ValueError):
                    bridge.validate_kernel_report(self.manifest,row)


@unittest.skipUnless(os.environ.get("PALACE_LEAN") and os.environ.get("PALACE_REMETHEON"),
                     "actual Lean and pinned REMETHEON checkout required")
class ActualKernelTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.lean=os.environ["PALACE_LEAN"]
        self.checkout=os.environ["PALACE_REMETHEON"]
        bundle=self.root/"demo"
        palace.demo(bundle)
        self.snapshots=topo.bundle_snapshots(bundle)

    def test_actual_graph_certificates(self):
        files=bridge.build(self.snapshots,self.checkout,self.lean)
        report=palace.decode(files["upstream-report.json"])
        self.assertEqual(report["formal_theorem_count"],6)
        self.assertTrue(report["kernel_checked"])
        self.assertIn("certificate.lean",files)
        self.assertEqual(palace.digest(files["certificate.lean"]),report["generated_lean_sha256"])
        obligations=proof_memory.obligations(files)
        states={x["id"]:x["status"] for x in obligations["obligations"]}
        self.assertEqual(states["kernel"],"kernel_replay_passed")
        self.assertEqual(states["whole_graph"],"not_established")
        self.assertEqual(states["science"],"not_established")

    def test_actual_false_cycle_statement_rejected(self):
        # A fixed Boolean cycle valuation: a four-edge cycle has even
        # incidence at every vertex when all four edges are selected.
        # The negative control wrongly concludes the first edge is false.
        base="import Init\nset_option warningAsError true\n"
        premise="(Bool.xor true true = false)"
        for result,expected in (("true = true",True),("true = false",False)):
            source=base+"theorem PalacePhaseXVBooleanControl : "+premise+" → "+result+" := by decide\n"
            path=self.root/"Control.lean"
            path.write_text(source,encoding="utf-8")
            run=subprocess.run([self.lean,str(path)],cwd=self.root,capture_output=True,
                               text=True,timeout=30,check=False)
            if expected:
                self.assertEqual(run.returncode,0,run.stdout+run.stderr)
            else:
                self.assertNotEqual(run.returncode,0)
                self.assertIn("error:",run.stdout+run.stderr)
                self.assertIn("decide",run.stdout+run.stderr)


if __name__=="__main__":
    unittest.main()
