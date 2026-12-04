import os
from itertools import combinations
import subprocess
from pathlib import Path
import tempfile
import unittest

import evidence_topology as topology
import formal_graph as formal
import graph_witnesses as witnesses
import palace


class GraphContractTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        palace.demo(self.root/"demo")
        self.snapshots=topology.bundle_snapshots(self.root/"demo")

    def test_leaf_order(self):
        edges=[[0,1],[0,2],[1,2],[2,3]]
        cert=witnesses.make_certificate(4,edges)
        order=formal.leaf_order(4,edges,cert["forest"])
        left=set(cert["forest"])
        for v,i in order:
            self.assertEqual([j for j in left if v in edges[j]],[i])
            left.remove(i)
        self.assertFalse(left)

    def test_deterministic_full_projection_source(self):
        code,names,binding=formal.source_for(self.snapshots)
        self.assertEqual((code,names,binding),formal.source_for(self.snapshots))
        self.assertEqual(len(names),258)
        self.assertEqual(binding["cases"]["full_graph"]["edges"],18)
        self.assertEqual(binding["cases"]["evidence_projection"]["edges"],15)
        self.assertIn(b"(e17 : Bool)",code)
        self.assertIn(b"theorem full_graph_expansion",code)

    def test_scope_rejects_acyclic_graph(self):
        edges=[[0,1]]
        case={"vertices":["a","b"],"edges":edges,
              "certificate":witnesses.make_certificate(2,edges)}
        with self.assertRaisesRegex(ValueError,"one-cycle"):
            formal.emit_case("full_graph",case)

    def test_axiom_parser_fail_closed(self):
        name="Palace.Test"
        line="'"+name+"' does not depend on any axioms"
        self.assertEqual(formal.parse_axioms(line,[name]),{name:[]})
        for output in ("",line+"\n"+line,"'Palace.Test' depends on axioms: [sorryAx]"):
            with self.assertRaises(ValueError):
                formal.parse_axioms(output,[name])

    def test_schedule_contract_inventory(self):
        code,names,_=formal.source_for(self.snapshots)
        for name in ("parityZero","scheduleZero","forestZeroFromSchedule","reconstructFromSchedule"):
            self.assertIn("Palace.GraphContract."+name,names)
            self.assertIn(("theorem "+name).encode(),code)
        self.assertIn(b"inductive Schedule",code)

    def test_schedule_rows_and_coverage_exhaustive(self):
        possible=list(combinations(range(5),2))
        for mask in range(1<<len(possible)):
            edges=[list(e) for i,e in enumerate(possible) if mask & (1<<i)]
            cert=witnesses.make_certificate(5,edges)
            case={"vertices":list(range(5)),"edges":edges,"certificate":cert}
            data=formal.schedule_data(case)
            self.assertEqual(set(data["seeds"]),set(range(len(edges)))-set(cert["forest"]))
            known=set(data["seeds"])
            for v,i in data["steps"]:
                self.assertEqual(data["rows"][v][0],i)
                self.assertNotIn(i,known)
                self.assertTrue(set(data["rows"][v][1:])<=known)
                known.add(i)
            self.assertEqual(known,set(range(len(edges))))
            self.assertEqual(sorted(data["done"]),list(range(len(edges))))
            self.assertEqual([v for v,k in formal.endpoint_order(case,data)],list(range(5)))
            for v,row in enumerate(data["rows"]):
                self.assertEqual(sorted(row),[i for i,e in enumerate(edges) if v in e])

    def test_unknown_membership_refuses(self):
        with self.assertRaisesRegex(ValueError,"unknown elimination"):
            formal.known_term([0,1],[2])

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_actual_schedule_tree_and_multiple_chords(self):
        parts=[palace.read(formal.CONTRACT).decode("utf-8"),"namespace Palace.FullProjection"]
        names=[]
        for name,edges in (("full_graph",[[0,1],[1,2],[2,3]]),
                           ("evidence_projection",[list(e) for e in combinations(range(4),2)])):
            case={"vertices":list(range(4)),"edges":edges,
                  "certificate":witnesses.make_certificate(4,edges)}
            code,data=formal.emit_schedule(name,case)
            self.assertEqual(len(data["seeds"]),0 if name=="full_graph" else 3)
            parts.append(code)
            endpoint,order=formal.emit_endpoint_contract(name,case,data)
            parts.append(endpoint)
            connectivity,components=formal.emit_connectivity(name,case)
            parts.append(connectivity)
            homology,hdata=formal.emit_homology(name,case,components)
            parts.append(homology)
            rank,rank_witness=formal.emit_rank(name,case)
            parts.append(rank)
            parts.append(formal.emit_linear(name,case,rank_witness))
            direct,_=formal.emit_direct_sum(name,case,rank_witness)
            parts.append(direct)
            parts.append(formal.emit_composition(name,case,rank_witness))
            parts.append(formal.emit_kernel_image(name,case,rank_witness))
            card,_=formal.emit_cardinality(name,case,rank_witness)
            parts.append(card)
            parts.append(formal.emit_fiber(name,case,rank_witness))
            parts.append(formal.emit_invariance(name,case,rank_witness))
            basis,_=formal.emit_basis_dimension(name,case,rank_witness)
            parts.append(basis)
            parts.append(formal.emit_matrix_generation(name,case,rank_witness))
            names.extend("Palace.FullProjection."+name+s for s in formal.MATRIX_GENERATION_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.BASIS_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.INVARIANCE_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.FIBER_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.CARDINALITY_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.KERNEL_IMAGE_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.COMPOSITION_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.DIRECT_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.LINEAR_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in formal.RANK_SUFFIXES)
            names.extend("Palace.FullProjection."+name+s for s in ("_homology_word_identification","_homology_alphabet","_homology_root_section","_homology_euler"))
            names.extend("Palace.FullProjection."+name+s for s in ("_components_partition","_components_count"))
            names.extend("Palace.FullProjection."+name+s for s in ("_trace_covered_zero","_trace_endpoint_rows","_trace_endpoint_covered_zero"))
        parts.append("end Palace.FullProjection")
        parts.extend("#print axioms "+n for n in names)
        path=self.root/"TraceFixtures.lean"
        path.write_text("\n".join(parts)+"\n",encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    def test_endpoint_rows_reject_missing_edge(self):
        edges=[[0,1],[0,2],[1,2]]
        case={"vertices":list(range(4)),"edges":edges,
              "certificate":witnesses.make_certificate(4,edges)}
        data=formal.schedule_data(case)
        self.assertEqual(formal.endpoint_order(case,data)[3],[3,0])
        data["rows"][0].pop()
        with self.assertRaisesRegex(ValueError,"endpoint row mismatch"):
            formal.endpoint_order(case,data)

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_kernel_rejects_false_endpoint_row_equality(self):
        # The row [0] falsely omits edge 1 incident on vertex 0.
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        path=self.root/"FalseRow.lean"
        for row,expected in (("[[0, 1]]",True),("[[0]]",False)):
            path.write_text(contract+"\n theorem endpointControl : ("+row+
                " : List (List Nat)) = Palace.GraphContract.rowsFor [(0,1),(0,2)] [(0,0)] := rfl\n",
                encoding="utf-8")
            run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                               capture_output=True,text=True,timeout=120)
            self.assertEqual(run.returncode==0,expected,run.stdout+run.stderr)
            if not expected:
                self.assertIn("error:",run.stdout+run.stderr)

    def test_connectivity_disconnected_and_isolated(self):
        edges=[[0,1],[1,2],[3,4]]
        case={"vertices":list(range(6)),"edges":edges,
              "certificate":witnesses.make_certificate(6,edges)}
        data=formal.connectivity_data(case)
        self.assertEqual(data["labels"],[0,0,0,3,3,5])
        self.assertEqual(data["roots"],[0,3,5])
        self.assertEqual(data["paths"][5],[5])
        for v,path in enumerate(data["paths"]):
            self.assertEqual(path[0],v)
            self.assertEqual(path[-1],data["labels"][v])
            self.assertTrue(all(sorted([a,b]) in edges for a,b in zip(path,path[1:])))

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_kernel_rejects_wrong_component_count(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        path=self.root/"CountControl.lean"
        for count,expected in ((3,True),(2,False)):
            path.write_text(contract+"\ntheorem countControl : (Palace.GraphContract.distinctLabels [0,0,3,3,5]).length = "+str(count)+" := rfl\n",encoding="utf-8")
            run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                               capture_output=True,text=True,timeout=120)
            self.assertEqual(run.returncode==0,expected,run.stdout+run.stderr)
            if not expected:
                self.assertIn("error:",run.stdout+run.stderr)

    def test_homology_counts_include_negative_euler(self):
        for edges,expected in (([[0,1],[1,2],[3,4]],3),
                               ([list(e) for e in combinations(range(6),2)],-9)):
            case={"vertices":list(range(6)),"edges":edges,
                  "certificate":witnesses.make_certificate(6,edges)}
            components=formal.connectivity_data(case)
            code,data=formal.emit_homology("full_graph",case,components)
            self.assertEqual(data["euler_characteristic"],expected)
            self.assertEqual(data["component_count"]-data["chord_count"],expected)
            self.assertIn("Int.ofNat",code)
            self.assertEqual(sorted(data["root_alphabet"]),components["roots"])

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_actual_word_relation_controls(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem wordMoveControl : WordEq [(0,1)] [0] [1] :=
  WordEq.move [] (List.Mem.head [])
theorem wordCancelControl : WordEq [] [1,1] [] :=
  WordEq.cancel 1 []
theorem distinctRootWords : ¬ WordEq [] [0] [1] := by
  intro h
  have compatible : ∀ a b : Nat, (a,b) ∈ ([] : List (Nat × Nat)) → (a == 0) = (b == 0) := by
    intro a b hm
    cases hm
  have hp := wordParityInvariant (fun v => v == 0) compatible h
  have bad : true = false := hp
  cases bad
#print axioms wordMoveControl
#print axioms wordCancelControl
#print axioms distinctRootWords
"""
        path=self.root/"WordControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["wordMoveControl","wordCancelControl","distinctRootWords"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    def test_rank_witness_exhaustive_five_vertices(self):
        possible=list(combinations(range(5),2))
        for mask in range(1<<len(possible)):
            edges=[list(e) for i,e in enumerate(possible) if mask & (1<<i)]
            cert=witnesses.make_certificate(5,edges)
            case={"vertices":list(range(5)),"edges":edges,"certificate":cert}
            data=formal.rank_data(case)
            self.assertEqual(formal.validate_rank_data(case,data),len(cert["forest"]))
            # Independent column-span oracle: enumerate all edge selections.
            columns=[(1<<a)|(1<<b) for a,b in edges]
            span={0}
            for column in columns:
                span=span|{x^column for x in span}
            self.assertEqual(len(span),1<<data["rank"])

    def test_rank_witness_rejects_tampering(self):
        import copy
        edges=[[0,1],[0,2],[1,2]]
        case={"vertices":list(range(3)),"edges":edges,
              "certificate":witnesses.make_certificate(3,edges)}
        data=formal.rank_data(case)
        for key in ("boundary","basis","coordinates","left_inverse","right_inverse"):
            bad=copy.deepcopy(data)
            bad[key][0][0]=not bad[key][0][0]
            with self.subTest(key=key), self.assertRaises(ValueError):
                formal.validate_rank_data(case,bad)

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_kernel_rejects_wrong_matrix_product(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        path=self.root/"MatrixControl.lean"
        for rhs,expected in (("[[false]]",True),("[[true]]",False)):
            path.write_text(contract+"\ntheorem matrixControl : Palace.GraphContract.matrixProduct 1 [[true,true]] [[true],[true]] = "+rhs+" := rfl\n",encoding="utf-8")
            run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                               capture_output=True,text=True,timeout=120)
            self.assertEqual(run.returncode==0,expected,run.stdout+run.stderr)
            if not expected:
                self.assertIn("error:",run.stdout+run.stderr)

    def test_split_actions_all_vectors_small_graphs(self):
        def apply(a,x):
            return [bool(sum(v and w for v,w in zip(row,x))%2) for row in a]
        for edges in ([], [[0,1],[1,2]], [list(e) for e in combinations(range(4),2)]):
            case={"vertices":list(range(4)),"edges":edges,
                  "certificate":witnesses.make_certificate(4,edges)}
            d=formal.rank_data(case)
            a,b,c,l,s=(d[k] for k in ("boundary","basis","coordinates","left_inverse","right_inverse"))
            for width in (len(edges),d["rank"]):
                for mask in range(1<<width):
                    x=[bool(mask & (1<<i)) for i in range(width)]
                    if width==len(edges):
                        self.assertEqual(apply(a,x),apply(b,apply(c,x)))
                    if width==d["rank"]:
                        self.assertEqual(apply(l,apply(b,x)),x)
                        self.assertEqual(apply(c,apply(s,x)),x)

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_kernel_word_repetition_and_zero_rank(self):
        case={"vertices":list(range(3)),"edges":[],
              "certificate":witnesses.make_certificate(3,[])}
        d=formal.rank_data(case)
        parts=[palace.read(formal.CONTRACT).decode("utf-8"),"namespace Palace.FullProjection"]
        for key in ("boundary","basis","coordinates","left_inverse","right_inverse"):
            parts.append("def full_graph_rank_"+key+"_matrix : List (List Bool) := "+formal.bool_matrix(d[key]))
        parts.append(formal.emit_linear("full_graph",case,d))
        parts.append("theorem repeatedBasisControl : Palace.GraphContract.wordVector 3 [0,1,0] = [false,true,false] := rfl")
        parts.append("end Palace.FullProjection")
        names=["Palace.FullProjection.full_graph"+s for s in formal.LINEAR_SUFFIXES]+["Palace.FullProjection.repeatedBasisControl"]
        parts.extend("#print axioms "+n for n in names)
        path=self.root/"ZeroRank.lean"
        path.write_text("\n".join(parts)+"\n",encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_kernel_vector_encoder_controls(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem emptyEncodingControl : encodeVector [] = [] := rfl
theorem sparseEncodingControl : encodeVector [false,true,false,true] = [1,3] := rfl
theorem sparseRoundTripControl :
    wordVector 4 (encodeVector [false,true,false,true]) = [false,true,false,true] :=
  wordComplete [false,true,false,true]
theorem denseRoundTripControl :
    wordVector 4 (encodeVector [true,true,true,true]) = [true,true,true,true] :=
  wordComplete [true,true,true,true]
#print axioms emptyEncodingControl
#print axioms sparseEncodingControl
#print axioms sparseRoundTripControl
#print axioms denseRoundTripControl
"""
        path=self.root/"VectorControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["emptyEncodingControl","sparseEncodingControl","sparseRoundTripControl","denseRoundTripControl"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    def test_direct_sum_exhaustive_five_vertex_graphs(self):
        possible=list(combinations(range(5),2))
        for mask in range(1<<len(possible)):
            edges=[list(e) for i,e in enumerate(possible) if mask & (1<<i)]
            cert=witnesses.make_certificate(5,edges)
            case={"vertices":list(range(5)),"edges":edges,"certificate":cert}
            d=formal.rank_data(case)
            split=formal.direct_sum_data(case,d)
            self.assertEqual(split["rank"]+split["nullity"],len(edges))
            self.assertEqual(split["rank"],len(cert["forest"]))
            self.assertEqual(split["nullity"],len(cert["cycles"]))

    def test_direct_sum_all_vectors_and_kernel_block(self):
        def apply(a,x):
            return [bool(sum(v and w for v,w in zip(row,x))%2) for row in a]
        for edges in ([], [[0,1],[1,2]], [list(e) for e in combinations(range(4),2)]):
            case={"vertices":list(range(4)),"edges":edges,
                  "certificate":witnesses.make_certificate(4,edges)}
            d=formal.rank_data(case)
            split=formal.direct_sum_data(case,d)
            m=len(edges);r=split["rank"]
            for mask in range(1<<m):
                x=[bool(mask & (1<<i)) for i in range(m)]
                coord=apply(split["encode"],x)
                self.assertEqual(apply(split["decode"],coord),x)
                self.assertEqual(apply(split["encode"],apply(split["decode"],x)),x)
                self.assertEqual(not any(apply(d["boundary"],x)),not any(coord[:r]))

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_general_row_composition_ragged_and_empty_controls(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem rectangularAction (x : List Bool) :
    matrixApply (composeRows 3 [[true,false,true],[false,true,false]]
      [[true,false,true],[false,true,true],[true,true,false]]) x =
    matrixApply [[true,false,true],[false,true,false]]
      (matrixApply [[true,false,true],[false,true,true],[true,true,false]] x) :=
  composeRowsAction 3 _ _ x
theorem raggedAction (x : List Bool) :
    matrixApply (composeRows 1 [[true,true],[],[true]] [[false,true],[true]]) x =
    matrixApply [[true,true],[],[true]] (matrixApply [[false,true],[true]] x) :=
  composeRowsAction 1 _ _ x
theorem emptyComposition (x : List Bool) :
    matrixApply (composeRows 0 [[true],[]] []) x = [false,false] := rfl
theorem recursiveIdentityControl : recursiveIdentity 3 = identityMatrix 3 := rfl
#print axioms rectangularAction
#print axioms raggedAction
#print axioms emptyComposition
#print axioms recursiveIdentityControl
"""
        path=self.root/"CompositionControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["rectangularAction","raggedAction","emptyComposition","recursiveIdentityControl"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    def test_unique_kernel_image_coordinates_small_graphs(self):
        def apply(a,x):
            return tuple(bool(sum(v and w for v,w in zip(row,x))%2) for row in a)
        def vectors(n):
            return [tuple(bool(mask & (1<<i)) for i in range(n)) for mask in range(1<<n)]
        for edges in ([], [[0,1],[1,2]], [list(e) for e in combinations(range(4),2)]):
            case={"vertices":list(range(4)),"edges":edges,
                  "certificate":witnesses.make_certificate(4,edges)}
            rank=formal.rank_data(case)
            split=formal.direct_sum_data(case,rank)
            r,k=split["rank"],split["nullity"]
            xs=vectors(len(edges))
            boundary={x:apply(rank["boundary"],x) for x in xs}
            im=set(boundary.values())
            ker={x for x,y in boundary.items() if not any(y)}
            image_coords=[apply(rank["basis"],u) for u in vectors(r)]
            kernel_coords=[apply(split["decode"],(False,)*r+v) for v in vectors(k)]
            self.assertEqual(set(image_coords),im)
            self.assertEqual(set(kernel_coords),ker)
            self.assertEqual(len(set(image_coords)),len(image_coords))
            self.assertEqual(len(set(kernel_coords)),len(kernel_coords))
            self.assertEqual(len(xs),len(im)*len(ker))

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_split_and_block_action_controls(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem splitControl :
    ∃ a b : List Bool, a.length = 2 ∧ b.length = 1 ∧ a ++ b = [true,false,true] :=
  splitAtLength 2 1 [true,false,true] rfl
theorem splitEmptyControl :
    ∃ a b : List Bool, a.length = 0 ∧ b.length = 0 ∧ a ++ b = [] :=
  splitAtLength 0 0 [] rfl
theorem paddedBlockControl (x y : List Bool) (h : x.length = 2) :
    matrixApply [[true,false,false],[false,true,false]] (x ++ y) =
      matrixApply [[true,false],[false,true]] x :=
  matrixBlockAction (show UniformWidth 2 [[true,false],[false,true]] from
    UniformWidth.cons rfl (UniformWidth.cons rfl UniformWidth.nil)) x y 1 h
#print axioms splitControl
#print axioms splitEmptyControl
#print axioms paddedBlockControl
"""
        path=self.root/"KernelImageControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["splitControl","splitEmptyControl","paddedBlockControl"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    def test_cardinality_data_matches_exhaustive_small_graphs(self):
        possible=list(combinations(range(4),2))
        for mask in range(1<<len(possible)):
            edges=[list(e) for i,e in enumerate(possible) if mask & (1<<i)]
            case={"vertices":list(range(4)),"edges":edges,
                  "certificate":witnesses.make_certificate(4,edges)}
            rank=formal.rank_data(case)
            _,counts=formal.emit_cardinality("full_graph",case,rank)
            span={0}
            for a,b in edges:
                col=(1<<a)|(1<<b)
                span=span|{x^col for x in span}
            self.assertEqual(counts["domain_count"],1<<len(edges))
            self.assertEqual(counts["image_count"],len(span))
            self.assertEqual(counts["kernel_count"],(1<<len(edges))//len(span))
            self.assertEqual(counts["domain_count"],counts["image_count"]*counts["kernel_count"])

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_finite_listing_controls(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem zeroListingControl : bitVectors 0 = [[]] := rfl
theorem twoListingControl : bitVectors 2 =
    [[false,false],[false,true],[true,false],[true,true]] := rfl
theorem twoExactControl : ExactListing (bitVectors 2) (fun x => x.length = 2) :=
  bitVectorsExact 2
theorem tenCountControl : (bitVectors 10).length = 1024 := bitVectorsCount 10
#print axioms zeroListingControl
#print axioms twoListingControl
#print axioms twoExactControl
#print axioms tenCountControl
"""
        path=self.root/"ListingControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["zeroListingControl","twoListingControl","twoExactControl","tenCountControl"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    def test_product_listing_on_small_graphs(self):
        def apply(a,x):
            return tuple(bool(sum(v and w for v,w in zip(row,x))%2) for row in a)
        def vectors(n):
            return [tuple(bool(mask & (1<<i)) for i in range(n)) for mask in range(1<<n)]
        for edges in ([], [[0,1],[1,2]], [list(e) for e in combinations(range(4),2)]):
            case={"vertices":list(range(4)),"edges":edges,
                  "certificate":witnesses.make_certificate(4,edges)}
            rank=formal.rank_data(case)
            split=formal.direct_sum_data(case,rank)
            r,k=split["rank"],split["nullity"]
            listing=[apply(split["decode"],a+b) for a in vectors(r) for b in vectors(k)]
            self.assertEqual(len(listing),len(set(listing)))
            self.assertEqual(set(listing),set(vectors(len(edges))))

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_general_fiber_identity_and_count_controls(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem boolImageControl : ExactListing [false,true]
    (finiteImage (fun _ : Bool => True) (fun b => b)) := by
  constructor
  · intro y
    constructor
    · intro _h
      exact ⟨y,True.intro,rfl⟩
    · intro _h
      cases y
      · exact List.Mem.head [true]
      · exact List.Mem.tail false (List.Mem.head [])
  · apply DistinctList.cons
    · intro h
      cases h with
      | tail _ hm => cases hm
    · apply DistinctList.cons
      · intro h
        cases h
      · exact DistinctList.nil
theorem boolKernelControl : ExactListing [false]
    (finiteKernel (fun _ : Bool => True) (fun b => b) false) := by
  constructor
  · intro y
    constructor
    · intro h
      cases h with
      | head => exact ⟨True.intro,rfl⟩
      | tail _ hm => cases hm
    · intro h
      have hz : y = false := h.2
      rw [hz]
      exact List.Mem.head []
  · apply DistinctList.cons
    · intro h
      cases h
    · exact DistinctList.nil
theorem fiberIdentityControl :
    ExactListing (gridListing (fun y k => Bool.xor k y) [false,true] [false])
      (fun _ => True) := by
  apply fiberProductExact (fun _ : Bool => True) (fun b => b)
    Bool.xor Bool.xor false (fun b => b) [false,true] [false]
  · intro _ _ _ _
    exact True.intro
  · intro _ _ _ _
    rfl
  · intro x y
    cases x <;> cases y <;> rfl
  · exact xorLeftZero
  · exact xorSelfZero
  · intro y _h
    exact ⟨True.intro,rfl⟩
  · exact boolImageControl
  · exact boolKernelControl
theorem fiberCountControl :
    (gridListing (fun y k => Bool.xor k y) [false,true] [false]).length = 2 :=
  fiberProductCount Bool.xor (fun b => b) [false,true] [false]
theorem eulerBalanceControl : 6+3 = 8+1 :=
  eulerCountBalance 6 8 5 1 3 rfl rfl
#print axioms boolImageControl
#print axioms boolKernelControl
#print axioms fiberIdentityControl
#print axioms fiberCountControl
#print axioms eulerBalanceControl
"""
        path=self.root/"FiberControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["boolImageControl","boolKernelControl","fiberIdentityControl",
               "fiberCountControl","eulerBalanceControl"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_listing_invariance_controls(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem reversedBitListing : ExactListing [[true],[false]] (fun x : List Bool => x.length = 1) := by
  constructor
  · intro x
    constructor
    · intro h
      cases h with
      | head => rfl
      | tail _ hm =>
        cases hm with
        | head => rfl
        | tail _ ht => cases ht
    · intro h
      cases x with
      | nil => cases h
      | cons b rest =>
        cases rest with
        | cons c tail =>
          have impossible : tail.length + 1 = 0 := Nat.succ.inj h
          cases impossible
        | nil =>
          cases b
          · exact List.Mem.tail [true] (List.Mem.head [])
          · exact List.Mem.head [[false]]
  · apply DistinctList.cons
    · intro h
      cases h with
      | tail _ hm => cases hm
    · apply DistinctList.cons
      · intro h
        cases h
      · exact DistinctList.nil
theorem reversedListingCount :
    ([[true],[false]] : List (List Bool)).length = (bitVectors 1).length :=
  exactListingCountInvariant _ _ _ reversedBitListing (bitVectorsExact 1)
theorem duplicateListingRejected : ¬ DistinctList ([true,true] : List Bool) := by
  intro h
  cases h with
  | cons fresh _ => exact fresh (List.Mem.head [])
theorem coordinateCountControl :
    ([[true],[false]] : List (List Bool)).length = 2^1 :=
  coordinateCountInvariant 1 (fun x => x) _ _ reversedBitListing
    (fun _ _ _ _ h => h)
    (fun y => ⟨fun h => ⟨y,h,rfl⟩, fun h => by
      obtain ⟨x,hx,he⟩ := h
      exact (congrArg List.length he).symm.trans hx⟩)
#print axioms reversedBitListing
#print axioms reversedListingCount
#print axioms duplicateListingRejected
#print axioms coordinateCountControl
"""
        path=self.root/"InvarianceControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["reversedBitListing","reversedListingCount","duplicateListingRejected",
               "coordinateCountControl"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    def test_greedy_basis_span_exhaustive_five_vertex_graphs(self):
        possible=list(combinations(range(5),2))
        for mask in range(1<<len(possible)):
            edges=[e for i,e in enumerate(possible) if mask & (1<<i)]
            columns=[[v in e for v in range(5)] for e in edges]
            chosen=formal.greedy_basis(columns,5)
            values=[sum(int(b)<<i for i,b in enumerate(col)) for col in columns]
            full={0}
            for v in values:
                full=full|{x^v for x in full}
            reduced={0}
            for j in chosen:
                shifted={x^values[j] for x in reduced}
                self.assertFalse(reduced & shifted)
                reduced |= shifted
            self.assertEqual(reduced,full)
        self.assertEqual(formal.greedy_basis([[False,False],[True,False],[True,False],[False,True]],2),[1,3])
        with self.assertRaises(ValueError):
            formal.greedy_basis([[True]],2)

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_constructive_basis_and_dimension_controls(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem boolBasisLaws : BasisAddLaws Bool.xor false := by
  constructor
  · exact xorLeftZero
  · intro a b c
    cases a <;> cases b <;> cases c <;> rfl
  · intro a b
    cases a <;> cases b <;> rfl
  · intro a b
    cases a <;> cases b <;> rfl
theorem boolBasisMembership (a : Bool) (xs : List Bool) :
    a ∈ xs ∨ (a ∈ xs → False) := by
  induction xs with
  | nil =>
    apply Or.inr
    intro h
    cases h
  | cons b rest ih =>
    have same : a = b ∨ (a = b → False) := by
      cases a <;> cases b
      · exact Or.inl rfl
      · exact Or.inr (fun h => by cases h)
      · exact Or.inr (fun h => by cases h)
      · exact Or.inl rfl
    cases same with
    | inl he =>
      cases he
      exact Or.inl (List.Mem.head rest)
    | inr hn =>
      cases ih with
      | inl hm => exact Or.inl (List.Mem.tail b hm)
      | inr ht =>
        apply Or.inr
        intro h
        cases h with
        | head => exact hn rfl
        | tail _ hm => exact ht hm
theorem boolBasisDomain : ExactListing [false,true] (fun _ : Bool => True) := by
  constructor
  · intro a
    constructor
    · intro _h
      exact True.intro
    · intro _h
      cases a
      · exact List.Mem.head [true]
      · exact List.Mem.tail false (List.Mem.head [])
  · apply DistinctList.cons
    · intro h
      cases h with
      | tail _ hm => cases hm
    · apply DistinctList.cons
      · intro h
        cases h
      · exact DistinctList.nil
theorem boolBasisExists :
    ∃ bs : List Bool, ExactListing (basisValues Bool.xor false bs) (fun _ => True) :=
  finiteBasisExists Bool.xor false boolBasisLaws boolBasisMembership
    (fun _ => True) True.intro (fun _ _ _ _ => True.intro) [false,true] boolBasisDomain
theorem boolBasisDimension (bs : List Bool)
    (h : ExactListing (basisValues Bool.xor false bs) (fun _ => True)) : bs.length = 1 :=
  finiteBasisDimensionUnique Bool.xor false (fun _ => True) bs [true] h boolBasisDomain
theorem badDimensionRejected : ¬ (2^2 = (2^3 : Nat)) := by
  intro h
  have bad : 0 = 1 := Nat.succ.inj (Nat.succ.inj (powTwoInjective 2 3 h))
  cases bad
#print axioms boolBasisLaws
#print axioms boolBasisMembership
#print axioms boolBasisDomain
#print axioms boolBasisExists
#print axioms boolBasisDimension
#print axioms badDimensionRejected
"""
        path=self.root/"BasisControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["boolBasisLaws","boolBasisMembership","boolBasisDomain",
               "boolBasisExists","boolBasisDimension","badDimensionRejected"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_arbitrary_matrix_witness_generation(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
def witnessMatrix : List (List Bool) := [[true,true],[false,false]]
theorem generatedImageControl :
    matrixImageListing 2 witnessMatrix = [[true,false],[false,false]] := rfl
theorem generatedKernelControl :
    matrixKernelListing 2 witnessMatrix = [[false,false],[true,true]] := rfl
theorem generatedRepresentativeControl :
    matrixRepresentative 2 witnessMatrix [true,false] = [false,true] := rfl
theorem generatedZeroDomainControl :
    matrixImageListing 0 witnessMatrix = [[false,false]] ∧
    matrixKernelListing 0 witnessMatrix = [[]] := ⟨rfl,rfl⟩
theorem generatedEmptyCodomainControl :
    matrixImageListing 2 [] = [[]] ∧
    matrixKernelListing 2 [] = bitVectors 2 := ⟨rfl,rfl⟩
theorem generatedRaggedExact (m : Nat) :
    ExactListing (matrixImageListing m [[true],[],[false,true]])
      (finiteImage (fun x => x.length = m) (matrixApply [[true],[],[false,true]])) :=
  matrixImageListingExact m _
theorem generatedRepresentativeLaw (y : List Bool)
    (h : finiteImage (fun x => x.length = 2) (matrixApply witnessMatrix) y) :
    (matrixRepresentative 2 witnessMatrix y).length = 2 ∧
    matrixApply witnessMatrix (matrixRepresentative 2 witnessMatrix y) = y :=
  matrixRepresentativeExact 2 witnessMatrix y h
#print axioms generatedImageControl
#print axioms generatedKernelControl
#print axioms generatedRepresentativeControl
#print axioms generatedZeroDomainControl
#print axioms generatedEmptyCodomainControl
#print axioms generatedRaggedExact
#print axioms generatedRepresentativeLaw
"""
        path=self.root/"GeneratedWitnessControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["generatedImageControl","generatedKernelControl","generatedRepresentativeControl",
               "generatedZeroDomainControl","generatedEmptyCodomainControl","generatedRaggedExact",
               "generatedRepresentativeLaw"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_matrix_fiber_cardinality_and_greedy_basis(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
def rankControlMatrix : List (List Bool) := [[true,true],[false,false]]
theorem rankControlCardinality :
    2^2 = (matrixImageListing 2 rankControlMatrix).length *
          (matrixKernelListing 2 rankControlMatrix).length :=
  matrixFiberCardinality 2 rankControlMatrix
theorem rankControlRagged (m : Nat) :
    2^m = (matrixImageListing m [[true],[],[false,true]]).length *
          (matrixKernelListing m [[true],[],[false,true]]).length :=
  matrixFiberCardinality m _
theorem rankControlEmptyDomain :
    2^0 = (matrixImageListing 0 rankControlMatrix).length *
          (matrixKernelListing 0 rankControlMatrix).length :=
  matrixFiberCardinality 0 _
theorem rankControlEmptyCodomain (m : Nat) :
    2^m = (matrixImageListing m []).length *
          (matrixKernelListing m []).length :=
  matrixFiberCardinality m []
theorem rankControlImageBasis :
    matrixImageBasis 2 rankControlMatrix = [[true,false]] := rfl
theorem rankControlKernelBasis :
    matrixKernelBasis 2 rankControlMatrix = [[true,true]] := rfl
theorem rankControlZeroKernelBasis :
    matrixKernelBasis 0 rankControlMatrix = [] := rfl
theorem rankControlBoolBasis :
    greedyBasis boolEquality Bool.xor false [true,false,true] = [true] := rfl
#print axioms rankControlCardinality
#print axioms rankControlRagged
#print axioms rankControlEmptyDomain
#print axioms rankControlEmptyCodomain
#print axioms rankControlImageBasis
#print axioms rankControlKernelBasis
#print axioms rankControlZeroKernelBasis
#print axioms rankControlBoolBasis
"""
        path=self.root/"RankNullityControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["rankControlCardinality","rankControlRagged","rankControlEmptyDomain",
               "rankControlEmptyCodomain","rankControlImageBasis","rankControlKernelBasis",
               "rankControlZeroKernelBasis","rankControlBoolBasis"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_fixed_carrier_matrix_basis_exact(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
def fixedControlMatrix : List (List Bool) := [[true,true],[false,false]]
theorem fixedControlImageExact (m : Nat) (a : List (List Bool)) :
    ExactListing (basisValues xorVector (List.replicate a.length false) (matrixImageBasis m a))
      (finiteImage (fun x => x.length = m) (matrixApply a)) :=
  matrixImageBasisExact m a
theorem fixedControlKernelExact (m : Nat) (a : List (List Bool)) :
    ExactListing (basisValues xorVector (List.replicate m false) (matrixKernelBasis m a))
      (finiteKernel (fun x => x.length = m) (matrixApply a) (List.replicate a.length false)) :=
  matrixKernelBasisExact m a
theorem fixedControlRankNullity (m : Nat) (a : List (List Bool)) :
    m = (matrixImageBasis m a).length + (matrixKernelBasis m a).length :=
  matrixConstructiveRankNullity m a
theorem fixedControlRagged (m : Nat) :
    m = (matrixImageBasis m [[true],[],[false,true]]).length +
      (matrixKernelBasis m [[true],[],[false,true]]).length :=
  matrixConstructiveRankNullity m _
theorem fixedControlEmpty (m : Nat) :
    m = (matrixImageBasis m []).length + (matrixKernelBasis m []).length :=
  matrixConstructiveRankNullity m []
theorem fixedControlZeroDomain :
    0 = (matrixImageBasis 0 fixedControlMatrix).length +
      (matrixKernelBasis 0 fixedControlMatrix).length :=
  matrixConstructiveRankNullity 0 _
theorem fixedControlConcreteRanks :
    (matrixImageBasis 2 fixedControlMatrix).length = 1 ∧
      (matrixKernelBasis 2 fixedControlMatrix).length = 1 := ⟨rfl,rfl⟩
theorem fixedControlEmptyConcrete :
    (matrixImageBasis 2 []).length = 0 ∧ (matrixKernelBasis 2 []).length = 2 := ⟨rfl,rfl⟩
#print axioms fixedControlImageExact
#print axioms fixedControlKernelExact
#print axioms fixedControlRankNullity
#print axioms fixedControlRagged
#print axioms fixedControlEmpty
#print axioms fixedControlZeroDomain
#print axioms fixedControlConcreteRanks
#print axioms fixedControlEmptyConcrete
"""
        path=self.root/"FixedCarrierControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["fixedControlImageExact","fixedControlKernelExact","fixedControlRankNullity",
               "fixedControlRagged","fixedControlEmpty","fixedControlZeroDomain",
               "fixedControlConcreteRanks","fixedControlEmptyConcrete"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_row_elimination_contract(self):
        contract=palace.read(formal.CONTRACT).decode("utf-8")
        control="""
open Palace.GraphContract
theorem eliminationControlConcrete :
    eliminateRows [0,1] [[false,true],[true,true],[true,false]] =
      [[true,true],[false,true],[false,false]] := rfl
theorem eliminationControlRagged :
    eliminateRows [0,1] [[],[true],[true,true]] =
      [[true],[false,true],[]] := rfl
theorem eliminationControlEmpty :
    eliminateRows [0,1] [] = [] := rfl
theorem eliminationControlKernel (m : Nat) (a : List (List Bool)) (x : List Bool) :
    finiteKernel (fun v => v.length = m) (matrixApply (eliminateRows (List.range m) a))
      (List.replicate (eliminateRows (List.range m) a).length false) x ↔
    finiteKernel (fun v => v.length = m) (matrixApply a) (List.replicate a.length false) x :=
  eliminateMatrixKernel m (List.range m) a x
theorem eliminationControlBit (j : Nat) (p r : List Bool) (h : bitAt j p = true) :
    bitAt j (clearPivot j p r) = false := clearPivotBit j p r h
#print axioms eliminationControlConcrete
#print axioms eliminationControlRagged
#print axioms eliminationControlEmpty
#print axioms eliminationControlKernel
#print axioms eliminationControlBit
"""
        path=self.root/"EliminationControls.lean"
        path.write_text(contract+control,encoding="utf-8")
        run=subprocess.run([os.environ["PALACE_LEAN"],str(path)],cwd=self.root,
                           capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        names=["eliminationControlConcrete","eliminationControlRagged","eliminationControlEmpty",
               "eliminationControlKernel","eliminationControlBit"]
        self.assertEqual(formal.parse_axioms(run.stdout,names),{n:[] for n in names})

    def test_no_kernel_no_certificate(self):
        with self.assertRaisesRegex(ValueError,"actual Lean"):
            formal.build(self.snapshots,None)

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_actual_full_projection_kernel_and_replay(self):
        lean=os.environ["PALACE_LEAN"]
        files=formal.build(self.snapshots,lean)
        out=self.root/"formal"
        palace.write_bundle(files,out)
        report=formal.verify(self.snapshots,lean,out)
        self.assertEqual(len(report["theorem_names"]),258)
        self.assertTrue(report["arbitrary_boolean_matrix_exact_witness_generation_kernel_checked"])
        self.assertTrue(report["fixed_projection_generated_matrix_witness_counts_kernel_checked"])
        self.assertTrue(report["conditional_finite_subset_sum_basis_existence_kernel_checked"])
        self.assertTrue(report["exact_subset_sum_basis_dimension_uniqueness_kernel_checked"])
        self.assertTrue(report["fixed_projection_subset_sum_basis_dimension_kernel_checked"])
        self.assertTrue(report["exact_listing_cardinality_invariance_kernel_checked"])
        self.assertTrue(report["conditional_enumeration_independent_fiber_cardinality_kernel_checked"])
        self.assertTrue(report["fixed_projection_enumeration_independent_cardinality_kernel_checked"])
        self.assertFalse(report["general_basis_existence_kernel_checked"])
        self.assertTrue(report["conditional_additive_fiber_exact_listing_kernel_checked"])
        self.assertTrue(report["fixed_projection_coordinate_product_listing_kernel_checked"])
        self.assertTrue(report["conditional_euler_count_balance_kernel_checked"])
        self.assertTrue(report["finite_boolean_vector_exact_listing_kernel_checked"])
        self.assertTrue(report["fixed_projection_kernel_image_exact_listings_kernel_checked"])
        self.assertTrue(report["fixed_projection_cardinality_product_kernel_checked"])
        self.assertTrue(report["fixed_projection_kernel_image_unique_coordinates_kernel_checked"])
        self.assertTrue(report["general_row_composition_action_kernel_checked"])
        self.assertTrue(report["fixed_projection_coordinate_action_isomorphism_kernel_checked"])
        self.assertTrue(report["fixed_projection_boundary_block_action_kernel_checked"])
        self.assertFalse(report["general_column_product_row_product_equivalence_kernel_checked"])
        self.assertTrue(report["fixed_projection_direct_sum_matrix_identities_kernel_checked"])
        self.assertTrue(report["conditional_split_pair_uniqueness_kernel_checked"])
        self.assertFalse(report["general_rank_nullity_kernel_checked"])
        self.assertTrue(report["scheduled_row_elimination_kernel_preservation_checked"])
        self.assertTrue(report["elementary_row_operation_kernel_preservation_checked"])
        self.assertTrue(report["local_pivot_bit_clearing_kernel_checked"])
        self.assertTrue(report["arbitrary_matrix_constructive_subset_sum_rank_nullity_kernel_checked"])
        self.assertTrue(report["arbitrary_matrix_generated_basis_exact_kernel_checked"])
        self.assertTrue(report["fixed_length_greedy_basis_exact_kernel_checked"])
        self.assertTrue(report["arbitrary_boolean_matrix_fiber_cardinality_kernel_checked"])
        self.assertTrue(report["conditional_matrix_subset_sum_rank_nullity_kernel_checked"])
        self.assertTrue(report["conditional_executable_greedy_basis_kernel_checked"])
        self.assertTrue(report["finite_boolean_vector_word_completeness_kernel_checked"])
        self.assertTrue(report["fixed_projection_split_actions_on_all_fixed_length_vectors_kernel_checked"])
        self.assertTrue(report["matrix_action_additivity_kernel_checked"])
        self.assertTrue(report["fixed_projection_split_actions_on_basis_words_kernel_checked"])
        self.assertTrue(report["conditional_kernel_split_kernel_checked"])
        self.assertTrue(report["fixed_projection_boundary_split_factorization_kernel_checked"])
        self.assertTrue(report["fixed_projection_rank_count_identities_kernel_checked"])
        self.assertFalse(report["general_matrix_rank_dimension_theorem_kernel_checked"])
        self.assertTrue(report["h0_word_relation_identification_kernel_checked"])
        self.assertTrue(report["fixed_projection_euler_count_identity_kernel_checked"])
        self.assertTrue(report["fixed_projection_connectivity_partition_kernel_checked"])
        self.assertTrue(report["fixed_projection_distinct_label_count_kernel_checked"])
        self.assertTrue(report["fixed_projection_endpoint_rows_kernel_checked"])
        self.assertTrue(report["endpoint_cycle_row_cycle_equivalence_kernel_checked"])
        self.assertTrue(report["fixed_projection_schedule_instances_kernel_checked"])
        self.assertTrue(report["forest_zero_derived_from_elimination_schedule"])
        self.assertFalse(report["all_spanning_forests_admit_schedule_formally_proved"])
        self.assertEqual(set(report["theorem_names"]),set(report["transitive_axioms"]))
        self.assertTrue(all(x==[] for x in report["transitive_axioms"].values()))
        self.assertFalse(report["general_graph_theorem_unconditional"])
        self.assertFalse(report["h0_kernel_certified"])
        self.assertEqual(report["scientific_status"],"UNASSURED")


if __name__=="__main__":
    unittest.main()
