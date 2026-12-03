import os
from pathlib import Path
import tempfile
import unittest

import governed_gap_planning as gp
import palace

class AdvisoryTests(unittest.TestCase):
    def packet(self):
        body={"schema":1,"affected":["kernel_controls","scoped_kernel","memory_replay","release_review"],
              "recommended_action":"review-manually","model_suggestion":None,
              "required_validation":["regression","security","independent-review"],
              "status":"review-required","execution_authorized":False}
        return {"report":body,"sha256":palace.digest(gp.canonical(body))}

    def reseal(self,p):
        p["sha256"]=palace.digest(gp.canonical(p["report"]))

    def test_exact_impact(self):
        self.assertEqual(set(gp.validate_advisory(self.packet(),gp.GRAPH,["kernel_controls"])),
                         {"kernel_controls","scoped_kernel","memory_replay","release_review"})

    def test_missing_impact_rejected_even_with_valid_digest(self):
        p=self.packet()
        p["report"]["affected"].pop()
        self.reseal(p)
        with self.assertRaisesRegex(ValueError,"impact"):
            gp.validate_advisory(p,gp.GRAPH,["kernel_controls"])

    def test_reversed_order_rejected(self):
        p=self.packet()
        p["report"]["affected"].reverse()
        self.reseal(p)
        with self.assertRaisesRegex(ValueError,"dependency order"):
            gp.validate_advisory(p,gp.GRAPH,["kernel_controls"])

    def test_authorization_rejected(self):
        p=self.packet()
        p["report"]["execution_authorized"]=True
        self.reseal(p)
        with self.assertRaisesRegex(ValueError,"status"):
            gp.validate_advisory(p,gp.GRAPH,["kernel_controls"])

    def test_prerequisite_closure(self):
        self.assertEqual(gp.ancestors(gp.GRAPH,["release_review"]),set(gp.GRAPH))

    def test_unknown_scenario_rejected(self):
        with self.assertRaisesRegex(ValueError,"unsupported"):
            gp.plan("missing","unknown")

    @unittest.skipUnless(os.environ.get("PALACE_TOPOREPAIR"),"pinned checkout unavailable")
    def test_actual_pinned_planner_all_scenarios(self):
        checkout=os.environ["PALACE_TOPOREPAIR"]
        with tempfile.TemporaryDirectory() as tmp:
            for scenario in gp.SCENARIOS:
                with self.subTest(scenario=scenario):
                    files=gp.build(checkout,scenario)
                    report=palace.decode(files["plan.json"])
                    self.assertEqual(report["release_disposition"],"HOLD")
                    self.assertEqual(report["verified_gate_count"],0)
                    self.assertFalse(report["execution_authorized"])
                    self.assertTrue(all(not r["execution_authorized"] for r in report["required_review_tasks"]))
                    out=Path(tmp)/scenario
                    palace.write_bundle(files,out)
                    self.assertTrue(gp.verify(checkout,scenario,out))
                    (out/"plan.json").write_text("{}")
                    with self.assertRaisesRegex(ValueError,"replay mismatch"):
                        gp.verify(checkout,scenario,out)

if __name__=="__main__":
    unittest.main()
