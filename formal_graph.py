"""Lean replay of conditional cycle algebra and complete fixed synthetic graph formulas."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import evidence_topology as topology
import graph_witnesses as witnesses
import matrix_certificates
import chain_certificates
import complex_certificates
import homology_maps
import persistence_intervals
import palace

CONTRACT = Path(__file__).resolve().parent / "formal" / "GraphContract.lean"
ABSTRACT = ["Palace.GraphContract.reconstruct","Palace.GraphContract.uniqueCoefficients",
            "Palace.GraphContract.parityZero","Palace.GraphContract.scheduleZero",
            "Palace.GraphContract.forestZeroFromSchedule","Palace.GraphContract.reconstructFromSchedule",
            "Palace.GraphContract.knownListMember","Palace.GraphContract.scheduleStepFromList",
            "Palace.GraphContract.coveredZeroOnRows",
            "Palace.GraphContract.incidenceParity","Palace.GraphContract.paritySwapHead",
            "Palace.GraphContract.parityPromoteAt","Palace.GraphContract.cycleFromEndpoints",
            "Palace.GraphContract.endpointsFromCycle",
            "Palace.GraphContract.edgeLabel","Palace.GraphContract.reachPreservesLabel",
            "Palace.GraphContract.rootPath","Palace.GraphContract.componentPartition",
            "Palace.GraphContract.pureLift","Palace.GraphContract.reachTransport",
            "Palace.GraphContract.wordMapSound","Palace.GraphContract.wordToRoots",
            "Palace.GraphContract.h0WordIdentification","Palace.GraphContract.wordParityInvariant",
            "Palace.GraphContract.splitFactorImage","Palace.GraphContract.splitFactorCoordinates",
            "Palace.GraphContract.dotAdd","Palace.GraphContract.matrixApplyAdd",
            "Palace.GraphContract.composeApplyAdd","Palace.GraphContract.basisAgreementAt",
            "Palace.GraphContract.mapsAgreeOnWords","Palace.GraphContract.splitKernel",
            "Palace.GraphContract.splitDecompose",
            "Palace.GraphContract.zeroVectorLeft","Palace.GraphContract.shiftWord",
            "Palace.GraphContract.wordComplete","Palace.GraphContract.mappedMember",
            "Palace.GraphContract.mappedInclusion","Palace.GraphContract.encodeSupported",
            "Palace.GraphContract.mapsAgreeOnVectors",
            "Palace.GraphContract.splitPairUnique","Palace.GraphContract.splitPairExistsUnique",
            "Palace.GraphContract.splitPairKernel",
            "Palace.GraphContract.dotComm","Palace.GraphContract.dotAddLeft",
            "Palace.GraphContract.dotZeroLeft","Palace.GraphContract.combineRowsAction",
            "Palace.GraphContract.composeRowsAction","Palace.GraphContract.paddedRowsAction",
            "Palace.GraphContract.recursiveIdentityAction","Palace.GraphContract.matrixApplyLength",
            "Palace.GraphContract.inverseOnLengthInjective",
            "Palace.GraphContract.appendLengthReverse","Palace.GraphContract.splitAtLength",
            "Palace.GraphContract.appendSplitUnique","Palace.GraphContract.dotPaddedBlock",
            "Palace.GraphContract.matrixBlockAction",
            "Palace.GraphContract.mapPreimage",
            "Palace.GraphContract.appendMemberLeft",
            "Palace.GraphContract.appendMemberRight",
            "Palace.GraphContract.appendMemberCases",
            "Palace.GraphContract.mapDistinct",
            "Palace.GraphContract.appendDistinct",
            "Palace.GraphContract.bitVectorMembership",
            "Palace.GraphContract.bitVectorsDistinct",
            "Palace.GraphContract.listMapLength",
            "Palace.GraphContract.listAppendLength",
            "Palace.GraphContract.bitVectorsCount",
            "Palace.GraphContract.bitVectorsExact",
            "Palace.GraphContract.mapExactListing",
            "Palace.GraphContract.gridMember","Palace.GraphContract.gridDistinct",
            "Palace.GraphContract.gridLength","Palace.GraphContract.gridExact",
            "Palace.GraphContract.fiberProductExact","Palace.GraphContract.fiberProductCount",
            "Palace.GraphContract.eulerCountBalance",
            "Palace.GraphContract.distinctRemove","Palace.GraphContract.distinctSameLength",
            "Palace.GraphContract.exactListingCountInvariant","Palace.GraphContract.finiteFiberCardinality",
            "Palace.GraphContract.coordinateCountInvariant",
            "Palace.GraphContract.basisValuesZero",
            "Palace.GraphContract.translateRight",
            "Palace.GraphContract.translateBoth",
            "Palace.GraphContract.basisValuesClosed",
            "Palace.GraphContract.basisExtendDistinct",
            "Palace.GraphContract.basisValuesCount",
            "Palace.GraphContract.basisCoverFinite",
            "Palace.GraphContract.finiteBasisExists",
            "Palace.GraphContract.doubleSucc",
            "Palace.GraphContract.doubleInjective",
            "Palace.GraphContract.powTwoSuccForm",
            "Palace.GraphContract.powTwoInjective",
            "Palace.GraphContract.finiteBasisDimensionUnique",
            "Palace.GraphContract.uniqueValuesMember",
            "Palace.GraphContract.uniqueValuesDistinct",
            "Palace.GraphContract.selectValuesMember",
            "Palace.GraphContract.selectValuesDistinct",
            "Palace.GraphContract.finiteRepresentativeSpec",
            "Palace.GraphContract.generatedImageExact",
            "Palace.GraphContract.generatedKernelExact",
            "Palace.GraphContract.generatedRepresentative",
            "Palace.GraphContract.matrixImageListingExact",
            "Palace.GraphContract.matrixKernelListingExact",
            "Palace.GraphContract.matrixRepresentativeExact",
            "Palace.GraphContract.restrictedFiberProductExact",
            "Palace.GraphContract.xorVectorLength",
            "Palace.GraphContract.xorVectorCancel",
            "Palace.GraphContract.xorVectorSelf",
            "Palace.GraphContract.imageOutputLength",
            "Palace.GraphContract.matrixFiberListing",
            "Palace.GraphContract.matrixCardinalityProduct",
            "Palace.GraphContract.matrixPowerCardinality",
            "Palace.GraphContract.powerTwoAdd",
            "Palace.GraphContract.matrixBasisRankNullity",
            "Palace.GraphContract.restrictedTranslate",
            "Palace.GraphContract.restrictedTranslateBoth",
            "Palace.GraphContract.restrictedBasisStep",
            "Palace.GraphContract.restrictedBasisCover",
            "Palace.GraphContract.restrictedBasisExists",
            "Palace.GraphContract.xorVectorCommFixed",
            "Palace.GraphContract.xorVectorAssocFixed",
            "Palace.GraphContract.zeroVectorLength",
            "Palace.GraphContract.matrixApplyZero",
            "Palace.GraphContract.matrixImageBasisLaws",
            "Palace.GraphContract.matrixKernelBasisLaws",
            "Palace.GraphContract.matrixImageBasisExists",
            "Palace.GraphContract.matrixKernelBasisExists",
            "Palace.GraphContract.matrixRankNullityExists",
            "Palace.GraphContract.certifiedCompositionAction",
            "Palace.GraphContract.certifiedInverseAction",
            "Palace.GraphContract.certifiedSplitCoordinates",
            "Palace.GraphContract.certifiedImageInjective",
            "Palace.GraphContract.certifiedRowKernel",
            "Palace.GraphContract.matrixXorAction",
            "Palace.GraphContract.zeroRowsAction",
            "Palace.GraphContract.certifiedZeroComposition",
            "Palace.GraphContract.xorVectorZeroRightFixed",
            "Palace.GraphContract.xorVectorEqZeroFixed",
            "Palace.GraphContract.certifiedCycleDecomposition",
            "Palace.GraphContract.certifiedZeroClass",
            "Palace.GraphContract.certifiedHomologyClass",
            "Palace.GraphContract.certifiedHomologyRepresentative",
            "Palace.GraphContract.certifiedCycleListing",
            "Palace.GraphContract.certifiedCycleCount",
            "Palace.GraphContract.certifiedHomologyDimension",
            "Palace.GraphContract.sumSwapMiddle",
            "Palace.GraphContract.rankBalancedEuler",
            "Palace.GraphContract.finiteEulerPoincare",
            "Palace.GraphContract.homologyCoordinateAdd",
            "Palace.GraphContract.chainMapPreservesCycle",
            "Palace.GraphContract.chainMapPreservesBoundary",
            "Palace.GraphContract.homologyMapClassInvariant",
            "Palace.GraphContract.homologyMapOnCycle",
            "Palace.GraphContract.inducedMapComposition",
            "Palace.GraphContract.rectangleRankZeroLeft",
            "Palace.GraphContract.rectangleRankZeroRight",
            "Palace.GraphContract.rectangleRankSquare",
            "Palace.GraphContract.rectangleRankDeterminesCell",
            "Palace.GraphContract.rectangleRankUnique"]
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

def nat_list(xs):
    return "["+", ".join(str(x) for x in xs)+"]"

def row_list(rows):
    return "["+", ".join(nat_list(r) for r in rows)+"]"

def member_term(items, index, render):
    palace.require(0<=index<len(items),"invalid membership witness")
    term="(List.Mem.head "+render(items[index+1:])+")"
    for item in reversed(items[:index]):
        # Explicit head value, not an equality decision or classical proof.
        value=nat_list(item) if isinstance(item,list) else str(item)
        term="(List.Mem.tail "+value+" "+term+")"
    return term

def known_term(known, items):
    term="Palace.GraphContract.KnownList.nil"
    for i in reversed(items):
        palace.require(i in known,"unknown elimination input")
        term="(Palace.GraphContract.KnownList.cons "+member_term(known,known.index(i),nat_list)+" "+term+")"
    return term

def schedule_data(case):
    n=len(case["vertices"]);edges=case["edges"];cert=case["certificate"]
    witnesses.check_certificate(n,edges,cert)
    palace.require(1<=n<=32 and len(edges)<=32,"schedule proof scope exceeds bounds")
    seeds=sorted(set(range(len(edges)))-set(cert["forest"]))
    rows=[[i for i,edge in enumerate(edges) if v in edge] for v in range(n)]
    steps=leaf_order(n,edges,cert["forest"])
    known=list(seeds)
    used_vertices=set()
    for v,i in steps:
        palace.require(v not in used_vertices and i in rows[v] and i not in known,
                       "invalid elimination pivot")
        others=[j for j in rows[v] if j!=i]
        palace.require(all(j in known for j in others),"invalid elimination dependencies")
        rows[v]=[i]+others
        known.insert(0,i)
        used_vertices.add(v)
    palace.require(sorted(known)==list(range(len(edges))),"incomplete schedule")
    return {"rows":rows,"seeds":seeds,"steps":[list(s) for s in steps],"done":known}

def emit_schedule(name,case):
    palace.require(name in NAMES,"unsupported projection name")
    data=schedule_data(case)
    rows=data["rows"];seeds=data["seeds"]
    prefix=name+"_trace"
    relation="(Palace.GraphContract.incidenceRow "+prefix+"_rows)"
    body=["def "+prefix+"_rows : List (List Nat) := "+row_list(rows),
          "theorem "+prefix+"_s0 : Palace.GraphContract.Schedule "+relation+" "+nat_list(seeds)+" "+nat_list(seeds)+" :=",
          "  Palace.GraphContract.Schedule.start"]
    known=list(seeds)
    for k,(v,i) in enumerate(data["steps"],1):
        others=rows[v][1:]
        new=[i]+known
        body.extend(["theorem "+prefix+"_s"+str(k)+" : Palace.GraphContract.Schedule "+relation+" "+nat_list(seeds)+" "+nat_list(new)+" :=",
                     "  Palace.GraphContract.scheduleStepFromList",
                     "    "+prefix+"_s"+str(k-1),
                     "    (show Palace.GraphContract.KnownList "+nat_list(known)+" "+nat_list(others)+" from "+known_term(known,others)+")",
                     "    (show Palace.GraphContract.incidenceRow "+prefix+"_rows "+str(i)+" "+nat_list(others)+" from "+member_term(rows,v,row_list)+")"])
        known=new
    all_edges=list(range(len(case["edges"])))
    body.extend(["theorem "+prefix+"_covered_zero (x : Nat → Bool)",
                 "    (seedZero : ∀ e, e ∈ ("+nat_list(seeds)+" : List Nat) → x e = false)",
                 "    (cycle : Palace.GraphContract.cycleOnRows "+prefix+"_rows x) :",
                 "    ∀ e, e ∈ ("+nat_list(all_edges)+" : List Nat) → x e = false :=",
                 "  Palace.GraphContract.coveredZeroOnRows "+prefix+"_rows "+nat_list(seeds)+" "+nat_list(known)+" "+nat_list(all_edges),
                 "    "+prefix+"_s"+str(len(data["steps"])),
                 "    "+known_term(known,all_edges)+" x seedZero cycle"])
    return "\n".join(body),data

def endpoint_order(case,data):
    # Every vertex is present, including isolated vertices. Pivot position is
    # relative to canonical increasing edge indices, not an authored row.
    n=len(case["vertices"])
    edges=case["edges"]
    pivot={v:i for v,i in data["steps"]}
    order=[]
    for v in range(n):
        canonical=[i for i,e in enumerate(edges) if v in e]
        k=canonical.index(pivot[v]) if v in pivot else 0
        expected=canonical[k:k+1]+canonical[:k]+canonical[k+1:]
        palace.require(data["rows"][v]==expected,"endpoint row mismatch")
        order.append([v,k])
    return order

def pair_list(pairs):
    return "["+", ".join("("+str(a)+", "+str(b)+")" for a,b in pairs)+"]"

def emit_endpoint_contract(name,case,data):
    prefix=name+"_trace"
    order=endpoint_order(case,data)
    all_edges=nat_list(list(range(len(case["edges"]))))
    body=["def "+prefix+"_edges : List (Nat × Nat) := "+pair_list(case["edges"]),
          "def "+prefix+"_order : List (Nat × Nat) := "+pair_list(order),
          "theorem "+prefix+"_endpoint_rows : "+prefix+"_rows =",
          "    Palace.GraphContract.rowsFor "+prefix+"_edges "+prefix+"_order := rfl",
          "theorem "+prefix+"_endpoint_covered_zero (x : Nat → Bool)",
          "    (seedZero : ∀ e, e ∈ ("+nat_list(data["seeds"])+" : List Nat) → x e = false)",
          "    (cycle : Palace.GraphContract.endpointCycle "+prefix+"_edges "+prefix+"_order x) :",
          "    ∀ e, e ∈ ("+all_edges+" : List Nat) → x e = false := by",
          "  apply "+prefix+"_covered_zero x seedZero",
          "  rw ["+prefix+"_endpoint_rows]",
          "  exact Palace.GraphContract.cycleFromEndpoints "+prefix+"_edges "+prefix+"_order x cycle"]
    return "\n".join(body),order

def connectivity_data(case):
    n=len(case["vertices"]);edges=case["edges"];cert=case["certificate"]
    metrics=witnesses.check_certificate(n,edges,cert)
    palace.require(1<=n<=32 and len(edges)<=32,"connectivity proof scope exceeds bounds")
    adj=witnesses.adjacency(n,edges,cert["forest"])
    labels=[-1]*n
    paths=[None]*n
    for root in range(n):
        if labels[root]!=-1:
            continue
        labels[root]=root;paths[root]=[root]
        todo=[root]
        while todo:
            v=todo.pop()
            for w,_ in adj[v]:
                if labels[w]==-1:
                    labels[w]=root;paths[w]=[w]+paths[v];todo.append(w)
    palace.require(all(labels[a]==labels[b] for a,b in edges),"cross-component edge")
    roots=sorted(set(labels))
    palace.require(len(roots)==metrics["beta0"],"component count mismatch")
    return {"labels":labels,"paths":paths,"roots":roots}

def pair_member(edges,index):
    term="(List.Mem.head "+pair_list(edges[index+1:])+")"
    for a,b in reversed(edges[:index]):
        term="(List.Mem.tail ("+str(a)+", "+str(b)+") "+term+")"
    return term

def emit_connectivity(name,case):
    palace.require(name in NAMES,"unsupported projection name")
    data=connectivity_data(case)
    edges=case["edges"];n=len(case["vertices"])
    prefix=name+"_components"
    endpoint=name+"_trace_edges"
    label=prefix+"_label"
    vertices=prefix+"_vertices"
    body=["def "+vertices+" : List Nat := "+nat_list(list(range(n))),
          "def "+label+" : Nat → Nat"]
    body.extend("  | "+str(v)+" => "+str(r) for v,r in enumerate(data["labels"]))
    body.append("  | _ => "+str(n))
    term="Palace.GraphContract.LabelEdges.nil"
    for _ in edges:
        term="(Palace.GraphContract.LabelEdges.cons rfl "+term+")"
    body.extend(["set_option maxHeartbeats 8000000 in",
                         "set_option maxRecDepth 4096 in",
                     "theorem "+prefix+"_agreement : Palace.GraphContract.LabelEdges "+label+" "+endpoint+" :=",
                 "  "+term])
    terms=[]
    for path in data["paths"]:
        term="(Palace.GraphContract.Reach.refl "+str(path[-1])+")"
        for a,b in reversed(list(zip(path,path[1:]))):
            ordered=sorted([a,b])
            i=edges.index(ordered)
            mem="(show ("+str(ordered[0])+", "+str(ordered[1])+") ∈ "+endpoint+" from "+pair_member(edges,i)+")"
            step="(Palace.GraphContract.Reach.edge "+mem+")"
            if a>b:
                step="(Palace.GraphContract.Reach.symm "+step+")"
            term="(Palace.GraphContract.Reach.trans "+step+" "+term+")"
        terms.append(term)
    proof="Palace.GraphContract.RootPaths.nil"
    for term in reversed(terms):
        proof="(Palace.GraphContract.RootPaths.cons "+term+" "+proof+")"
    body.extend(["theorem "+prefix+"_paths : Palace.GraphContract.RootPaths "+endpoint+" "+label+" "+vertices+" :=",
                 "  "+proof,
                 "theorem "+prefix+"_partition (a b : Nat) (ha : a ∈ "+vertices+") (hb : b ∈ "+vertices+") :",
                 "    Palace.GraphContract.Reach "+endpoint+" a b ↔ "+label+" a = "+label+" b :=",
                 "  Palace.GraphContract.componentPartition "+prefix+"_agreement "+prefix+"_paths a b ha hb",
                 "theorem "+prefix+"_count :",
                 "    (Palace.GraphContract.distinctLabels ("+vertices+".map "+label+")).length = "+str(len(data["roots"]))+" := rfl"])
    return "\n".join(body),data

def emit_homology(name,case,components):
    palace.require(name in NAMES,"unsupported projection name")
    prefix=name+"_components"
    h=name+"_homology"
    edges=name+"_trace_edges"
    vertices=prefix+"_vertices"
    label=prefix+"_label"
    # distinctLabels retains the last occurrence of each value.
    labels=components["labels"]
    roots=[r for i,r in enumerate(labels) if r not in labels[i+1:]]
    palace.require(sorted(roots)==components["roots"],"root alphabet mismatch")
    forest=case["certificate"]["forest"]
    chords=sorted(set(range(len(case["edges"])))-set(forest))
    metrics=case["metrics"] if "metrics" in case else witnesses.check_certificate(
        len(case["vertices"]),case["edges"],case["certificate"])
    palace.require(len(chords)==metrics["beta1"] and len(roots)==metrics["beta0"],
                   "homology witness count mismatch")
    chi=len(case["vertices"])-len(case["edges"])
    palace.require(chi==len(roots)-len(chords),"Euler count mismatch")
    body=["def "+h+"_roots : List Nat := "+nat_list(roots),
          "def "+h+"_chords : List Nat := "+nat_list(chords),
          "theorem "+h+"_word_identification (xs ys : List Nat)",
          "    (hx : ∀ v, v ∈ xs → v ∈ "+vertices+")",
          "    (hy : ∀ v, v ∈ ys → v ∈ "+vertices+") :",
          "    Palace.GraphContract.WordEq "+edges+" xs ys ↔",
          "    Palace.GraphContract.WordEq [] (xs.map "+label+") (ys.map "+label+") :=",
          "  Palace.GraphContract.h0WordIdentification "+prefix+"_agreement "+prefix+"_paths xs ys hx hy",
          "theorem "+h+"_alphabet :",
          "    Palace.GraphContract.distinctLabels ("+vertices+".map "+label+") = "+h+"_roots := rfl",
          "theorem "+h+"_root_section : "+h+"_roots.map "+label+" = "+h+"_roots := rfl",
          "theorem "+h+"_euler :",
          "    Int.ofNat "+vertices+".length - Int.ofNat "+edges+".length =",
          "    Int.ofNat "+h+"_roots.length - Int.ofNat "+h+"_chords.length := rfl"]
    return "\n".join(body),{"root_alphabet":roots,"chords":chords,"euler_characteristic":chi,
                              "component_count":len(roots),"chord_count":len(chords)}

def matrix_product(a,b,width):
    palace.require(type(width) is int and width>=0 and
                   all(isinstance(row,list) and len(row)==len(b) and all(type(x) is bool for x in row) for row in a) and
                   all(isinstance(row,list) and len(row)==width and all(type(x) is bool for x in row) for row in b),
                   "matrix shape or element mismatch")
    return [[bool(sum(x and b[k][j] for k,x in enumerate(row))%2)
             for j in range(width)] for row in a]

def identity_matrix(n):
    return [[i==j for j in range(n)] for i in range(n)]

def validate_rank_data(case,data):
    n=len(case["vertices"]);edges=case["edges"];m=len(edges)
    forest=case["certificate"]["forest"];r=len(forest)
    witnesses.check_certificate(n,edges,case["certificate"])
    palace.fields(data,"boundary basis coordinates left_inverse right_inverse rank")
    palace.require(type(data["rank"]) is int and data["rank"]==r,"rank witness size mismatch")
    a,b,c,l,s=(data[k] for k in ("boundary","basis","coordinates","left_inverse","right_inverse"))
    for mat,rows,cols in ((a,n,m),(b,n,r),(c,r,m),(l,r,n),(s,m,r)):
        palace.require(isinstance(mat,list) and len(mat)==rows and
                       all(isinstance(row,list) and len(row)==cols and all(type(x) is bool for x in row) for row in mat),
                       "rank matrix shape or element mismatch")
    palace.require(a==[[v in e for e in edges] for v in range(n)],"boundary endpoint mismatch")
    palace.require(b==[[row[i] for i in forest] for row in a],"basis column mismatch")
    palace.require(matrix_product(b,c,m)==a,"boundary factorization mismatch")
    palace.require(matrix_product(l,b,r)==identity_matrix(r),"basis left inverse mismatch")
    palace.require(matrix_product(c,s,r)==identity_matrix(r),"coordinates right inverse mismatch")
    return r

def rank_data(case):
    n=len(case["vertices"]);edges=case["edges"];m=len(edges)
    forest=case["certificate"]["forest"]
    metrics=witnesses.check_certificate(n,edges,case["certificate"])
    palace.require(1<=n<=32 and m<=32,"rank proof scope exceeds bounds")
    r=len(forest)
    a=[[v in e for e in edges] for v in range(n)]
    b=[[row[i] for i in forest] for row in a]
    adj=witnesses.adjacency(n,edges,forest)
    l=[]
    # For each forest edge, removing it leaves a cut that crosses that
    # forest edge alone. Its characteristic row is a left inverse row.
    for i in forest:
        seen={edges[i][0]};todo=list(seen)
        while todo:
            v=todo.pop()
            for w,j in adj[v]:
                if j!=i and w not in seen:
                    seen.add(w);todo.append(w)
        l.append([v in seen for v in range(n)])
    c=matrix_product(l,a,m)
    s=[[i==j for j in forest] for i in range(m)]
    data={"boundary":a,"basis":b,"coordinates":c,"left_inverse":l,
          "right_inverse":s,"rank":r}
    validate_rank_data(case,data)
    palace.require(n-r==metrics["beta0"] and m-r==metrics["beta1"],"rank counts disagree")
    return data

def bool_matrix(mat):
    return "["+", ".join("["+", ".join("true" if b else "false" for b in row)+"]" for row in mat)+"]"

RANK_SUFFIXES=("_rank_boundary","_rank_factorization","_rank_left_inverse","_rank_right_inverse","_rank_counts")

def emit_rank(name,case):
    palace.require(name in NAMES,"unsupported projection name")
    data=rank_data(case)
    p=name+"_rank";n=len(case["vertices"]);m=len(case["edges"]);r=data["rank"]
    body=[]
    for key in ("boundary","basis","coordinates","left_inverse","right_inverse"):
        body.append("def "+p+"_"+key+"_matrix : List (List Bool) := "+bool_matrix(data[key]))
    a=p+"_boundary_matrix";b=p+"_basis_matrix";c=p+"_coordinates_matrix"
    l=p+"_left_inverse_matrix";s=p+"_right_inverse_matrix"
    prod="Palace.GraphContract.matrixProduct "
    ident="Palace.GraphContract.identityMatrix "+str(r)
    vertices=name+"_components_vertices";edges=name+"_trace_edges"
    root=name+"_homology_roots";chord=name+"_homology_chords"
    body.extend(["theorem "+p+"_boundary : "+a+" = Palace.GraphContract.boundaryMatrix "+vertices+" "+edges+" := rfl",
                 "theorem "+p+"_factorization : "+prod+str(m)+" "+b+" "+c+" = "+a+" := rfl",
                 "theorem "+p+"_left_inverse : "+prod+str(r)+" "+l+" "+b+" = "+ident+" := rfl",
                 "theorem "+p+"_right_inverse : "+prod+str(r)+" "+c+" "+s+" = "+ident+" := rfl",
                 "theorem "+p+"_counts : "+vertices+".length = "+str(r)+" + "+root+".length ∧",
                 "    "+edges+".length = "+str(r)+" + "+chord+".length := ⟨rfl, rfl⟩"])
    return "\n".join(body),data

LINEAR_SUFFIXES=("_linear_factor_on_words","_linear_left_on_words","_linear_right_on_words",
                 "_linear_factor_on_vectors","_linear_left_on_vectors","_linear_right_on_vectors")

def emit_linear(name,case,data):
    palace.require(name in NAMES,"unsupported projection name")
    r=validate_rank_data(case,data)
    m=len(case["edges"])
    p=name+"_rank"
    a=p+"_boundary_matrix";b=p+"_basis_matrix";c=p+"_coordinates_matrix"
    l=p+"_left_inverse_matrix";s=p+"_right_inverse_matrix"
    ns="Palace.GraphContract."
    apply=ns+"matrixApply "
    pairs=[
        ("factor",m,apply+a,"fun x => "+apply+b+" ("+apply+c+" x)",
         ns+"matrixApplyAdd "+a,ns+"composeApplyAdd "+b+" "+c),
        ("left",r,"fun x => "+apply+l+" ("+apply+b+" x)","fun x => x",
         ns+"composeApplyAdd "+l+" "+b,"fun _ _ => rfl"),
        ("right",r,"fun x => "+apply+c+" ("+apply+s+" x)","fun x => x",
         ns+"composeApplyAdd "+c+" "+s,"fun _ _ => rfl"),
    ]
    body=[]
    for kind,width,f,g,fadd,gadd in pairs:
        prefix=name+"_linear_"+kind
        fn=prefix+"_f";gn=prefix+"_g"
        indices=nat_list(list(range(width)))
        body.extend(["def "+fn+" : List Bool → List Bool := "+f,
                     "def "+gn+" : List Bool → List Bool := "+g])
        for i in range(width):
            vec="("+ns+"basisVector "+str(width)+" "+str(i)+")"
            body.extend(["set_option maxHeartbeats 8000000 in",
                         "set_option maxRecDepth 4096 in",
                         "theorem "+prefix+"_basis_"+str(i)+" : "+fn+" "+vec+" = "+gn+" "+vec+" := rfl"])
        term=ns+"BasisAgreement.nil"
        for i in reversed(range(width)):
            term="("+ns+"BasisAgreement.cons "+prefix+"_basis_"+str(i)+" "+term+")"
        body.extend(["theorem "+prefix+"_agreement : "+ns+"BasisAgreement "+str(width)+" "+fn+" "+gn+" "+indices+" :=",
                     "  "+term,
                     "set_option maxHeartbeats 8000000 in",
                         "set_option maxRecDepth 4096 in",
                     "theorem "+prefix+"_on_words (word : List Nat)",
                     "    (inside : ∀ i, i ∈ word → i ∈ ("+indices+" : List Nat)) :",
                     "    "+fn+" ("+ns+"wordVector "+str(width)+" word) =",
                     "      "+gn+" ("+ns+"wordVector "+str(width)+" word) :=",
                     "  "+ns+"mapsAgreeOnWords "+str(width)+" "+fn+" "+gn,
                     "    ("+fadd+") ("+gadd+") rfl "+indices+" "+prefix+"_agreement word inside"])
        body.extend(["set_option maxHeartbeats 8000000 in",
                         "set_option maxRecDepth 4096 in",
                     "theorem "+prefix+"_on_vectors (x : List Bool) (shape : x.length = "+str(width)+") :",
                     "    "+fn+" x = "+gn+" x :=",
                     "  "+ns+"mapsAgreeOnVectors "+str(width)+" "+fn+" "+gn,
                     "    ("+fadd+") ("+gadd+") rfl "+prefix+"_agreement x shape"])
    return "\n".join(body)

DIRECT_SUFFIXES=("_direct_cycle_columns","_direct_decode_blocks","_direct_encode_blocks",
                 "_direct_decode_encode","_direct_encode_decode","_direct_boundary_blocks")

def direct_sum_data(case,rank):
    r=validate_rank_data(case,rank)
    m=len(case["edges"]);n=len(case["vertices"])
    cycles=case["certificate"]["cycles"]
    chords=[row["chord"] for row in cycles]
    k=len(chords)
    palace.require(r+k==m,"direct sum dimension mismatch")
    kernel=[[i in row["edges"] for row in cycles] for i in range(m)]
    q=[[i==j for i in range(m)] for j in chords]
    decode=[a+b for a,b in zip(rank["right_inverse"],kernel)]
    encode=rank["coordinates"]+q
    boundary_blocks=[row+[False]*k for row in rank["basis"]]
    palace.require(matrix_product(decode,encode,m)==identity_matrix(m),"decode-encode mismatch")
    palace.require(matrix_product(encode,decode,m)==identity_matrix(m),"encode-decode mismatch")
    palace.require(matrix_product(rank["boundary"],decode,m)==boundary_blocks,"boundary block mismatch")
    palace.require(len(boundary_blocks)==n,"boundary block height mismatch")
    return {"rank":r,"nullity":k,"chords":chords,"cycles":[row["edges"] for row in cycles],
            "kernel_columns":kernel,"decode":decode,"encode":encode,"boundary_blocks":boundary_blocks}

def emit_direct_sum(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    data=direct_sum_data(case,rank)
    p=name+"_direct";m=len(case["edges"]);k=data["nullity"];q=name+"_rank"
    ns="Palace.GraphContract."
    a=q+"_boundary_matrix";b=q+"_basis_matrix";c=q+"_coordinates_matrix";s=q+"_right_inverse_matrix"
    body=[]
    for key in ("kernel_columns","decode","encode","boundary_blocks"):
        body.append("def "+p+"_"+key+"_matrix : List (List Bool) := "+bool_matrix(data[key]))
    km=p+"_kernel_columns_matrix";d=p+"_decode_matrix";e=p+"_encode_matrix";bb=p+"_boundary_blocks_matrix"
    cycles="["+", ".join(nat_list(es) for es in data["cycles"])+"]"
    chords=nat_list(data["chords"])
    facts=[("_cycle_columns",km+" = "+ns+"cycleColumns "+str(m)+" "+cycles),
           ("_decode_blocks",d+" = List.zipWith List.append "+s+" "+km),
           ("_encode_blocks",e+" = "+c+" ++ "+ns+"selectRows "+str(m)+" "+chords),
           ("_decode_encode",ns+"matrixProduct "+str(m)+" "+d+" "+e+" = "+ns+"identityMatrix "+str(m)),
           ("_encode_decode",ns+"matrixProduct "+str(m)+" "+e+" "+d+" = "+ns+"identityMatrix "+str(m)),
           ("_boundary_blocks",ns+"matrixProduct "+str(m)+" "+a+" "+d+" = "+bb+" ∧ "+bb+" = List.map (fun row => row ++ List.replicate "+str(k)+" false) "+b)]
    for suffix,statement in facts:
        body.extend(["set_option maxHeartbeats 8000000 in",
                     "set_option maxRecDepth 4096 in",
                     "theorem "+p+suffix+" : "+statement+(" := ⟨rfl, rfl⟩" if suffix=="_boundary_blocks" else " := rfl")])
    return "\n".join(body),data

COMPOSITION_SUFFIXES=("_composition_decode_encode_matrix","_composition_encode_decode_matrix",
    "_composition_boundary_matrix","_composition_decode_encode_action",
    "_composition_encode_decode_action","_composition_boundary_action",
    "_composition_encode_injective","_composition_shapes")

def emit_composition(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    direct_sum_data(case,rank)
    m=len(case["edges"])
    ns="Palace.GraphContract."
    p=name+"_composition"
    d=name+"_direct_decode_matrix";e=name+"_direct_encode_matrix"
    a=name+"_rank_boundary_matrix";bb=name+"_direct_boundary_blocks_matrix"
    ident=ns+"recursiveIdentity "+str(m)
    compose=ns+"composeRows "+str(m)+" "
    apply=ns+"matrixApply "
    product=ns+"matrixProduct "+str(m)+" "
    limits=["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in"]
    body=[]
    for key,left,right,target in (("decode_encode",d,e,ident),
                                  ("encode_decode",e,d,ident),
                                  ("boundary",a,d,bb)):
        comp=compose+left+" "+right
        body.extend(limits+["theorem "+p+"_"+key+"_matrix : "+comp+" = "+target+" ∧",
                            "    "+comp+" = "+product+left+" "+right+" := ⟨rfl, rfl⟩"])
        shape=" (shape : x.length = "+str(m)+")" if key!="boundary" else ""
        rhs="x" if key!="boundary" else apply+bb+" x"
        body.extend(limits+["theorem "+p+"_"+key+"_action (x : List Bool)"+shape+" :",
                            "    "+apply+left+" ("+apply+right+" x) = "+rhs+" := by",
                            "  rw [← "+ns+"composeRowsAction "+str(m)+" "+left+" "+right+" x,",
                            "    "+p+"_"+key+"_matrix.1]"])
        if key!="boundary":
            body.extend(["  have h := "+ns+"recursiveIdentityAction x",
                         "  rw [shape] at h","  exact h"])
    body.extend(limits+["theorem "+p+"_encode_injective (x y : List Bool)",
                        "    (hx : x.length = "+str(m)+") (hy : y.length = "+str(m)+")",
                        "    (h : "+apply+e+" x = "+apply+e+" y) : x = y :=",
                        "  "+ns+"inverseOnLengthInjective "+str(m)+" ("+apply+e+") ("+apply+d+")",
                        "    "+p+"_decode_encode_action x y hx hy h",
                        "theorem "+p+"_shapes (x : List Bool) :",
                        "    ("+apply+e+" x).length = "+str(m)+" ∧",
                        "    ("+apply+d+" x).length = "+str(m)+" :=",
                        "  ⟨"+ns+"matrixApplyLength "+e+" x, "+ns+"matrixApplyLength "+d+" x⟩"])
    return "\n".join(body)

KERNEL_IMAGE_SUFFIXES=("_ki_boundary","_ki_basis_injective","_ki_zero",
    "_ki_pair_unique","_ki_pair_exists","_ki_image_coordinates","_ki_kernel_coordinates")

def emit_kernel_image(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    split=direct_sum_data(case,rank)
    r=split["rank"];k=split["nullity"];m=len(case["edges"]);n=len(case["vertices"])
    ns="Palace.GraphContract."
    p=name+"_ki";apply=ns+"matrixApply "
    a=name+"_rank_boundary_matrix";b=name+"_rank_basis_matrix";l=name+"_rank_left_inverse_matrix"
    d=name+"_direct_decode_matrix";e=name+"_direct_encode_matrix"
    comp=name+"_composition";zeroR="(List.replicate "+str(r)+" false)"
    zeroN="(List.replicate "+str(n)+" false)"
    shapeA="a.length = "+str(r);shapeB="b.length = "+str(k)
    limits=["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in"]
    term=ns+"UniformWidth.nil"
    for _ in range(n):
        term="("+ns+"UniformWidth.cons rfl "+term+")"
    body=["def "+p+"_decode (a b : List Bool) : List Bool := "+apply+d+" (a ++ b)",
          "theorem "+p+"_width : "+ns+"UniformWidth "+str(r)+" "+b+" := "+term]
    body+=limits+["theorem "+p+"_boundary (a b : List Bool) (ha : "+shapeA+") :",
        "    "+apply+a+" ("+p+"_decode a b) = "+apply+b+" a := by",
        "  unfold "+p+"_decode",
        "  rw ["+comp+"_boundary_action, "+name+"_direct_boundary_blocks.2]",
        "  exact "+ns+"matrixBlockAction "+p+"_width a b "+str(k)+" ha"]
    body+=limits+["theorem "+p+"_basis_injective (a c : List Bool)",
        "    (ha : "+shapeA+") (hc : c.length = "+str(r)+")",
        "    (h : "+apply+b+" a = "+apply+b+" c) : a = c :=",
        "  "+ns+"inverseOnLengthInjective "+str(r)+" ("+apply+b+") ("+apply+l+")",
        "    "+name+"_linear_left_on_vectors a c ha hc h"]
    body+=limits+["theorem "+p+"_zero (a b : List Bool) (ha : "+shapeA+") :",
        "    "+apply+a+" ("+p+"_decode a b) = "+zeroN+" ↔ a = "+zeroR+" := by",
        "  rw ["+p+"_boundary a b ha]",
        "  constructor",
        "  · intro h",
        "    exact "+p+"_basis_injective a "+zeroR+" ha rfl (h.trans (show "+apply+b+" "+zeroR+" = "+zeroN+" from rfl).symm)",
        "  · intro h",
        "    exact (congrArg ("+apply+b+") h).trans (show "+apply+b+" "+zeroR+" = "+zeroN+" from rfl)"]
    body+=limits+["theorem "+p+"_pair_unique (a b c d : List Bool)",
        "    (ha : "+shapeA+") (hb : "+shapeB+") (hc : c.length = "+str(r)+") (hd : d.length = "+str(k)+")",
        "    (h : "+p+"_decode a b = "+p+"_decode c d) : a = c ∧ b = d := by",
        "  have hab : (a ++ b).length = "+str(m)+" := by rw ["+ns+"appendLengthReverse, ha, hb]",
        "  have hcd : (c ++ d).length = "+str(m)+" := by rw ["+ns+"appendLengthReverse, hc, hd]",
        "  have he := "+ns+"inverseOnLengthInjective "+str(m)+" ("+apply+d+") ("+apply+e+")",
        "    "+comp+"_encode_decode_action (a ++ b) (c ++ d) hab hcd h",
        "  exact "+ns+"appendSplitUnique a b c d (ha.trans hc.symm) he"]
    body+=limits+["theorem "+p+"_pair_exists (x : List Bool) (hx : x.length = "+str(m)+") :",
        "    ∃ a b : List Bool, a.length = "+str(r)+" ∧ b.length = "+str(k)+" ∧ "+p+"_decode a b = x := by",
        "  obtain ⟨a,b,ha,hb,he⟩ := "+ns+"splitAtLength "+str(r)+" "+str(k)+" ("+apply+e+" x) ("+comp+"_shapes x).1",
        "  refine ⟨a,b,ha,hb,?_⟩",
        "  unfold "+p+"_decode","  rw [he]","  exact "+comp+"_decode_encode_action x hx"]
    body+=limits+["theorem "+p+"_image_coordinates (y : List Bool) :",
        "    (∃ x : List Bool, x.length = "+str(m)+" ∧ "+apply+a+" x = y) ↔",
        "    (∃ a : List Bool, a.length = "+str(r)+" ∧ "+apply+b+" a = y ∧",
        "      ∀ c : List Bool, c.length = "+str(r)+" → "+apply+b+" c = y → a = c) := by",
        "  constructor",
        "  · intro h","    obtain ⟨x,hx,hy⟩ := h",
        "    obtain ⟨a,b,ha,_hb,he⟩ := "+p+"_pair_exists x hx",
        "    have hby : "+apply+b+" a = y := ("+p+"_boundary a b ha).symm.trans ((congrArg ("+apply+a+") he).trans hy)",
        "    exact ⟨a,ha,hby,fun c hc hcy => "+p+"_basis_injective a c ha hc (hby.trans hcy.symm)⟩",
        "  · intro h","    obtain ⟨a,ha,hy,_hu⟩ := h",
        "    refine ⟨"+p+"_decode a (List.replicate "+str(k)+" false), ?_, ?_⟩",
        "    · exact ("+comp+"_shapes (a ++ List.replicate "+str(k)+" false)).2",
        "    · exact ("+p+"_boundary a (List.replicate "+str(k)+" false) ha).trans hy"]
    body+=limits+["theorem "+p+"_kernel_coordinates (x : List Bool) (hx : x.length = "+str(m)+") :",
        "    "+apply+a+" x = "+zeroN+" ↔",
        "    (∃ b : List Bool, b.length = "+str(k)+" ∧ "+p+"_decode "+zeroR+" b = x ∧",
        "      ∀ d : List Bool, d.length = "+str(k)+" → "+p+"_decode "+zeroR+" d = x → b = d) := by",
        "  constructor","  · intro h",
        "    obtain ⟨a,b,ha,hb,he⟩ := "+p+"_pair_exists x hx",
        "    have hz : a = "+zeroR+" := ("+p+"_zero a b ha).1 ((congrArg ("+apply+a+") he).trans h)",
        "    have hr : "+p+"_decode "+zeroR+" b = x := (congrArg (fun t => "+p+"_decode t b) hz).symm.trans he",
        "    refine ⟨b,hb,hr,?_⟩","    intro d hd hdx",
        "    exact ("+p+"_pair_unique "+zeroR+" b "+zeroR+" d rfl hb rfl hd (hr.trans hdx.symm)).2",
        "  · intro h","    obtain ⟨b,_hb,he,_hu⟩ := h",
        "    exact (congrArg ("+apply+a+") he).symm.trans (("+p+"_zero "+zeroR+" b rfl).2 rfl)"]
    return "\n".join(body)

CARDINALITY_SUFFIXES=("_card_image_exact","_card_kernel_exact","_card_image_count",
    "_card_kernel_count","_card_product")

def emit_cardinality(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    split=direct_sum_data(case,rank)
    r=split["rank"];k=split["nullity"];m=len(case["edges"]);n=len(case["vertices"])
    ns="Palace.GraphContract."
    p=name+"_card";ki=name+"_ki";comp=name+"_composition"
    apply=ns+"matrixApply "
    a=name+"_rank_boundary_matrix";b=name+"_rank_basis_matrix"
    zeroR="(List.replicate "+str(r)+" false)"
    zeroN="(List.replicate "+str(n)+" false)"
    image=p+"_image_list";kernel=p+"_kernel_list"
    imageMap="("+apply+b+")";kernelMap="("+ki+"_decode "+zeroR+")"
    ip=p+"_image_pred";kp=p+"_kernel_pred"
    domain=ns+"bitVectors "
    limits=["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in"]
    body=["def "+ip+" (y : List Bool) : Prop :=",
          "  ∃ x : List Bool, x.length = "+str(m)+" ∧ "+apply+a+" x = y",
          "def "+kp+" (x : List Bool) : Prop :=",
          "  x.length = "+str(m)+" ∧ "+apply+a+" x = "+zeroN,
          "def "+image+" : List (List Bool) := ("+domain+str(r)+").map "+imageMap,
          "def "+kernel+" : List (List Bool) := ("+domain+str(k)+").map "+kernelMap]
    # Symbolic list proofs: do not normalize the exponentially large enumerations.
    body+=limits+["theorem "+p+"_image_exact : "+ns+"ExactListing "+image+" "+ip+" := by",
        "  apply "+ns+"mapExactListing "+imageMap+" ("+domain+str(r)+") (fun x => x.length = "+str(r)+") "+ip,
        "  · exact "+ns+"bitVectorsExact "+str(r),
        "  · exact "+ki+"_basis_injective",
        "  · intro y",
        "    constructor",
        "    · intro h",
        "      obtain ⟨u,hu,he,_unique⟩ := ("+ki+"_image_coordinates y).1 h",
        "      exact ⟨u,hu,he⟩",
        "    · intro h",
        "      obtain ⟨u,hu,he⟩ := h",
        "      exact ("+ki+"_image_coordinates y).2 ⟨u,hu,he,",
        "        fun v hv hvy => "+ki+"_basis_injective u v hu hv (he.trans hvy.symm)⟩"]
    body+=limits+["theorem "+p+"_kernel_exact : "+ns+"ExactListing "+kernel+" "+kp+" := by",
        "  apply "+ns+"mapExactListing "+kernelMap+" ("+domain+str(k)+") (fun x => x.length = "+str(k)+") "+kp,
        "  · exact "+ns+"bitVectorsExact "+str(k),
        "  · intro u v hu hv he",
        "    exact ("+ki+"_pair_unique "+zeroR+" u "+zeroR+" v rfl hu rfl hv he).2",
        "  · intro x",
        "    constructor",
        "    · intro h",
        "      obtain ⟨hx,hz⟩ := h",
        "      obtain ⟨v,hv,he,_unique⟩ := ("+ki+"_kernel_coordinates x hx).1 hz",
        "      exact ⟨v,hv,he⟩",
        "    · intro h",
        "      obtain ⟨v,hv,he⟩ := h",
        "      have hs : x.length = "+str(m)+" := (congrArg List.length he).symm.trans",
        "        ("+comp+"_shapes ("+zeroR+" ++ v)).2",
        "      exact ⟨hs, ("+ki+"_kernel_coordinates x hs).2 ⟨v,hv,he,",
        "        fun w hw hwe => ("+ki+"_pair_unique "+zeroR+" v "+zeroR+" w rfl hv rfl hw (he.trans hwe.symm)).2⟩⟩"]
    for key,width,listing,fn in (("image",r,image,imageMap),("kernel",k,kernel,kernelMap)):
        body+=limits+["theorem "+p+"_"+key+"_count : "+listing+".length = 2^"+str(width)+" :=",
            "  ("+ns+"listMapLength "+fn+" ("+domain+str(width)+")).trans ("+ns+"bitVectorsCount "+str(width)+")"]
    body+=limits+["theorem "+p+"_product : ("+domain+str(m)+").length = "+image+".length * "+kernel+".length := by",
        "  rw ["+ns+"bitVectorsCount, "+p+"_image_count, "+p+"_kernel_count] <;> rfl"]
    return "\n".join(body),{"domain_dimension":m,"image_dimension":r,"kernel_dimension":k,
                            "domain_count":2**m,"image_count":2**r,"kernel_count":2**k}

FIBER_SUFFIXES=("_fiber_coordinate_exact","_fiber_coordinate_count","_fiber_euler_balance")

def emit_fiber(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    split=direct_sum_data(case,rank)
    r=split["rank"];k=split["nullity"];m=len(case["edges"]);n=len(case["vertices"])
    ns="Palace.GraphContract."
    p=name+"_fiber";ki=name+"_ki";comp=name+"_composition"
    decoder=ki+"_decode"
    domain=ns+"bitVectors "
    im="("+domain+str(r)+")";ker="("+domain+str(k)+")"
    limits=["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in"]
    body=["def "+p+"_coordinates : List (List Bool) := "+ns+"gridListing "+decoder+" "+im+" "+ker]
    body+=limits+["theorem "+p+"_coordinate_exact : "+ns+"ExactListing "+p+"_coordinates",
        "    (fun x => x.length = "+str(m)+") := by",
        "  apply "+ns+"gridExact "+decoder+" "+im+" "+ker,
        "    (fun a => a.length = "+str(r)+") (fun b => b.length = "+str(k)+")",
        "    (fun x => x.length = "+str(m)+")",
        "    ("+ns+"bitVectorsExact "+str(r)+") ("+ns+"bitVectorsExact "+str(k)+")",
        "  · intro a b c d ha hc hb hd he",
        "    exact "+ki+"_pair_unique a b c d ha hb hc hd he",
        "  · intro x",
        "    constructor",
        "    · exact "+ki+"_pair_exists x",
        "    · intro h",
        "      obtain ⟨a,b,_ha,_hb,he⟩ := h",
        "      exact (congrArg List.length he).symm.trans ("+comp+"_shapes (a ++ b)).2"]
    body+=limits+["theorem "+p+"_coordinate_count : "+p+"_coordinates.length =",
        "    "+name+"_card_image_list.length * "+name+"_card_kernel_list.length := by",
        "  calc",
        "    _ = "+im+".length * "+ker+".length := "+ns+"gridLength "+decoder+" "+im+" "+ker,
        "    _ = 2^"+str(r)+" * 2^"+str(k)+" := by",
        "      exact (congrArg (fun t => t * "+ker+".length) ("+ns+"bitVectorsCount "+str(r)+")).trans",
        "        (congrArg (fun t => 2^"+str(r)+" * t) ("+ns+"bitVectorsCount "+str(k)+"))",
        "    _ = _ := by rw ["+name+"_card_image_count, "+name+"_card_kernel_count]"]
    root=name+"_homology_roots";chord=name+"_homology_chords"
    vertices=name+"_components_vertices";edges=name+"_trace_edges"
    body+=limits+["theorem "+p+"_euler_balance : "+vertices+".length + "+chord+".length =",
        "    "+edges+".length + "+root+".length :=",
        "  "+ns+"eulerCountBalance "+vertices+".length "+edges+".length "+str(r)+" "+root+".length "+chord+".length",
        "    "+name+"_rank_counts.1 "+name+"_rank_counts.2"]
    return "\n".join(body)

INVARIANCE_SUFFIXES=("_invariant_domain_count","_invariant_image_kernel_counts","_invariant_product")

def emit_invariance(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    split=direct_sum_data(case,rank)
    m=len(case["edges"]);r=split["rank"];k=split["nullity"]
    ns="Palace.GraphContract.";p=name+"_invariant";card=name+"_card";fiber=name+"_fiber"
    exact=ns+"ExactListing ";inv=ns+"exactListingCountInvariant "
    domain="(fun x : List Bool => x.length = "+str(m)+")"
    image=card+"_image_pred";kernel=card+"_kernel_pred"
    lists="(im ker : List (List Bool))"
    hypotheses="(hi : "+exact+"im "+image+") (hk : "+exact+"ker "+kernel+")"
    limits=["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in"]
    body=limits+["theorem "+p+"_domain_count (xs : List (List Bool))",
        "    (hx : "+exact+"xs "+domain+") : xs.length = 2^"+str(m)+" :=",
        "  ("+inv+"xs ("+ns+"bitVectors "+str(m)+") "+domain+" hx",
        "    ("+ns+"bitVectorsExact "+str(m)+")).trans ("+ns+"bitVectorsCount "+str(m)+")"]
    body+=limits+["theorem "+p+"_image_kernel_counts "+lists,
        "    "+hypotheses+" : im.length = 2^"+str(r)+" ∧ ker.length = 2^"+str(k)+" :=",
        "  ⟨("+inv+"im "+card+"_image_list "+image+" hi "+card+"_image_exact).trans "+card+"_image_count,",
        "   ("+inv+"ker "+card+"_kernel_list "+kernel+" hk "+card+"_kernel_exact).trans "+card+"_kernel_count⟩"]
    body+=limits+["theorem "+p+"_product (xs im ker : List (List Bool))",
        "    (hx : "+exact+"xs "+domain+") "+hypotheses+" :",
        "    xs.length = im.length * ker.length := by",
        "  have hd := "+inv+"xs "+fiber+"_coordinates "+domain+" hx "+fiber+"_coordinate_exact",
        "  have hiCount := "+inv+"im "+card+"_image_list "+image+" hi "+card+"_image_exact",
        "  have hkCount := "+inv+"ker "+card+"_kernel_list "+kernel+" hk "+card+"_kernel_exact",
        "  calc",
        "    xs.length = "+fiber+"_coordinates.length := hd",
        "    _ = "+card+"_image_list.length * "+card+"_kernel_list.length := "+fiber+"_coordinate_count",
        "    _ = im.length * "+card+"_kernel_list.length := congrArg (fun t => t * "+card+"_kernel_list.length) hiCount.symm",
        "    _ = im.length * ker.length := congrArg (Nat.mul im.length) hkCount.symm"]
    return "\n".join(body)

BASIS_SUFFIXES=("_basis_image_dimension","_basis_kernel_dimension")

def greedy_basis(columns,width):
    """Independent deterministic GF(2) elimination; retain original columns."""
    palace.require(type(width) is int and 0<=width<=32 and len(columns)<=32,
                   "greedy basis scope exceeds bounds")
    pivots={}
    chosen=[]
    for i,column in enumerate(columns):
        palace.require(len(column)==width and all(type(x) is bool for x in column),
                       "invalid basis column")
        v=sum(int(x)<<j for j,x in enumerate(column))
        while v:
            pivot=v.bit_length()-1
            if pivot in pivots:
                v ^= pivots[pivot]
            else:
                pivots[pivot]=v
                chosen.append(i)
                break
    return chosen

def emit_basis_dimension(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    split=direct_sum_data(case,rank)
    m=len(case["edges"]);n=len(case["vertices"]);r=split["rank"];k=split["nullity"]
    image_cols=[[row[i] for row in rank["boundary"]] for i in range(m)]
    kernel_cols=[[row[i] for row in split["kernel_columns"]] for i in range(k)]
    image_basis=greedy_basis(image_cols,n)
    kernel_basis=greedy_basis(kernel_cols,m)
    palace.require(len(image_basis)==r and len(kernel_basis)==k,"greedy basis count mismatch")
    ns="Palace.GraphContract.";p=name+"_basis";card=name+"_card"
    body=[]
    for kind,width,dim in (("image",n,r),("kernel",m,k)):
        value="("+ns+"basisValues "+ns+"xorVector (List.replicate "+str(width)+" false) bs)"
        body.extend(["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in",
            "theorem "+p+"_"+kind+"_dimension (bs : List (List Bool))",
            "    (h : "+ns+"ExactListing "+value+" "+card+"_"+kind+"_pred) :",
            "    bs.length = "+str(dim)+" := by",
            "  apply "+ns+"powTwoInjective",
            "  calc",
            "    2^bs.length = "+value+".length := ("+ns+"basisValuesCount "+ns+"xorVector (List.replicate "+str(width)+" false) bs).symm",
            "    _ = "+card+"_"+kind+"_list.length := "+ns+"exactListingCountInvariant _ _ "+card+"_"+kind+"_pred h "+card+"_"+kind+"_exact",
            "    _ = 2^"+str(dim)+" := "+card+"_"+kind+"_count"])
    return "\n".join(body),{"image_generator_indices":image_basis,
                             "kernel_generator_indices":kernel_basis,
                             "image_rank":r,"kernel_rank":k,
                             "basis":"developer software elimination; not formal Python refinement"}

MATRIX_GENERATION_SUFFIXES=("_generated_image_count","_generated_kernel_count","_generated_representative")

def emit_matrix_generation(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    split=direct_sum_data(case,rank)
    m=len(case["edges"]);n=len(case["vertices"]);r=split["rank"];k=split["nullity"]
    ns="Palace.GraphContract.";p=name+"_generated";card=name+"_card";inv=name+"_invariant"
    a=name+"_rank_boundary_matrix";apply=ns+"matrixApply "+a
    im=ns+"matrixImageListing "+str(m)+" "+a
    ker=ns+"matrixKernelListing "+str(m)+" "+a
    rep=ns+"matrixRepresentative "+str(m)+" "+a+" y"
    limits=["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in"]
    body=limits+["theorem "+p+"_image_count : ("+im+").length = 2^"+str(r)+" :=",
        "  ("+inv+"_image_kernel_counts ("+im+") ("+ker+")",
        "    ("+ns+"matrixImageListingExact "+str(m)+" "+a+")",
        "    ("+ns+"matrixKernelListingExact "+str(m)+" "+a+")).1"]
    body+=limits+["theorem "+p+"_kernel_count : ("+ker+").length = 2^"+str(k)+" :=",
        "  ("+inv+"_image_kernel_counts ("+im+") ("+ker+")",
        "    ("+ns+"matrixImageListingExact "+str(m)+" "+a+")",
        "    ("+ns+"matrixKernelListingExact "+str(m)+" "+a+")).2"]
    body+=limits+["theorem "+p+"_representative (y : List Bool) (h : "+card+"_image_pred y) :",
        "    ("+rep+").length = "+str(m)+" ∧ "+apply+" ("+rep+") = y :=",
        "  "+ns+"matrixRepresentativeExact "+str(m)+" "+a+" y h"]
    return "\n".join(body)

GENERAL_RANK_SUFFIXES=("_general_rank_cardinality","_general_rank_basis_lengths")

def emit_general_rank(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    direct_sum_data(case,rank)
    m=len(case["edges"])
    ns="Palace.GraphContract.";p=name+"_general_rank";a=name+"_rank_boundary_matrix"
    im=ns+"matrixImageListing "+str(m)+" "+a
    ker=ns+"matrixKernelListing "+str(m)+" "+a
    limits=["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in"]
    body=limits+["theorem "+p+"_cardinality : 2^"+str(m)+" = ("+im+").length * ("+ker+").length :=",
        "  "+ns+"matrixPowerCardinality "+str(m)+" "+a]
    body+=limits+["theorem "+p+"_basis_lengths (bs cs : List (List Bool))",
        "    (hb : "+ns+"ExactListing ("+ns+"basisValues "+ns+"xorVector (List.replicate "+a+".length false) bs) "+name+"_card_image_pred)",
        "    (hc : "+ns+"ExactListing ("+ns+"basisValues "+ns+"xorVector (List.replicate "+str(m)+" false) cs) "+name+"_card_kernel_pred) :",
        "    "+str(m)+" = bs.length + cs.length :=",
        "  "+ns+"matrixBasisRankNullity "+str(m)+" "+a+" bs cs hb hc"]
    return "\n".join(body)

MATRIX_BASIS_SUFFIXES=("_matrix_basis_exists_and_counts",)

def emit_matrix_basis_exists(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    split=direct_sum_data(case,rank)
    m=len(case["edges"]);r=split["rank"];k=split["nullity"]
    ns="Palace.GraphContract.";a=name+"_rank_boundary_matrix"
    p=name+"_matrix_basis"
    return "\n".join(["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in",
        "theorem "+p+"_exists_and_counts : ∃ bs cs : List (List Bool),",
        "    "+ns+"ExactListing ("+ns+"basisValues "+ns+"xorVector (List.replicate "+a+".length false) bs) "+name+"_card_image_pred ∧",
        "    "+ns+"ExactListing ("+ns+"basisValues "+ns+"xorVector (List.replicate "+str(m)+" false) cs) "+name+"_card_kernel_pred ∧",
        "    bs.length = "+str(r)+" ∧ cs.length = "+str(k)+" ∧ "+str(m)+" = bs.length + cs.length := by",
        "  obtain ⟨bs,cs,hb,hc,hr⟩ := "+ns+"matrixRankNullityExists "+str(m)+" "+a,
        "  exact ⟨bs,cs,hb,hc,"+name+"_basis_image_dimension bs hb,",
        "    "+name+"_basis_kernel_dimension cs hc,hr⟩"])

EFFICIENT_SUFFIXES=("_efficient_factor","_efficient_left","_efficient_right","_efficient_decode_encode",
    "_efficient_encode_decode","_efficient_blocks","_efficient_coordinates","_efficient_image_injective")

def emit_efficient_certificate(name,case,rank):
    palace.require(name in NAMES,"unsupported projection name")
    m=len(case["edges"]);n=len(case["vertices"])
    data=matrix_certificates.build(rank["boundary"],m)
    r,k=data["rank"],data["nullity"]
    palace.require(r==rank["rank"] and k==m-r,"independent rank mismatch")
    p=name+"_efficient";ns="Palace.GraphContract."
    a=name+"_rank_boundary_matrix"
    body=[]
    for key in ("basis","coordinates","left_inverse","section","decode","encode"):
        body.append("def "+p+"_"+key+"_matrix : List (List Bool) := "+bool_matrix(data[key]))
    b,c,l,s,t,u=(p+"_"+key+"_matrix" for key in ("basis","coordinates","left_inverse","section","decode","encode"))
    comp=ns+"composeRows ";ident=ns+"recursiveIdentity "
    limits=["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in"]
    for suffix,width,left,right,target in (
        ("factor",m,b,c,a),("left",r,l,b,ident+str(r)),("right",r,c,s,ident+str(r)),
        ("decode_encode",m,t,u,ident+str(m)),("encode_decode",m,u,t,ident+str(m)),
        ("blocks",m,a,t,b+".map (fun row => row ++ List.replicate "+str(k)+" false)")):
        body.extend(limits+["theorem "+p+"_"+suffix+" : "+comp+str(width)+" "+left+" "+right+" = "+target+" := rfl"])
    term=ns+"UniformWidth.nil"
    for _ in range(n):
        term="("+ns+"UniformWidth.cons rfl "+term+")"
    body.extend(["theorem "+p+"_width : "+ns+"UniformWidth "+str(r)+" "+b+" := "+term])
    app=ns+"matrixApply "
    body.extend(limits+["theorem "+p+"_coordinates (x : List Bool) (hx : x.length = "+str(m)+") :",
        "    ∃ v z : List Bool, v.length = "+str(r)+" ∧ z.length = "+str(k)+" ∧",
        "      "+app+t+" (v ++ z) = x ∧ "+app+a+" x = "+app+b+" v ∧",
        "      (∀ vv zz : List Bool, vv.length = "+str(r)+" → zz.length = "+str(k)+" →",
        "        "+app+t+" (vv ++ zz) = x → vv = v ∧ zz = z) :=",
        "  "+ns+"certifiedSplitCoordinates "+str(m)+" "+str(r)+" "+str(k)+" "+a+" "+b+" "+t+" "+u,
        "    rfl rfl "+p+"_decode_encode "+p+"_encode_decode "+p+"_blocks "+p+"_width x hx"])
    body.extend(limits+["theorem "+p+"_image_injective (v z : List Bool) (hv : v.length = "+str(r)+")",
        "    (hz : z.length = "+str(r)+") (h : "+app+b+" v = "+app+b+" z) : v = z :=",
        "  "+ns+"certifiedImageInjective "+str(r)+" "+b+" "+l+" "+p+"_left v z hv hz h"])
    return "\n".join(body),data

CHAIN_SUFFIXES=("_boundary_square","_cycle_lift","_kills_boundary","_coordinate_section",
    "_split","_row_forward","_row_back","_row_kernel","_boundary_action","_class_equivalence","_representative")

def emit_chain_fixture(name,a,m,d,p):
    palace.require(name in ("unfilled_triangle","filled_triangle","empty_pair") or
        name in {f"complex_{case}_degree_{k}" for case,dims,_ in complex_certificates.fixtures()
                 for k in range(len(dims))},"unknown chain fixture")
    data=chain_certificates.build(a,m,d,p)
    n=len(a);h=data["betti"];prefix="chain_"+name;ns="Palace.GraphContract."
    body=[]
    values={"a":a,"d":d,"j":data["representatives"],"q":data["quotient_coordinates"],
            "l":data["boundary_lift"],"g":data["noncycle_lift"],
            "r":data["row_trace"]["reduced"],"t":data["row_trace"]["transform"],
            "v":data["row_trace"]["inverse"]}
    for key,value in values.items():
        body.append("def "+prefix+"_"+key+" : List (List Bool) := "+bool_matrix(value))
    a,d,j,q,l,g,r,t,v=(prefix+"_"+key for key in values)
    comp=ns+"composeRows ";ident=ns+"recursiveIdentity ";app=ns+"matrixApply "
    def zero(n,w):
        return "List.replicate "+str(n)+" (List.replicate "+str(w)+" false)"
    def veczero(n):
        return "List.replicate "+str(n)+" false"
    def product(w,x,y):
        return comp+str(w)+" "+x+" "+y
    for suffix,statement in (
        ("boundary_square",product(p,a,d)+" = "+zero(n,p)),
        ("cycle_lift",product(h,a,j)+" = "+zero(n,h)),
        ("kills_boundary",product(p,q,d)+" = "+zero(h,p)),
        ("coordinate_section",product(h,q,j)+" = "+ident+str(h)),
        ("split",ns+"matrixXor ("+ns+"matrixXor ("+product(m,d,l)+") ("+product(m,j,q)+")) ("+product(m,g,a)+") = "+ident+str(m)),
        ("row_forward",product(m,t,a)+" = "+r),
        ("row_back",product(n,v,t)+" = "+ident+str(n))):
        body.append("theorem "+prefix+"_"+suffix+" : "+statement+" := rfl")
    body.extend(["theorem "+prefix+"_row_kernel (x : List Bool) :",
        "    "+app+a+" x = "+veczero(n)+" ↔ "+app+r+" x = "+veczero(n)+" :=",
        "  "+ns+"certifiedRowKernel "+str(m)+" "+str(n)+" "+a+" "+t+" "+v+" "+r,
        "    rfl rfl rfl "+prefix+"_row_forward "+prefix+"_row_back x",
        "theorem "+prefix+"_boundary_action (x : List Bool) :",
        "    "+app+a+" ("+app+d+" x) = "+veczero(n)+" :=",
        "  "+ns+"certifiedZeroComposition "+str(p)+" "+a+" "+d+" "+prefix+"_boundary_square x",
        "theorem "+prefix+"_class_equivalence (x y : List Bool)",
        "    (hx : x.length = "+str(m)+") (hy : y.length = "+str(m)+")",
        "    (cx : "+app+a+" x = "+veczero(n)+") (cy : "+app+a+" y = "+veczero(n)+") :",
        "    "+app+q+" x = "+app+q+" y ↔",
        "      ∃ z : List Bool, z.length = "+str(p)+" ∧ "+app+d+" z = "+ns+"xorVector x y :=",
        "  "+ns+"certifiedHomologyClass "+str(m)+" "+str(p)+" "+a+" "+d+" "+j+" "+q+" "+l+" "+g,
        "    rfl rfl rfl rfl "+prefix+"_split "+prefix+"_kills_boundary x y hx hy cx cy",
        "theorem "+prefix+"_representative (x : List Bool) (hx : x.length = "+str(h)+") :",
        "    "+app+a+" ("+app+j+" x) = "+veczero(n)+" ∧ "+app+q+" ("+app+j+" x) = x :=",
        "  "+ns+"certifiedHomologyRepresentative "+str(h)+" "+a+" "+j+" "+q,
        "    "+prefix+"_cycle_lift "+prefix+"_coordinate_section x hx"])
    return "\n".join(body),data

def emit_complex_fixture(name,dimensions,maps):
    palace.require(name in ("circle","disk","double_face","empty"),"unknown complex fixture")
    data=complex_certificates.build(dimensions,maps)
    names=[];body=[];ns="Palace.GraphContract."
    dims=data["ranks"];betti=data["betti"]
    prefix="complex_"+name
    # Audit the local dimension statement; the underlying matrix identities
    # are checked transitively by Lean and retained in the generated source.
    local=[]
    for k in range(len(dimensions)):
        tag=prefix+"_degree_"+str(k)
        a,m,d,p=complex_certificates.pair(dimensions,maps,k)
        code,certificate=emit_chain_fixture(tag,a,m,d,p)
        palace.require(certificate==data["degrees"][k],"degree certificate changed")
        body.append(code)
        base="chain_"+tag
        h=betti[k];r=dims[k];s=dims[k+1]
        theorem=tag+"_dimension"
        body.extend(["set_option maxHeartbeats 8000000 in","set_option maxRecDepth 4096 in",
            "theorem "+theorem+" : "+str(m)+" = "+str(r)+"+("+str(s)+"+"+str(h)+") :=",
            "  "+ns+"certifiedHomologyDimension "+ " ".join(map(str,(m,p,h,r,s))),
            "    "+" ".join(base+"_"+key for key in ("a","d","j","q","l","g")),
            "    rfl rfl rfl rfl rfl "+base+"_split "+base+"_kills_boundary",
            "    "+base+"_cycle_lift "+base+"_coordinate_section "+base+"_boundary_square rfl rfl"])
        local.append(theorem);names.append(theorem)
    balance=ns+"RankBalanced.nil"
    for theorem in reversed(local):
        balance="("+ns+"RankBalanced.cons "+theorem+" "+balance+")"
    dimlist=nat_list(dimensions);bettilist=nat_list(betti)
    body.extend(["theorem "+prefix+"_euler :",
        "    ("+ns+"paritySums "+dimlist+").1+("+ns+"paritySums "+bettilist+").2 =",
        "    ("+ns+"paritySums "+dimlist+").2+("+ns+"paritySums "+bettilist+").1 :=",
        "  "+ns+"finiteEulerPoincare "+balance])
    names.append(prefix+"_euler")
    return "\n".join(body),names,data

def emit_persistence_fixture():
    stages,links=homology_maps.fixture()
    data=homology_maps.persistence(stages,links)
    ns="Palace.GraphContract.";comp=ns+"composeRows "
    names=[];body=[]
    def define(name,mat):
        body.append("def "+name+" : List (List Bool) := "+bool_matrix(mat))
        return name
    def fact(name,statement):
        body.append("theorem "+name+" : "+statement+" := rfl")
        names.append(name)
    def prod(w,a,b):
        return comp+str(w)+" "+a+" "+b
    for i,(dims,maps) in enumerate(stages):
        for k,mat in enumerate(maps,1):
            define(f"persist_d_{i}_{k}",mat)
    for i,f in enumerate(links):
        sc=data["steps"][i]["source"];tc=data["steps"][i]["target"]
        for k,mat in enumerate(f):
            m=stages[i][0][k];h=sc["betti"][k]
            a=define(f"persist_f_{i}_{k}",mat)
            j=define(f"persist_j_{i}_{k}",sc["degrees"][k]["representatives"])
            q=define(f"persist_q_{i}_{k}",tc["degrees"][k]["quotient_coordinates"])
            z=define(f"persist_z_{i}_{k}",sc["degrees"][k]["cycle_split"]["kernel"])
            qs=define(f"persist_qs_{i}_{k}",sc["degrees"][k]["quotient_coordinates"])
            u=define(f"persist_h_{i}_{k}",data["steps"][i]["induced"][k])
            zdim=sc["degrees"][k]["cycle_split"]["nullity"]
            fact(f"persist_induced_{i}_{k}",prod(h,q,"("+prod(h,a,j)+")")+" = "+u)
            fact(f"persist_cycle_factor_{i}_{k}",prod(zdim,q,"("+prod(zdim,a,z)+")")+
                 " = "+prod(zdim,u,"("+prod(zdim,qs,z)+")"))
            if k:
                fact(f"persist_commute_{i}_{k}",prod(m,f"persist_d_{i+1}_{k}",a)+
                     " = "+prod(m,f"persist_f_{i}_{k-1}",f"persist_d_{i}_{k}"))
    composed=[matrix_certificates._multiply(u,v,stages[0][0][k])
              for k,(u,v) in enumerate(zip(links[1],links[0]))]
    direct=homology_maps.build(stages[0],stages[2],composed)
    for k,mat in enumerate(direct["induced"]):
        h=data["betti"][0][k]
        u=define(f"persist_direct_{k}",mat)
        fact(f"persist_composition_{k}",prod(h,f"persist_h_1_{k}",f"persist_h_0_{k}")+" = "+u)
    return "\n".join(body),names,{"stages":stages,"links":links,"certificate":data,
        "direct_composite":direct["induced"]}

def emit_interval_fixture(persistence_case):
    p=persistence_case["certificate"]
    intervals=persistence_intervals.reconstruct(p["betti"],p["rank_table"])
    n=len(p["betti"]);d=len(p["betti"][0])
    ranks={(row["start"],row["end"]):row["ranks"] for row in p["rank_table"]}
    ns="Palace.GraphContract."
    body=[];names=[]
    def fact(name,statement,proof):
        body.append("theorem "+name+" : "+statement+" := "+proof)
        names.append(name)
    def rho(k,i,j):
        return 0 if i<0 or j>=n else ranks[i,j][k]
    for k in range(d):
        cell=f"barcode_cell_{k}"
        body.append("def "+cell+" : Nat → Nat → Nat")
        for row in intervals:
            if row["degree"]==k:
                body.append("  | "+str(row["birth"])+", "+str(n-1-row["last"])+" => "+str(row["multiplicity"]))
        body.append("  | _, _ => 0")
        for i in range(n):
            for j in range(i,n):
                r=rho(k,i,j)
                suffix=f"{k}_{i}_{j}"
                fact("barcode_rank_"+suffix,
                     ns+"rectangleRank "+cell+" "+str(i+1)+" "+str(n-j)+" = "+str(r),"rfl")
                fact("barcode_square_"+suffix,
                     str(r)+" + "+str(rho(k,i-1,j+1))+" = "+
                     str(rho(k,i-1,j))+" + "+str(rho(k,i,j+1))+" + "+
                     cell+" "+str(i)+" "+str(n-1-j),
                     ns+"rectangleRankSquare "+cell+" "+str(i)+" "+str(n-1-j))
    return "\n".join(body),names,{"intervals":intervals,
        "endpoint_convention":"closed_discrete_observation_window",
        "rank_roundtrip_checked":True,"interval_basis_isomorphism_checked":False}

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
        trace, data=emit_schedule(name,case)
        parts.append(trace)
        endpoint,order=emit_endpoint_contract(name,case,data)
        parts.append(endpoint)
        connectivity,components=emit_connectivity(name,case)
        parts.append(connectivity)
        homology,homology_data=emit_homology(name,case,components)
        parts.append(homology)
        rank,rank_witness=emit_rank(name,case)
        parts.append(rank)
        parts.append(emit_linear(name,case,rank_witness))
        direct,direct_data=emit_direct_sum(name,case,rank_witness)
        parts.append(direct)
        parts.append(emit_composition(name,case,rank_witness))
        parts.append(emit_kernel_image(name,case,rank_witness))
        cardinality,cardinality_data=emit_cardinality(name,case,rank_witness)
        parts.append(cardinality)
        parts.append(emit_fiber(name,case,rank_witness))
        parts.append(emit_invariance(name,case,rank_witness))
        basis_code,basis_data=emit_basis_dimension(name,case,rank_witness)
        parts.append(basis_code)
        parts.append(emit_matrix_generation(name,case,rank_witness))
        parts.append(emit_general_rank(name,case,rank_witness))
        parts.append(emit_matrix_basis_exists(name,case,rank_witness))
        efficient_code,efficient_data=emit_efficient_certificate(name,case,rank_witness)
        parts.append(efficient_code)
        names.extend("Palace.FullProjection."+name+s for s in EFFICIENT_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in MATRIX_BASIS_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in GENERAL_RANK_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in MATRIX_GENERATION_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in BASIS_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in INVARIANCE_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in FIBER_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in CARDINALITY_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in KERNEL_IMAGE_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in COMPOSITION_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in DIRECT_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in LINEAR_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in RANK_SUFFIXES)
        names.extend("Palace.FullProjection."+name+s for s in ("_homology_word_identification","_homology_alphabet","_homology_root_section","_homology_euler"))
        names.extend("Palace.FullProjection."+name+s for s in ("_components_partition","_components_count"))
        names.extend("Palace.FullProjection."+name+s for s in ("_trace_endpoint_rows","_trace_endpoint_covered_zero"))
        names.append("Palace.FullProjection."+name+"_trace_covered_zero")
        names.extend("Palace.FullProjection."+name+s for s in ("_reconstruction","_expansion"))
        cases[name]={"vertices":len(case["vertices"]),"edges":len(case["edges"]),
                     "beta1":case["metrics"]["beta1"],
                     "witness_sha256":palace.digest(palace.encode(case)),
                     "schedule":data,
                     "connectivity":components,
                     "homology_presentation":homology_data,
                     "boundary_rank_witness":rank_witness,
                     "direct_sum_witness":direct_data,
                     "finite_cardinality":cardinality_data,
                     "efficient_matrix_certificate":efficient_data,
                     "efficient_matrix_certificate_sha256":palace.digest(palace.encode(efficient_data)),
                     "greedy_basis_software":basis_data,
                     "greedy_basis_software_sha256":palace.digest(palace.encode(basis_data)),
                     "finite_cardinality_sha256":palace.digest(palace.encode(cardinality_data)),
                     "direct_sum_witness_sha256":palace.digest(palace.encode(direct_data)),
                     "boundary_rank_witness_sha256":palace.digest(palace.encode(rank_witness)),
                     "homology_presentation_sha256":palace.digest(palace.encode(homology_data)),
                     "connectivity_sha256":palace.digest(palace.encode(components)),
                     "endpoint_order":order,
                     "endpoint_input_sha256":palace.digest(palace.encode({"edges":case["edges"],"order":order})),
                     "schedule_sha256":palace.digest(palace.encode(data))}
    chain_cases={}
    for name,a,m,d,p in chain_certificates.fixtures():
        code,data=emit_chain_fixture(name,a,m,d,p)
        parts.append(code)
        names.extend("Palace.FullProjection.chain_"+name+s for s in CHAIN_SUFFIXES)
        chain_cases[name]={"a":a,"input_width":m,"d":d,"next_width":p,"certificate":data,
                           "certificate_sha256":palace.digest(palace.encode(data))}
    complex_cases={}
    for name,dimensions,maps in complex_certificates.fixtures():
        code,local,data=emit_complex_fixture(name,dimensions,maps)
        parts.append(code)
        names.extend("Palace.FullProjection."+n for n in local)
        complex_cases[name]={"dimensions":dimensions,"maps":maps,"certificate":data,
                             "certificate_sha256":palace.digest(palace.encode(data))}
    code,local,persistence_case=emit_persistence_fixture()
    parts.append(code)
    names.extend("Palace.FullProjection."+n for n in local)
    code,local,interval_case=emit_interval_fixture(persistence_case)
    parts.append(code)
    names.extend("Palace.FullProjection."+n for n in local)
    parts.append("end Palace.FullProjection")
    parts.extend("#print axioms "+n for n in names if n not in ABSTRACT)
    code=("\n".join(parts)+"\n").encode()
    palace.require(len(code)<=500000,"generated source too large")
    return code,names,{"graph_witnesses_sha256":palace.digest(raw),"cases":cases,
                      "abstract_contract_sha256":palace.digest(contract.encode()),"chain_cases":chain_cases,"complex_cases":complex_cases,"persistence_case":persistence_case,
                      "persistence_sha256":palace.digest(palace.encode(persistence_case)),
                      "interval_case":interval_case,"interval_sha256":palace.digest(palace.encode(interval_case))}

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
        run=subprocess.run([lean,str(path)],cwd=tmp,capture_output=True,text=True,timeout=300)
        palace.require(run.returncode==0 and "warning:" not in run.stdout+run.stderr,
                       "full projection kernel rejected: "+(run.stdout+run.stderr)[:10000])
        axioms=parse_axioms(run.stdout,names)
        palace.require(path.read_bytes()==code,"proof source changed during replay")
    report={"schema_version":1,"status":"kernel_checked_endpoint_incidence_schedule_and_fixed_projection_cycle_spaces",
            "basis":"synthetic software graphs only","scientific_status":"UNASSURED",
            "authorization":"NONE","lean_version":ver.stdout.strip().splitlines()[0],
            "theorem_names":names,"transitive_axioms":axioms,
            "source_sha256":palace.digest(code),**binding,
            "general_graph_theorem_unconditional":False,
            "forest_zero_derived_from_elimination_schedule":True,
            "fixed_projection_schedule_instances_kernel_checked":True,
            "fixed_projection_endpoint_rows_kernel_checked":True,
            "endpoint_cycle_row_cycle_equivalence_kernel_checked":True,
            "all_spanning_forests_admit_schedule_formally_proved":False,
            "python_implementation_formally_refined":False,
            "h0_kernel_certified":False,
            "fixed_projection_connectivity_partition_kernel_checked":True,
            "fixed_projection_distinct_label_count_kernel_checked":True,
            "h0_word_relation_identification_kernel_checked":True,
            "fixed_projection_euler_count_identity_kernel_checked":True,
            "fixed_projection_boundary_split_factorization_kernel_checked":True,
            "fixed_projection_rank_count_identities_kernel_checked":True,
            "general_matrix_rank_dimension_theorem_kernel_checked":False,
            "matrix_action_additivity_kernel_checked":True,
            "fixed_projection_split_actions_on_basis_words_kernel_checked":True,
            "conditional_kernel_split_kernel_checked":True,
            "finite_boolean_vector_word_completeness_kernel_checked":True,
            "fixed_projection_split_actions_on_all_fixed_length_vectors_kernel_checked":True,
            "fixed_projection_direct_sum_matrix_identities_kernel_checked":True,
            "conditional_split_pair_uniqueness_kernel_checked":True,
            "general_rank_nullity_kernel_checked":False,
            "fixed_projection_kernel_image_unique_coordinates_kernel_checked":True,
            "finite_boolean_vector_exact_listing_kernel_checked":True,
            "fixed_projection_kernel_image_exact_listings_kernel_checked":True,
            "fixed_projection_cardinality_product_kernel_checked":True,
            "conditional_additive_fiber_exact_listing_kernel_checked":True,
            "fixed_projection_coordinate_product_listing_kernel_checked":True,
            "conditional_euler_count_balance_kernel_checked":True,
            "exact_listing_cardinality_invariance_kernel_checked":True,
            "conditional_enumeration_independent_fiber_cardinality_kernel_checked":True,
            "fixed_projection_enumeration_independent_cardinality_kernel_checked":True,
            "general_basis_existence_kernel_checked":False,
            "conditional_finite_subset_sum_basis_existence_kernel_checked":True,
            "exact_subset_sum_basis_dimension_uniqueness_kernel_checked":True,
            "fixed_projection_subset_sum_basis_dimension_kernel_checked":True,
            "arbitrary_boolean_matrix_exact_witness_generation_kernel_checked":True,
            "fixed_projection_generated_matrix_witness_counts_kernel_checked":True,
            "general_boolean_matrix_cardinality_product_kernel_checked":True,
            "general_boolean_matrix_rank_nullity_for_exact_bases_kernel_checked":True,
            "general_boolean_matrix_basis_existence_kernel_checked":True,
            "general_boolean_matrix_rank_nullity_existence_kernel_checked":True,
            "fixed_projection_matrix_basis_existence_and_dimensions_kernel_checked":True,
            "conditional_split_certificate_action_kernel_checked":True,
            "fixed_projection_efficient_split_certificate_kernel_checked":True,
            "efficient_elimination_algorithm_formally_refined":False,
            "conditional_row_kernel_equivalence_kernel_checked":True,
            "conditional_chain_class_coordinate_contract_kernel_checked":True,
            "fixed_chain_pair_certificates_kernel_checked":True,
            "general_chain_complex_homology_kernel_checked":False,
            "conditional_homology_dimension_kernel_checked":True,
            "general_finite_rank_balance_euler_kernel_checked":True,
            "fixed_finite_complex_euler_kernel_checked":True,
            "conditional_induced_homology_map_kernel_checked":True,
            "fixed_persistence_map_identities_kernel_checked":True,
            "general_persistence_barcode_kernel_checked":False,
            "general_rectangular_rank_grid_inversion_kernel_checked":True,
            "fixed_interval_rank_reconstruction_kernel_checked":True,
            "interval_module_basis_isomorphism_kernel_checked":False,
            "general_row_composition_action_kernel_checked":True,
            "fixed_projection_coordinate_action_isomorphism_kernel_checked":True,
            "fixed_projection_boundary_block_action_kernel_checked":True,
            "general_column_product_row_product_equivalence_kernel_checked":False,
            "limitations":["General reconstruction derives forest-zero from a finite elimination schedule, chord seeds, coverage and valid parity equations; XOR closure, chord coordinates and expansion remain hypotheses.",
                           "Concrete cycle formulas and instantiated schedule proofs cover the two selected one-cycle projections only; Lean checks endpoint-derived row equality. Typed graph extraction and serialization remain trusted Python operations.",
                           "Connectivity and vertex-word equivalence are checked for the supplied endpoint/vertex inventories; no formal vector-space quotient isomorphism or dimension theorem. Euler checks are concrete integer count identities. Boundary matrix factorization and one-sided inverse identities are checked on concrete matrices; the split map identities are separately checked for all finite coordinate words and all fixed-length Boolean lists using constructive encoding, additivity and basis agreement. The row-combination product has a general action composition theorem; its equality with the column-indexed product is checked for the fixed matrix pairs only. The fixed direct-sum encode/decode actions are checked as inverse additive maps on equal-length Boolean lists, with boundary block action; fixed projection kernel/image elements have unique coordinates of the stated lengths. Exact duplicate-free listings and their cardinality product are checked for the fixed projections. A general conditional fiber-listing theorem covers exponent-two additive maps with explicit representatives and exact image/kernel listings; the fixed coordinate product listing and Euler balance are instantiated separately. Exact finite listings of the same predicate have equal length; the conditional fiber cardinality theorem and fixed projection counts now hold for any exact listings of the specified predicates. A conditional finite subset-sum basis existence and dimension uniqueness theorem is proved for explicit additive laws, membership decisions and exact finite listings. The separate Python greedy elimination is not formally refined to the Lean construction. Arbitrary finite Boolean matrix actions now have constructive exact image and kernel listings and a deterministic image representative; fixed generated counts are proved symbolically without evaluating large listings. The general Boolean matrix cardinality product has no externally supplied listing or representative hypotheses, and rank-nullity holds for any supplied exact subset-sum bases. Exact subset-sum basis existence and the rank-nullity identity are instantiated for arbitrary finite Boolean matrix actions using restricted additive laws. Conventional vector-space library dimension, efficient executable basis refinement and general chain-complex homology remain unformalized.",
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
