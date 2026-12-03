"""Typed synthetic research-evidence topology; offline, no scientific inference."""
import argparse
from collections import defaultdict
from contextlib import closing
import html
from pathlib import Path
import sqlite3
import sys

import palace
import workbench

MAX_REVISIONS = 20
TYPES = {
    "contains_claim": ("revision", "claim"),
    "requires_gate": ("claim", "gate"),
    "addresses_gate": ("evidence", "gate"),
    "declared_source": ("evidence", "source_label"),
    "has_bytes": ("evidence", "artifact_digest"),
    "reviews_revision": ("review", "revision"),
    "declared_reviewer": ("review", "reviewer_label"),
    "previous_revision": ("revision", "revision"),
    "previous_review": ("review", "review"),
    "same_claim_id_previous": ("claim", "claim"),
}

class Graph:
    def __init__(self):
        self.nodes = {}
        self.edges = set()

    def node(self, key, kind, **attrs):
        value = {"id": key, "kind": kind, **attrs}
        palace.require(key not in self.nodes or self.nodes[key] == value, "node identity collision")
        self.nodes[key] = value
        return key

    def edge(self, source, relation, target):
        palace.require(source in self.nodes and target in self.nodes, "dangling graph endpoint")
        palace.require(source != target and relation in TYPES and
                       (self.nodes[source]["kind"], self.nodes[target]["kind"]) == TYPES[relation],
                       "invalid typed edge")
        self.edges.add((source, relation, target))

    def export(self):
        return {"nodes": [self.nodes[k] for k in sorted(self.nodes)],
                "edges": [{"source": s, "relation": r, "target": t}
                          for s, r, t in sorted(self.edges)]}

def invariants(graph):
    """Simple undirected projection, not directed cycle or independence analysis."""
    ids = {n["id"]: n["kind"] for n in graph["nodes"]}
    palace.require(len(ids) == len(graph["nodes"]), "duplicate graph node")
    pairs = set()
    for e in graph["edges"]:
        s, t, r = e["source"], e["target"], e["relation"]
        palace.require(s in ids and t in ids and s != t and r in TYPES
                       and (ids[s], ids[t]) == TYPES[r], "invalid graph edge")
        pairs.add(tuple(sorted((s,t))))
    adj = {k: set() for k in ids}
    for s,t in pairs:
        adj[s].add(t)
        adj[t].add(s)
    remaining = set(ids)
    components = []
    while remaining:
        stack = [min(remaining)]
        component = []
        while stack:
            node = stack.pop()
            if node not in remaining:
                continue
            remaining.remove(node)
            component.append(node)
            stack.extend(adj[node] & remaining)
        components.append(sorted(component))
    v, e, b0 = len(ids), len(pairs), len(components)
    return {"vertices": v, "undirected_edges": e, "typed_edges": len(graph["edges"]),
            "beta0": b0, "beta1": e-v+b0, "euler_characteristic": v-e,
            "components": components, "isolated_vertices": sorted(k for k in ids if not adj[k])}

