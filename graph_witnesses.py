"""Check spanning-forest and cycle-basis witnesses for synthetic evidence graphs.

Full projected graph coverage, not a Lean theorem or scientific validation.
"""
import argparse
from collections import deque
from pathlib import Path
import sys

import evidence_topology as topology
import palace
import remetheon_bridge as bridge

MAX_V, MAX_E = 2048, 4096

def validate_graph(n,edges):
    palace.require(type(n) is int and 0<=n<=MAX_V and isinstance(edges,list)
                   and len(edges)<=MAX_E,"graph size or type")
    palace.require(all(isinstance(e,list) and len(e)==2 and
                       all(type(v) is int for v in e) and 0<=e[0]<e[1]<n
                       for e in edges),"invalid edge")
    palace.require(edges==sorted(edges) and len({tuple(e) for e in edges})==len(edges),
                   "noncanonical or duplicate edge")

def adjacency(n,edges,indices):
    adj=[[] for _ in range(n)]
    for i in indices:
        a,b=edges[i]
        adj[a].append((b,i));adj[b].append((a,i))
    return adj

def make_certificate(n,edges):
    validate_graph(n,edges)
    parent=list(range(n))
    def find(v):
        while parent[v]!=v:
            parent[v]=parent[parent[v]]
            v=parent[v]
        return v
    forest=[];chords=[]
    for i,(a,b) in enumerate(edges):
        x,y=find(a),find(b)
        if x!=y:
            parent[x]=y
            forest.append(i)
        else:
            chords.append(i)
    adj=adjacency(n,edges,forest)
    cycles=[]
    for chord in chords:
        a,b=edges[chord]
        previous={a:(None,None)}
        todo=deque([a])
        while b not in previous and todo:
            v=todo.popleft()
            for w,i in adj[v]:
                if w not in previous:
                    previous[w]=(v,i);todo.append(w)
        palace.require(b in previous,"missing forest path")
        path=[chord]
        while b!=a:
            b,i=previous[b]
            path.append(i)
        cycles.append({"chord":chord,"edges":sorted(path)})
    return {"forest":forest,"cycles":cycles}

def check_certificate(n,edges,certificate):
    """Independent checker: no call to certificate generator or union-find."""
    validate_graph(n,edges)
    palace.fields(certificate,"forest cycles")
    forest=certificate["forest"]
    palace.require(isinstance(forest,list) and all(type(i) is int and 0<=i<len(edges) for i in forest)
                   and forest==sorted(set(forest)),"invalid forest indices")
    adj=adjacency(n,edges,forest)
    component=[-1]*n
    sizes=[]
    for v in range(n):
        if component[v]!=-1:
            continue
        index=len(sizes)
        todo=[v];component[v]=index
        size=0;degree=0
        while todo:
            w=todo.pop();size+=1;degree+=len(adj[w])
            for u,_ in adj[w]:
                if component[u]==-1:
                    component[u]=index;todo.append(u)
        palace.require(degree==2*(size-1),"forest contains a cycle")
        sizes.append(size)
    palace.require(all(component[a]==component[b] for a,b in edges),"forest does not span graph components")
    chords=set(range(len(edges)))-set(forest)
    rows=certificate["cycles"]
    palace.require(isinstance(rows,list) and len(rows)==len(chords),"missing cycle witness")
    seen=set()
    for row in rows:
        palace.fields(row,"chord edges")
        c,indices=row["chord"],row["edges"]
        palace.require(type(c) is int and c in chords and c not in seen,"invalid chord identity")
        palace.require(isinstance(indices,list) and all(type(i) is int and 0<=i<len(edges) for i in indices)
                       and indices==sorted(set(indices)),"invalid cycle indices")
        palace.require(set(indices)&chords=={c},"cycle must have exactly its own chord")
        odd=set()
        for i in indices:
            a,b=edges[i]
            odd.symmetric_difference_update((a,b))
        palace.require(not odd,"nonzero cycle boundary")
        seen.add(c)
    palace.require(seen==chords,"incomplete chord coverage")
    return {"vertices":n,"edges":len(edges),"forest_edges":len(forest),
            "beta0":len(sizes),"beta1":len(chords),"component_sizes":sorted(sizes),
            "covered_vertices":n,"covered_edges":len(edges),
            "status":"software_witness_checked","kernel_checked":False}

def projections(snapshots):
    graph,report=topology.analyze(snapshots)
    ids=sorted(n["id"] for n in graph["nodes"])
    pairs=sorted({tuple(sorted((e["source"],e["target"]))) for e in graph["edges"]})
    ev_ids,ev_pairs=bridge.projection(graph)
    return {"full_graph":(ids,pairs,report["full_graph"]),
            "evidence_projection":(ev_ids,ev_pairs,report["evidence_projection"])}

def build(snapshots):
    cases={}
    for name,(vertices,pairs,expected) in projections(snapshots).items():
        index={v:i for i,v in enumerate(vertices)}
        edges=[[index[a],index[b]] for a,b in pairs]
        cert=make_certificate(len(vertices),edges)
        metrics=check_certificate(len(vertices),edges,cert)
        palace.require((metrics["beta0"],metrics["beta1"])==(expected["beta0"],expected["beta1"]),
                       "topology metrics disagree")
        cases[name]={"vertices":vertices,"edges":edges,"certificate":cert,"metrics":metrics}
    report={"schema_version":1,"basis":"synthetic software graph witnesses only",
            "scientific_status":"UNASSURED","authorization":"NONE",
            "full_graph_kernel_certified":False,"cases":cases,
            "limitations":["Spanning forest and cycle basis checked in Python, not by Lean.",
                           "Simple undirected projections only; typed/directed semantics not certified.",
                           "Graph coverage does not establish independent evidence or scientific truth."]}
    files={"graph-witnesses.json":palace.encode(report)}
    palace.require(len(files["graph-witnesses.json"])<=palace.MAX_BYTES,"graph witnesses exceed size limit")
    files["manifest.json"]=palace.encode({k:palace.digest(v) for k,v in files.items()})
    return files

def verify(snapshots,output):
    root=Path(output)
    palace.require(root.is_dir() and not root.is_symlink(),"invalid graph witness directory")
    expected=build(snapshots)
    actual=list(root.iterdir())
    palace.require(all(p.is_file() and not p.is_symlink() for p in actual)
                   and {p.name for p in actual}==set(expected),"graph witness file set mismatch")
    for name,data in expected.items():
        palace.require(palace.read(root/name)==data,"graph witness replay mismatch: "+name)
    return palace.decode(expected["graph-witnesses.json"])

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("run","verify"))
    p.add_argument("--bundle",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args(argv)
    try:
        palace.require(not Path(a.output).resolve().is_relative_to(Path(a.bundle).resolve()),
                       "output inside input bundle")
        snapshots=topology.bundle_snapshots(a.bundle)
        if a.mode=="run":
            palace.write_bundle(build(snapshots),a.output)
        else:
            verify(snapshots,a.output)
        print("Synthetic graph witness check; scientific status UNASSURED.")
        return 0
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
