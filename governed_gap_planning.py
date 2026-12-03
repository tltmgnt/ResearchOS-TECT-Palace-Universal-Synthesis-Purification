"""ATGA-R-style advisory planning for Palace software checks only.

Calls the exact pinned TopoRepair planning CLI. No patch generation, execution
of repair tasks, scientific optimization, or authorization.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from graphlib import TopologicalSorter

import palace

COMMIT = "65d04ec12495374a79572614496fec4020a3a27e"
BLOB = "be0eb13336571fc8cca02f1e1762e3dc0447034b"
GRAPH = {
    "source_identity": [],
    "synthetic_record_replay": [],
    "graph_projection": ["synthetic_record_replay"],
    "rank_crosscheck": ["graph_projection"],
    "bounded_preflight": ["rank_crosscheck", "source_identity"],
    "toolchain_review": [],
    "kernel_controls": ["toolchain_review"],
    "scoped_kernel": ["bounded_preflight", "kernel_controls"],
    "memory_replay": ["scoped_kernel"],
    "independent_software_review": [],
    "release_review": ["memory_replay", "independent_software_review"],
}
ACCEPTANCE = {
    "source_identity": "Review exact pinned source files and independently verify fingerprints.",
    "synthetic_record_replay": "Run synthetic record replay and tamper regressions.",
    "graph_projection": "Check typed edge and vertex mapping on fictional graph fixtures.",
    "rank_crosscheck": "Compare graph invariants against incidence rank on software fixtures.",
    "bounded_preflight": "Replay pinned bounded mathematical cases and explicit omissions.",
    "toolchain_review": "Review compiler origin, version and independently retained archive digest.",
    "kernel_controls": "Compile fixed true proposition and reject fixed false proposition.",
    "scoped_kernel": "Check exact selected theorem names, zero axioms and subject binding.",
    "memory_replay": "Reopen registry and freshly replay selected software certificate artifacts.",
    "independent_software_review": "Obtain independent source, licensing and held-out software review.",
    "release_review": "Review exact candidate revision, current CI and unresolved limitations.",
}
# Fixed software-only scenarios. No externally supplied graphs or scientific targets.
SCENARIOS = {
    "kernel_control_failure": ["kernel_controls"],
    "source_pin_change": ["source_identity"],
    "graph_contract_change": ["graph_projection"],
    "release_readiness": ["toolchain_review", "independent_software_review"],
}

def pinned_source(checkout):
    root = Path(checkout).resolve(strict=True)
    head = subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],
                                   text=True,timeout=15).strip()
    palace.require(head == COMMIT,"TopoRepair revision mismatch")
    data = palace.read(root/"toporepair.py")
    palace.require(len(data)<=1024*1024,"planner source too large")
    blob = hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
    palace.require(blob == BLOB,"TopoRepair source blob mismatch")
    return data

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def closure(graph,changed):
    seen=set(changed)
    while True:
        new=seen|{k for k,parents in graph.items() if seen.intersection(parents)}
        if new==seen:
            return seen
        seen=new

def ancestors(graph,targets):
    seen=set(targets)
    while True:
        new=seen|{p for k in seen for p in graph[k]}
        if new==seen:
            return seen
        seen=new

def validate_advisory(packet,graph,changed):
    palace.fields(packet,"report sha256")
    report=packet["report"]
    palace.fields(report,"schema affected recommended_action model_suggestion required_validation status execution_authorized")
    palace.require(palace.digest(canonical(report))==packet["sha256"],"advisory digest mismatch")
    palace.require(type(report["schema"]) is int and report["schema"]==1
                   and report["status"]=="review-required"
                   and report["execution_authorized"] is False
                   and report["recommended_action"]=="review-manually"
                   and report["model_suggestion"] is None
                   and report["required_validation"]==["regression","security","independent-review"],
                   "unexpected advisory status")
    order=report["affected"]
    palace.require(isinstance(order,list) and all(isinstance(k,str) for k in order)
                   and len(order)==len(set(order)) and set(order)==closure(graph,changed),
                   "independent impact check failed")
    position={k:i for i,k in enumerate(order)}
    palace.require(all(position[p]<position[k] for k in order for p in graph[k] if p in position),
                   "invalid dependency order")
    return order

def invoke(source,changed):
    blob=hashlib.sha1(b"blob "+str(len(source)).encode()+b"\0"+source).hexdigest()
    palace.require(blob==BLOB,"unpinned planner")
    with tempfile.TemporaryDirectory(prefix="palace-advisory-") as tmp:
        root=Path(tmp)
        script=root/"toporepair.py";script.write_bytes(source)
        request=root/"incident.json"
        request.write_bytes(palace.encode({"graph":GRAPH,"changed":changed,"diagnostic":""}))
        run=subprocess.run([sys.executable,"-I","-B",str(script),str(request)],
                           cwd=root,capture_output=True,timeout=20,check=True)
    palace.require(len(run.stdout)<=1024*1024,"planner response too large")
    return palace.decode(run.stdout)

def plan(checkout,scenario):
    palace.require(scenario in SCENARIOS,"unsupported software scenario")
    changed=SCENARIOS[scenario]
    packet=invoke(pinned_source(checkout),changed)
    affected=validate_advisory(packet,GRAPH,changed)
    order=list(TopologicalSorter({k:sorted(GRAPH[k]) for k in sorted(GRAPH)}).static_order())
    required=ancestors(GRAPH,affected)
    tasks=[{"id":k,"prerequisites":GRAPH[k],"acceptance":ACCEPTANCE[k],
            "reason":"affected" if k in affected else "prerequisite_review",
            "status":"blocked_pending_prerequisite_review" if GRAPH[k] else "review_required",
            "execution_authorized":False} for k in order if k in required]
    return {"schema_version":1,"scenario":scenario,"scope":"software verification advisory only",
            "toporepair_commit":COMMIT,"toporepair_blob":BLOB,
            "graph":GRAPH,"changed":changed,"affected":affected,
            "required_review_tasks":tasks,"upstream_advisory":packet,
            "release_disposition":"HOLD","verified_gate_count":0,
            "scientific_status":"UNASSURED","authorization":"NONE",
            "execution_authorized":False,
            "limitations":["Graph is a fixed authored software dependency model, not discovered from source.",
                           "All tasks require review; no status is inherited from a CI report.",
                           "Impact is graph reachability, not measured risk or scientific applicability.",
                           "No repair executor, source patch, autonomous experiment or release operation."]}

def build(checkout,scenario):
    report=plan(checkout,scenario)
    files={"plan.json":palace.encode(report)}
    files["manifest.json"]=palace.encode({k:palace.digest(v) for k,v in files.items()})
    return files

def verify(checkout,scenario,output):
    root=Path(output)
    palace.require(root.is_dir() and not root.is_symlink(),"invalid output")
    expected=build(checkout,scenario)
    actual=list(root.iterdir())
    palace.require(all(p.is_file() and not p.is_symlink() for p in actual)
                   and {p.name for p in actual}==set(expected),"plan file set mismatch")
    for name,data in expected.items():
        palace.require(palace.read(root/name)==data,"plan replay mismatch: "+name)
    return True

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("run","verify"))
    p.add_argument("--toporepair",required=True)
    p.add_argument("--scenario",choices=sorted(SCENARIOS),required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args(argv)
    try:
        palace.require(not Path(a.output).resolve().is_relative_to(Path(a.toporepair).resolve()),
                       "output inside source checkout")
        if a.mode=="run":
            palace.write_bundle(build(a.toporepair,a.scenario),a.output)
        else:
            verify(a.toporepair,a.scenario,a.output)
        print("Advisory software plan; release HOLD; no execution authorized.")
        return 0
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
