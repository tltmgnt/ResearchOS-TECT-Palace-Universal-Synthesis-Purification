"""Lean replay of conditional cycle algebra and complete fixed synthetic graph formulas."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import evidence_topology as topology
import graph_witnesses as witnesses
import palace

CONTRACT = Path(__file__).resolve().parent / "formal" / "GraphContract.lean"
ABSTRACT = ["Palace.GraphContract.reconstruct","Palace.GraphContract.uniqueCoefficients",
            "Palace.GraphContract.parityZero","Palace.GraphContract.scheduleZero",
            "Palace.GraphContract.forestZeroFromSchedule","Palace.GraphContract.reconstructFromSchedule"]
NAMES = ("evidence_projection","full_graph")

def xor(xs):
    if not xs:
        return "false"
    out=xs[0]
    for x in xs[1:]:
        out="(Bool.xor "+out+" "+x+")"
    return out

def conjunction(xs):
    return " ∧ ".join("("+x+")" for x in xs) if xs else "True"

def tuple_proof(xs):
    if not xs:
        return "True.intro"
    return xs[0] if len(xs)==1 else "⟨"+", ".join(xs)+"⟩"

def leaf_order(n,edges,forest):
    left=set(forest)
    result=[]
    while left:
        candidates=[]
        for v in range(n):
            incident=[i for i in sorted(left) if v in edges[i]]
            if len(incident)==1:
                candidates.append((v,incident[0]))
        palace.require(bool(candidates),"forest elimination failed")
        v,i=min(candidates)
        result.append((v,i));left.remove(i)
    return result

def emit_case(name,case):
    palace.require(name in NAMES,"unsupported projection name")
    n=len(case["vertices"]);edges=case["edges"];cert=case["certificate"]
    metrics=witnesses.check_certificate(n,edges,cert)
    palace.require(1<=n<=32 and 1<=len(edges)<=32 and metrics["beta1"]==1,
                   "complete kernel instance supports only bounded one-cycle projections")
    forest=cert["forest"]
    cycle=cert["cycles"][0]
    chord=cycle["chord"]
    selected=set(cycle["edges"])
    incidence=[[i for i,e in enumerate(edges) if v in e] for v in range(n)]
    order=leaf_order(n,edges,forest)
    variables=["e"+str(i) for i in range(len(edges))]
    def expanded(i,var):
        return var if i in selected else "false"
    bindings=" ".join("("+v+" : Bool)" for v in variables)
    hypotheses=" ".join( "(_h"+str(v)+" : "+xor([variables[i] for i in incident])+" = false)"
                        for v,incident in enumerate(incidence))
    goals=[variables[i]+" = "+expanded(i,variables[chord]) for i in range(len(edges))]
    body=["theorem "+name+"_reconstruction "+bindings+" "+hypotheses+" :",
          "    "+conjunction(goals)+" := by",
          "  cases "+variables[chord]]
    for flag in (False,True):
        known={chord}
        for step,(v,i) in enumerate(order):
            wanted="true" if flag and i in selected else "false"
            body.append(("  · " if step==0 else "    ")+"have p"+str(i)+" : "+variables[i]+" = "+wanted+" := by")
            body.append("      have hp := _h"+str(v))
            used=[j for j in incidence[v] if j!=i and j!=chord]
            palace.require(all(j in known for j in used),"invalid leaf proof order")
            if used:
                body.append("      rw ["+", ".join("p"+str(j) for j in used)+"] at hp")
            body.append("      cases "+variables[i])
            for actual in (False,True):
                if actual==(wanted=="true"):
                    body.append("      · rfl")
                else:
                    body.append("      · have bad : true = false := hp")
                    body.append("        cases bad")
            known.add(i)
        body.append("    exact "+tuple_proof(["rfl" if i==chord else "p"+str(i)
                                                for i in range(len(edges))]))
    expansion=[xor([expanded(i,"b") for i in incident])+" = false"
               for incident in incidence]
    body.extend(["","theorem "+name+"_expansion (b : Bool) :",
                 "    "+conjunction(expansion)+" := by",
                 "  cases b <;> exact "+tuple_proof(["rfl"]*n),""])
    return "\n".join(body)

def source_for(snapshots):
    raw=witnesses.build(snapshots)["graph-witnesses.json"]
    report=palace.decode(raw)
    contract=palace.read(CONTRACT).decode("utf-8")
    names=list(ABSTRACT)
    parts=[contract,"namespace Palace.FullProjection"]
    cases={}
    for name in NAMES:
        case=report["cases"][name]
        parts.append(emit_case(name,case))
        names.extend("Palace.FullProjection."+name+s for s in ("_reconstruction","_expansion"))
        cases[name]={"vertices":len(case["vertices"]),"edges":len(case["edges"]),
                     "beta1":case["metrics"]["beta1"],
                     "witness_sha256":palace.digest(palace.encode(case))}
    parts.append("end Palace.FullProjection")
    parts.extend("#print axioms "+n for n in names if n not in ABSTRACT)
    code=("\n".join(parts)+"\n").encode()
    palace.require(len(code)<=120000,"generated source too large")
    return code,names,{"graph_witnesses_sha256":palace.digest(raw),"cases":cases,
                      "abstract_contract_sha256":palace.digest(contract.encode())}

def parse_axioms(output,names):
    result={}
    for name in names:
        lines=[line.strip() for line in output.splitlines() if "'"+name+"' " in line
               and ("depends on axioms:" in line or "does not depend on any axioms" in line)]
        palace.require(lines==["'"+name+"' does not depend on any axioms"],
                       "nonempty, missing or ambiguous axiom report: "+name+": "+repr(lines))
        result[name]=[]
    return result

def build(snapshots,lean):
    palace.require(bool(lean),"actual Lean executable required")
    code,names,binding=source_for(snapshots)
    ver=subprocess.run([lean,"--version"],capture_output=True,text=True,timeout=20)
    palace.require(ver.returncode==0 and ver.stdout.startswith("Lean (version 4.14.0,"),
                   "Lean 4.14.0 required")
    with tempfile.TemporaryDirectory(prefix="palace-full-graph-") as tmp:
        path=Path(tmp)/"FullProjection.lean";path.write_bytes(code)
        run=subprocess.run([lean,str(path)],cwd=tmp,capture_output=True,text=True,timeout=120)
        palace.require(run.returncode==0 and "warning:" not in run.stdout+run.stderr,
                       "full projection kernel rejected: "+(run.stdout+run.stderr)[-3000:])
        axioms=parse_axioms(run.stdout,names)
        palace.require(path.read_bytes()==code,"proof source changed during replay")
    report={"schema_version":1,"status":"kernel_checked_conditional_schedule_algebra_and_fixed_projection_cycle_spaces",
            "basis":"synthetic software graphs only","scientific_status":"UNASSURED",
            "authorization":"NONE","lean_version":ver.stdout.strip().splitlines()[0],
            "theorem_names":names,"transitive_axioms":axioms,
            "source_sha256":palace.digest(code),**binding,
            "general_graph_theorem_unconditional":False,
            "forest_zero_derived_from_elimination_schedule":True,
            "all_spanning_forests_admit_schedule_formally_proved":False,
            "python_implementation_formally_refined":False,
            "h0_kernel_certified":False,
            "limitations":["General reconstruction derives forest-zero from a finite elimination schedule, chord seeds, coverage and valid parity equations; XOR closure, chord coordinates and expansion remain hypotheses.",
                           "Concrete formulas cover all edges of the two selected one-cycle projections only.",
                           "No general graph proof, semantic fidelity, scientific validation or independent review."]}
    files={"certificate.lean":code,"report.json":palace.encode(report)}
    files["manifest.json"]=palace.encode({k:palace.digest(v) for k,v in files.items()})
    return files

def verify(snapshots,lean,output):
    root=Path(output)
    palace.require(root.is_dir() and not root.is_symlink(),"invalid certificate directory")
    expected=build(snapshots,lean)
    actual=list(root.iterdir())
    palace.require(all(p.is_file() and not p.is_symlink() for p in actual)
                   and {p.name for p in actual}==set(expected),"certificate file set mismatch")
    for name,data in expected.items():
        palace.require(palace.read(root/name)==data,"certificate replay mismatch: "+name)
    return palace.decode(expected["report.json"])

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("run","verify"))
    p.add_argument("--bundle",required=True)
    p.add_argument("--lean",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args(argv)
    try:
        palace.require(not Path(a.output).resolve().is_relative_to(Path(a.bundle).resolve()),
                       "output inside input bundle")
        lean=shutil.which(a.lean)
        palace.require(lean is not None,"trusted Lean required")
        lean=str(Path(lean).absolute())
        snapshots=topology.bundle_snapshots(a.bundle)
        if a.mode=="run":
            palace.write_bundle(build(snapshots,lean),a.output)
        else:
            verify(snapshots,lean,a.output)
        print("Scoped full projection cycle-space kernel replay; scientific status UNASSURED.")
        return 0
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