def analyze(snapshots):
    """Snapshots come only from verified bundle or local workbench readers."""
    palace.require(0 < len(snapshots) <= MAX_REVISIONS, "unsupported revision count")
    g = Graph()
    gate_rows = []
    digests = defaultdict(list)
    labels = defaultdict(list)
    prev_claims = {}
    previous = None
    record_id = snapshots[0]["record"]["record_id"]
    for index, snap in enumerate(snapshots, 1):
        record = snap["record"]
        palace.require(record["basis"] == "synthetic" and record["record_id"] == record_id
                       and snap["version"] == index, "synthetic revision sequence required")
        prefix = "r:" + record_id + ":" + str(index)
        rev = g.node(prefix, "revision", version=index, bundle_digest=snap["bundle_digest"])
        if previous:
            g.edge(rev, "previous_revision", previous)
        previous = rev
        claims = {}
        gates = {}
        for c in record["claims"]:
            cid = g.node(prefix+":claim:"+c["id"], "claim", claim_id=c["id"], theme=c["theme"],
                         statement=c["statement"])
            claims[c["id"]] = cid
            g.edge(rev,"contains_claim",cid)
            if c["id"] in prev_claims:
                g.edge(cid,"same_claim_id_previous",prev_claims[c["id"]])
            for gate in palace.THEMES[c["theme"]]:
                gid = g.node(cid+":gate:"+gate,"gate",name=gate)
                g.edge(cid,"requires_gate",gid)
                gates[(c["id"],gate)] = {"id":gid,"revision":index,"claim_id":c["id"],
                                        "gate":gate,"evidence":[]}
        prev_claims = claims
        for ev in record["evidence"]:
            eid = g.node(prefix+":evidence:"+ev["id"],"evidence",verdict=ev["verdict"])
            gate = gates[(ev["claim_id"],ev["gate"])]
            g.edge(eid,"addresses_gate",gate["id"])
            # Source labels are scoped to a revision; do not infer global identity.
            source = g.node(prefix+":source:"+ev["source_group"],"source_label",
                            label=ev["source_group"],identity="not_authenticated")
            artifact = g.node("sha256:"+ev["sha256"],"artifact_digest",sha256=ev["sha256"])
            g.edge(eid,"declared_source",source)
            g.edge(eid,"has_bytes",artifact)
            digests[ev["sha256"]].append(eid)
            labels[source].append(eid)
            gate["evidence"].append((eid,ev["verdict"],source,ev["sha256"]))
        for gate in gates.values():
            evidence = sorted(gate.pop("evidence"))
            support = [e for e in evidence if e[1]=="supports"]
            conflict = [e[0] for e in evidence if e[1]=="contradicts"]
            gate_rows.append({**gate,"state":"contradicted" if conflict else "declared_support" if support else "not_established",
                              "evidence_count":len(evidence),"evidence_ids":[e[0] for e in evidence],
                              "support_source_label_count":len({e[2] for e in support}),
                              "support_distinct_digest_count":len({e[3] for e in support}),
                              "contradictions":conflict,"independence":"not_established"})
        previous_review = None
        for review in snap["reviews"]:
            rid = g.node(prefix+":review:"+str(review["seq"]),"review",
                         disposition=review["disposition"],digest=review["digest"],
                         created=review["created"],note=review["note"])
            label = g.node(prefix+":reviewer:"+review["reviewer"],"reviewer_label",
                           label=review["reviewer"],identity="not_authenticated")
            g.edge(rid,"reviews_revision",rev)
            g.edge(rid,"declared_reviewer",label)
            if previous_review:
                g.edge(rid,"previous_review",previous_review)
            previous_review = rid
    graph = g.export()
    # The complete graph includes administrative edges; also measure an
    # evidence-only projection without the revision membership and review hubs.
    keep = {"claim","gate","evidence","source_label","artifact_digest"}
    subset = [n for n in graph["nodes"] if n["kind"] in keep]
    ids = {n["id"] for n in subset}
    evidence_graph = {"nodes":subset,"edges":[e for e in graph["edges"]
                      if e["source"] in ids and e["target"] in ids
                      and e["relation"] != "same_claim_id_previous"]}
    return graph, {"schema_version":1,"record_id":record_id,"basis":"synthetic",
                   "scientific_status":"UNASSURED","authorization":"NONE",
                   "independent_verification":"not_established",
                   "full_graph":invariants(graph),"evidence_projection":invariants(evidence_graph),
                   "gates":sorted(gate_rows,key=lambda r:r["id"]),
                   "reused_digests":[{"sha256":k,"evidence_ids":sorted(v)} for k,v in sorted(digests.items()) if len(v)>1],
                   "shared_source_labels":[{"source":k,"evidence_ids":sorted(v)} for k,v in sorted(labels.items()) if len(v)>1],
                   "limitations":["Equal bytes are not proof of common origin; different bytes are not proof of independence.",
                                  "Source and reviewer labels are revision-local declarations, not identities.",
                                  "Graph cycles and connectivity do not establish scientific truth.",
                                  "Claim-ID continuity does not establish semantic equivalence.",
                                  "No physical modeling or process decisions; no upstream domain results automatically translated."]}

def bundle_snapshots(path):
    obj, files = workbench.captured(path)
    return [{"record":obj,"version":1,"bundle_digest":workbench.bundle_digest(files),"reviews":[]}]

