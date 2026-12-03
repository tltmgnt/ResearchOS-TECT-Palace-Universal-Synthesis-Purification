"""Pinned REMETHEON finite graph bridge for synthetic evidence metadata only."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import evidence_topology as topo
import palace

COMMIT = "eec518c3842d8a45faf859582ef0e90500900704"
FILES = {
    "mathos/__init__.py": "a1a01044d5bbe88e5a77faa18679bbac9a5a6f69",
    "mathos/research/__init__.py": "e0e2c5dba47816f9e9be9ac3ab9237d9a135ab74",
    "mathos/research/tect_x_thematic_gate.py": "4a4b6a4898f61a00d07e92bbe903cab5fad2009f",
    "mathos/research/tect_x_general_graph_certificates.py": "7bdafca760b7778a2fe8f6edda58647ff0b66f6b",
    "docs/research/TECT_X_FINITE_GRAPH_CERTIFICATES.v1.json": "af9e766eb64faa73481c2b05969feceab962b478",
}
MAX_VERTICES, MAX_EDGES, MAX_CASES, MAX_H1 = 7, 8, 12, 4
KEEP = {"claim","gate","evidence","source_label","artifact_digest"}
MODULE = "mathos.research.tect_x_general_graph_certificates"

def source_snapshot(checkout):
    root = Path(checkout).resolve()
    head = subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],
                                   text=True,timeout=30).strip()
    palace.require(head == COMMIT,"REMETHEON revision mismatch")
    result = {}
    for name, expected in FILES.items():
        path = root / name
        palace.require(not any(p.is_symlink() for p in path.parents if p.is_relative_to(root)),
                       "symlinked source directory")
        data = palace.read(path)
        blob = hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        palace.require(blob == expected,"REMETHEON source blob mismatch: "+name)
        result[name] = data
    return result

def rank_check(vertices, pairs):
    """Independent finite F2 rank calculation on a bounded software graph."""
    palace.require(len(vertices)<=2048 and len(pairs)<=4096,"rank check exceeds resource bound")
    index = {n:i for i,n in enumerate(vertices)}
    basis = {}
    for a,b in pairs:
        vector = (1<<index[a]) ^ (1<<index[b])
        while vector:
            pivot = vector.bit_length()-1
            if pivot not in basis:
                basis[pivot] = vector
                break
            vector ^= basis[pivot]
    rank = len(basis)
    return {"vertices":len(vertices),"edges":len(pairs),"incidence_rank":rank,
            "h0":len(vertices)-rank,"h1":len(pairs)-rank}

def projection(graph):
    ids = sorted(n["id"] for n in graph["nodes"] if n["kind"] in KEEP)
    keep=set(ids)
    pairs=sorted({tuple(sorted((e["source"],e["target"]))) for e in graph["edges"]
                  if e["source"] in keep and e["target"] in keep
                  and e["relation"]!="same_claim_id_previous"})
    return ids,pairs

def components(vertices,pairs):
    adj={v:set() for v in vertices}
    for a,b in pairs:
        adj[a].add(b); adj[b].add(a)
    remaining=set(vertices)
    result=[]
    while remaining:
        todo=[min(remaining)]
        seen=set()
        while todo:
            v=todo.pop()
            if v not in remaining:
                continue
            remaining.remove(v);seen.add(v)
            todo.extend(adj[v]&remaining)
        result.append(sorted(seen))
    return result

def prepare(snapshots, template):
    graph,report=topo.analyze(snapshots)
    vertices,pairs=projection(graph)
    whole=rank_check(vertices,pairs)
    expected=report["evidence_projection"]
    palace.require((whole["h0"],whole["h1"])==(expected["beta0"],expected["beta1"]),
                   "Palace graph and incidence rank disagree")
    cases=[]; mapping=[]; omitted=[]
    for i, nodes in enumerate(components(vertices,pairs)):
        ns=set(nodes)
        edges=[(a,b) for a,b in pairs if a in ns and b in ns]
        scope="whole_component"
        # For oversized components, use only the induced 2-core. This is
        # explicitly a subgraph certificate, never a certificate of the input.
        if len(ns)>MAX_VERTICES or len(edges)>MAX_EDGES:
            adj={v:set() for v in ns}
            for a,b in edges:
                adj[a].add(b);adj[b].add(a)
            todo=[v for v in ns if len(adj[v])<2]
            while todo:
                v=todo.pop()
                if v not in ns:
                    continue
                ns.remove(v)
                for w in adj[v]&ns:
                    adj[w].discard(v)
                    if len(adj[w])<2:
                        todo.append(w)
            edges=[(a,b) for a,b in edges if a in ns and b in ns]
            scope="induced_two_core_only"
        chosen=sorted(ns)
        metrics=rank_check(chosen,edges)
        if not chosen or len(chosen)>MAX_VERTICES or len(edges)>MAX_EDGES or metrics["h1"]>MAX_H1 or len(cases)>=MAX_CASES:
            omitted.append({"component":i,"vertices":nodes,"reason":"outside bounded certificate scope"})
            continue
        name="component_"+str(i)
        index={v:j for j,v in enumerate(chosen)}
        cases.append({"id":name,"vertices":len(chosen),"edges":[[index[a],index[b]] for a,b in edges],
                      "expected_h0":metrics["h0"],"expected_h1":metrics["h1"]})
        mapping.append({"id":name,"scope":scope,"vertex_map":chosen,
                        "excluded_vertices":sorted(set(nodes)-ns),"component_vertices":len(nodes)})
    manifest=dict(template)
    manifest["cases"]=cases
    result={"schema_version":1,"basis":"synthetic evidence metadata",
            "scientific_status":"UNASSURED","authorization":"NONE",
            "full_evidence_projection_rank_check":whole,
            "projection_sha256":palace.digest(palace.encode({"vertices":vertices,"edges":pairs})),
            "mapping":mapping,"omitted_components":omitted,
            "full_graph_kernel_certified":False,"semantic_fidelity":"not_established",
            "limitations":["Full evidence projection checked by Python incidence rank only.",
                           "Bounded certificates apply to listed graph cases, not omitted vertices or physical systems.",
                           "No proof of research claim truth, reviewer independence or physical capability."]}
    return manifest,result

def validate_kernel_report(manifest,report):
    names={"MathOS.TECTX.GraphCertificates."+case["id"]+suffix
           for case in manifest["cases"]
           for suffix in ("_cycles_exact","_basis_independent")}
    encoded=json.dumps(manifest,sort_keys=True,separators=(",",":")).encode("utf-8")
    palace.require(bool(names) and report["kernel_checked"] is True
                   and report["ok"] is True
                   and report["formal_status"]=="LEAN_KERNEL_CHECKED_EXACT_FINITE_GRAPH_CYCLE_SPACES"
                   and type(report["formal_theorem_count"]) is int
                   and report["formal_theorem_count"]==len(names)
                   and isinstance(report["transitive_axioms"],dict)
                   and set(report["transitive_axioms"])==names
                   and all(v==[] for v in report["transitive_axioms"].values())
                   and report["manifest_sha256"]==palace.digest(encoded)
                   and isinstance(report["lean_version"],str)
                   and report["lean_version"].startswith("Lean (version 4.14.0,")
                   and report["mathematical_theorem_certification"] is False
                   and report["scientific_claims_closed"]==[]
                   and report["closed_conjecture_obligations"]==[],
                   "invalid kernel certificate scope or exact subject binding")

def invoke(source,manifest,lean=None):
    if not manifest["cases"]:
        return {"formal_status":"NO_SUPPORTED_CASES","kernel_checked":False,"formal_theorem_count":0},None
    with tempfile.TemporaryDirectory(prefix="palace-remetheon-") as tmp:
        root=Path(tmp)
        for name,data in source.items():
            path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        path=root/"manifest.json";path.write_bytes(palace.encode(manifest))
        # Isolated interpreter; insert only the copied, exact pinned module tree.
        driver="import sys,runpy; sys.path.insert(0,sys.argv.pop(1)); runpy.run_module("+repr(MODULE)+",run_name='__main__')"
        args=[sys.executable,"-I","-B","-c",driver,str(root),"--manifest",str(path),"--artifact-dir",str(root/"out")]
        if lean:
            args.extend(["--check-lean","--lean",str(lean)])
        run=subprocess.run(args,cwd=root,capture_output=True,timeout=180,check=False)
        palace.require(run.returncode==0,"REMETHEON verifier rejected input: "+run.stderr.decode(errors="replace")[-1000:]+run.stdout.decode(errors="replace")[-1000:])
        report=palace.decode(run.stdout)
        palace.require(report["ok"] is True and report["scientific_claims_closed"]==[]
                       and report["closed_conjecture_obligations"]==[]
                       and report["mathematical_theorem_certification"] is False,"unexpected upstream promotion")
        expected={c["id"]:(c["expected_h0"],c["expected_h1"],c["edges"]) for c in manifest["cases"]}
        actual={c["id"]:(c["h0_components"],c["h1_cycle_dimension"],c["edge_pairs"]) for c in report["cases"]}
        palace.require(actual==expected and len(report["cases"])==len(expected),"upstream case mismatch")
        palace.require(report["kernel_checked"] is bool(lean),"unexpected kernel status")
        code=None
        if lean:
            validate_kernel_report(manifest,report)
            code=palace.read(root/"out"/"TECTXGeneralFiniteGraph.lean")
            palace.require(palace.digest(code)==report["generated_lean_sha256"],"generated source mismatch")
        else:
            palace.require(report["formal_status"]=="NOT_RUN" and report["formal_theorem_count"]==0,"preflight cannot certify")
        return report,code

def build(snapshots,checkout,lean=None):
    source=source_snapshot(checkout)
    template=palace.decode(source["docs/research/TECT_X_FINITE_GRAPH_CERTIFICATES.v1.json"])
    manifest,report=prepare(snapshots,template)
    upstream,code=invoke(source,manifest,lean)
    report["upstream_commit"]=COMMIT
    report["upstream_source_blobs"]=FILES
    report["formal_status"]=upstream["formal_status"]
    report["kernel_checked_selected_cases"]=upstream["kernel_checked"]
    files={"manifest-input.json":palace.encode(manifest),"report.json":palace.encode(report),
           "upstream-report.json":palace.encode(upstream)}
    if code is not None:
        files["certificate.lean"]=code
    files["manifest.json"]=palace.encode({k:palace.digest(v) for k,v in files.items()})
    return files

def verify(snapshots,checkout,output,lean=None):
    root=Path(output)
    palace.require(root.is_dir() and not root.is_symlink(),"invalid output")
    expected=build(snapshots,checkout,lean)
    actual=list(root.iterdir())
    palace.require(all(p.is_file() and not p.is_symlink() for p in actual)
                   and {p.name for p in actual}==set(expected),"bridge file set mismatch")
    for name,data in expected.items():
        palace.require(palace.read(root/name)==data,"bridge replay mismatch: "+name)
    return True

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("run","verify"))
    p.add_argument("--bundle",required=True)
    p.add_argument("--remetheon",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--lean",help="optional trusted Lean 4.14.0 executable; otherwise preflight only")
    a=p.parse_args(argv)
    try:
        output=Path(a.output).resolve()
        palace.require(not any(output.is_relative_to(Path(x).resolve()) for x in (a.bundle,a.remetheon)),"output inside input")
        lean=shutil.which(a.lean) if a.lean else None
        palace.require(not a.lean or lean is not None,"requested Lean not found")
        if lean:
            lean=str(Path(lean).absolute())
        snapshots=topo.bundle_snapshots(a.bundle)
        if a.mode=="run":
            palace.write_bundle(build(snapshots,a.remetheon,lean),a.output)
        else:
            verify(snapshots,a.remetheon,a.output,lean)
        print("Bounded mathematical software check completed; scientific status UNASSURED.")
        return 0
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
