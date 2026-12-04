import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import contract_preflight as pre

class ContractPreflightTests(unittest.TestCase):
    def test_fail_closed_diagnostics(self):
        name="Palace.Test"
        good="'Palace.Test' does not depend on any axioms\n"
        version=subprocess.CompletedProcess([],0,"Lean (version 4.14.0, test)\n","")
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"Contract.lean"
            path.write_text("#print axioms "+name+"\n")
            with patch.object(pre.formal_graph,"CONTRACT",path), patch.object(pre.formal_graph,"ABSTRACT",[name]), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                result=subprocess.CompletedProcess([],0,good,"")
                with patch.object(pre.subprocess,"run",side_effect=[version,result]):
                    self.assertEqual(pre.check("lean"),{name:[]})
                for code,out,err in [(1,good,"error: failure"),(0,good,"warning: failure"),(0,"",""),(0,good+good,""),(0,"'Palace.Test' depends on axioms: [sorryAx]\n","")]:
                    with patch.object(pre.subprocess,"run",side_effect=[version,subprocess.CompletedProcess([],code,out,err)]):
                        with self.assertRaises(ValueError):
                            pre.check("lean")
                for source in ("", "#print axioms Palace.Other\n","#print axioms Palace.Test\n"*2):
                    path.write_text(source)
                    with patch.object(pre.subprocess,"run",return_value=version) as run:
                        with self.assertRaisesRegex(ValueError,"directive inventory"):
                            pre.check("lean")
                        self.assertEqual(run.call_count,1)
                path.write_text("#print axioms Palace.Test\n")
                with patch.object(pre.subprocess,"run",return_value=subprocess.CompletedProcess([],0,"Lean (version 4.15.0, test)\n","")):
                    with self.assertRaisesRegex(ValueError,"4.14.0"):
                        pre.check("lean")