def history_snapshots(path, record_id):
    path = Path(path)
    palace.require(path.is_file() and not path.is_symlink(),"invalid workbench path")
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        palace.require(db.execute("PRAGMA user_version").fetchone()[0]==1,"unsupported workbench schema")
        count = db.execute("SELECT COUNT(*) FROM revisions WHERE record_id=?",(record_id,)).fetchone()[0]
        palace.require(0 < count <= MAX_REVISIONS,"unsupported revision count")
        workbench.verify_history(db,record_id)
        result = []
        for v in range(1,count+1):
            row,files = workbench.load(db,record_id,v)
            reviews = [dict(r) for r in db.execute("SELECT * FROM reviews WHERE record_id=? AND version=? ORDER BY seq",(record_id,v))]
            palace.require(len(reviews)<=100,"too many reviews per revision")
            result.append({"record":palace.decode(files["record.json"]),"version":v,
                           "bundle_digest":row["bundle_digest"],"reviews":reviews})
        return result

def render(report):
    esc = lambda s: html.escape(str(s),quote=True)
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'><title>Evidence topology</title>",
             "<meta name='viewport' content='width=device-width,initial-scale=1'>",
             "<style>body{font:16px system-ui;max-width:960px;margin:2rem auto;padding:1rem}table{border-collapse:collapse;width:100%}td,th{padding:.5rem;border:1px solid #bbc7d3;text-align:left}details{margin:1rem 0}</style>",
             "<h1>Palace evidence topology</h1><p>Synthetic only. UNASSURED. No authorization.</p>",
             "<h2>Graph invariants</h2><table><tr><th>Projection</th><th>Vertices</th><th>Edges</th><th>Components</th><th>Cycle rank</th></tr>"]
    for name in ("full_graph","evidence_projection"):
        m=report[name]
        parts.append("<tr>"+"".join("<td>"+esc(v)+"</td>" for v in (name,m["vertices"],m["undirected_edges"],m["beta0"],m["beta1"]))+"</tr>")
    parts.append("</table><h2>Evidence gates</h2>")
    for gate in report["gates"]:
        parts.append("<details><summary>"+esc(gate["id"])+" — "+esc(gate["state"])+"</summary><p>Evidence declarations: "+str(gate["evidence_count"])+"; independence not established.</p><p>"+esc(", ".join(gate["evidence_ids"]))+"</p></details>")
    parts.append("<h2>Repeated bytes and shared source labels</h2><p>"+str(len(report["reused_digests"]))+" repeated digests; "+str(len(report["shared_source_labels"]))+" shared revision-local source labels.</p><h2>Limitations</h2><ul>")
    parts.extend("<li>"+esc(x)+"</li>" for x in report["limitations"])
    parts.append("</ul></html>")
    return "\n".join(parts).encode()

def build(snapshots):
    graph,report = analyze(snapshots)
    files = {"graph.json":palace.encode(graph),"report.json":palace.encode(report),"report.html":render(report)}
    files["manifest.json"] = palace.encode({k:palace.digest(v) for k,v in files.items()})
    palace.require(all(len(v)<=palace.MAX_BYTES for v in files.values()),"topology output exceeds size limit")
    return files

def verify(snapshots,output):
    root = Path(output)
    palace.require(root.is_dir() and not root.is_symlink(),"invalid topology output")
    expected = build(snapshots)
    actual = list(root.iterdir())
    palace.require(all(p.is_file() and not p.is_symlink() for p in actual)
                   and {p.name for p in actual}==set(expected),"topology file set mismatch")
    for name,data in expected.items():
        palace.require(palace.read(root/name)==data,"topology replay mismatch: "+name)
    return True

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("run","verify"))
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument("--bundle")
    source.add_argument("--db")
    p.add_argument("--record-id")
    p.add_argument("--output",required=True)
    a=p.parse_args(argv)
    try:
        palace.require(bool(a.db)==bool(a.record_id),"record-id is required only with db")
        if a.bundle:
            palace.require(not Path(a.output).resolve().is_relative_to(Path(a.bundle).resolve()),"output must be outside source bundle")
        snapshots=history_snapshots(a.db,a.record_id) if a.db else bundle_snapshots(a.bundle)
        if a.mode=="run":
            palace.write_bundle(build(snapshots),a.output)
        else:
            verify(snapshots,a.output)
        print("Synthetic evidence topology checked; scientific status UNASSURED.")
        return 0
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error,RecursionError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
