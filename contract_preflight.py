"""Fast standalone formal-contract check; does not replace full projection replay."""
import argparse
from collections import Counter
import re
import subprocess
import sys
from pathlib import Path
import formal_graph

def check(lean):
    v=subprocess.run([lean,"--version"],capture_output=True,text=True,timeout=20)
    if v.returncode or not v.stdout.startswith("Lean (version 4.14.0,"):
        raise ValueError("Lean 4.14.0 required")
    path=Path(formal_graph.CONTRACT).resolve()
    original=path.read_bytes()
    # Require one source-level print directive per configured abstract name.
    prints=re.findall(rb"^#print axioms ([^\s]+)\s*$",original,re.MULTILINE)
    actual=Counter(v.decode("utf-8") for v in prints)
    expected=Counter(formal_graph.ABSTRACT)
    if len(expected)!=len(formal_graph.ABSTRACT) or actual!=expected:
        raise ValueError("abstract axiom directive inventory mismatch")
    result=subprocess.run([lean,str(path)],cwd=path.parent,capture_output=True,text=True,timeout=120)
    # Keep complete diagnostics, rather than truncating to the first failing theorem.
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode or "warning:" in result.stdout+result.stderr:
        raise ValueError("standalone contract kernel rejected")
    if path.read_bytes()!=original:
        raise ValueError("contract source changed during check")
    axioms=formal_graph.parse_axioms(result.stdout,formal_graph.ABSTRACT)
    print("Standalone abstract audit passed:",len(axioms),"names; not full projection replay")
    return axioms

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lean",required=True)
    a=p.parse_args()
    try:check(a.lean)
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        print(str(exc),file=sys.stderr)
        return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
