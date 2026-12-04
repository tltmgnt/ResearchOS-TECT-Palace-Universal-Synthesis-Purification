"""Unified synthetic mathematical assurance release rehearsal; no release authorization."""
import argparse
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import evidence_topology as topology
import governed_gap_planning as advisory
import graph_witnesses as witnesses
import formal_graph
import palace
import proof_memory as memory
import release_rehearsal as base
import remetheon_bridge as bridge
import tect_bridge

VERSION = "0.2.0-rc.26"
TOP = {"base","topology","history-topology","preflight","kernel-memory",
       "memory.sqlite","advisory","graph-witnesses","formal-graph","release.json","release-manifest.json"}

def exact_files(root, expected):
    root=Path(root)
    palace.require(root.is_dir() and not root.is_symlink(),"invalid component directory")
    actual=list(root.iterdir())
    palace.require(all(p.is_file() and not p.is_symlink() for p in actual)
                   and {p.name for p in actual}==set(expected),"component file set mismatch")
    for name,data in expected.items():
        palace.require(palace.read(root/name)==data,"component replay mismatch: "+name)

def check_inventory(root, expected_digest=None):
    root=Path(root)
    observed=base.inventory(root)
    raw=palace.read(root/"release-manifest.json")
    if expected_digest is not None:
        palace.require(palace.digest(raw)==expected_digest,"external manifest digest mismatch")
    palace.require(palace.decode(raw)==observed,"unified manifest mismatch")
    palace.require({p.name for p in root.iterdir()}==TOP,"unexpected unified release entries")
    return observed

def summary(base_report, topology_report, upstream, obligations, plans, rid, witness_report, formal_report):
    palace.require(upstream["kernel_checked"] is True
                   and upstream["formal_theorem_count"]==6,"expected six scoped theorem checks")
    palace.require(all(p["release_disposition"]=="HOLD" and p["execution_authorized"] is False
                       and p["verified_gate_count"]==0 for p in plans.values()),"advisory scope violation")
    states={x["id"]:x["status"] for x in obligations["obligations"]}
    palace.require(states["kernel"]=="kernel_replay_passed"
                   and all(states[x]=="not_established" for x in
                           ("whole_graph","semantics","independence","science")),
                   "obligation scope violation")
    return {"schema_version":1,"release_candidate":VERSION,
            "basis":"fixed synthetic software rehearsal only",
            "scientific_status":"UNASSURED","authorization":"NONE",
            "release_disposition":"HOLD",
            "components":{"base_release":"replayed","typed_evidence_graph":"replayed",
                          "historical_graph":"replayed","remetheon_preflight":"replayed",
                          "full_projected_graph_witnesses":"software_checked",
                          "full_projection_cycle_formulas":"kernel_replayed",
                          "fixed_projection_elimination_schedules":"kernel_replayed",
                          "fixed_projection_endpoint_incidence":"kernel_replayed",
                          "fixed_projection_connectivity_partition":"kernel_replayed",
                          "fixed_projection_h0_word_presentation":"kernel_replayed",
                          "fixed_projection_euler_count_identity":"kernel_replayed",
                          "fixed_projection_boundary_split_factorization":"kernel_replayed",
                          "fixed_projection_split_actions_on_basis_words":"kernel_replayed",
                          "fixed_projection_split_actions_on_all_fixed_length_vectors":"kernel_replayed",
                          "fixed_projection_direct_sum_matrix_identities":"kernel_replayed",
                          "fixed_projection_coordinate_action_isomorphism":"kernel_replayed",
                          "fixed_projection_kernel_image_unique_coordinates":"kernel_replayed",
                          "fixed_projection_finite_cardinality":"kernel_replayed",
                          "fixed_projection_coordinate_product_listing":"kernel_replayed",
                          "fixed_projection_enumeration_independent_cardinality":"kernel_replayed",
                          "fixed_projection_subset_sum_basis_dimension":"kernel_replayed",
                          "fixed_projection_generated_matrix_witness_counts":"kernel_replayed",
                          "general_boolean_matrix_cardinality_product":"kernel_replayed",
                          "general_boolean_matrix_basis_existence":"kernel_replayed",
                          "fixed_projection_efficient_split_certificate":"kernel_replayed",
                          "fixed_chain_pair_certificates":"kernel_replayed",
                          "fixed_finite_complex_euler":"kernel_replayed",
                          "fixed_persistence_map_identities":"kernel_replayed",
                          "fixed_interval_rank_reconstruction":"kernel_replayed",
                          "scoped_kernel_memory":"fresh_kernel_replay_matched",
                          "software_advisory":"replayed",
                          "upstream_federation":"not_executed_in_this_rehearsal"},
            "pinned_federation_sources":base_report["pinned_sources"],
            "remetheon_commit":bridge.COMMIT,"toporepair_commit":advisory.COMMIT,
            "benchmark_metrics":base_report["benchmark_metrics"],
            "evidence_projection":{k:topology_report["evidence_projection"][k] for k in
                                   ("vertices","undirected_edges","beta0","beta1")},
            "formal_graph":{"theorem_names":formal_report["theorem_names"],
                            "source_sha256":formal_report["source_sha256"],
                            "cases":formal_report["cases"],
                            "general_graph_theorem_unconditional":False,
                            "forest_zero_derived_from_elimination_schedule":formal_report["forest_zero_derived_from_elimination_schedule"],
                            "fixed_projection_schedule_instances_kernel_checked":formal_report["fixed_projection_schedule_instances_kernel_checked"],
                            "fixed_projection_endpoint_rows_kernel_checked":formal_report["fixed_projection_endpoint_rows_kernel_checked"],
                            "endpoint_cycle_row_cycle_equivalence_kernel_checked":formal_report["endpoint_cycle_row_cycle_equivalence_kernel_checked"],
                            "fixed_projection_connectivity_partition_kernel_checked":formal_report["fixed_projection_connectivity_partition_kernel_checked"],
                            "fixed_projection_distinct_label_count_kernel_checked":formal_report["fixed_projection_distinct_label_count_kernel_checked"],
                            "h0_word_relation_identification_kernel_checked":formal_report["h0_word_relation_identification_kernel_checked"],
                            "fixed_projection_euler_count_identity_kernel_checked":formal_report["fixed_projection_euler_count_identity_kernel_checked"],
                            "fixed_projection_boundary_split_factorization_kernel_checked":formal_report["fixed_projection_boundary_split_factorization_kernel_checked"],
                            "fixed_projection_rank_count_identities_kernel_checked":formal_report["fixed_projection_rank_count_identities_kernel_checked"],
                            "general_matrix_rank_dimension_theorem_kernel_checked":False,
                            "matrix_action_additivity_kernel_checked":formal_report["matrix_action_additivity_kernel_checked"],
                            "fixed_projection_split_actions_on_basis_words_kernel_checked":formal_report["fixed_projection_split_actions_on_basis_words_kernel_checked"],
                            "conditional_kernel_split_kernel_checked":formal_report["conditional_kernel_split_kernel_checked"],
                            "finite_boolean_vector_word_completeness_kernel_checked":formal_report["finite_boolean_vector_word_completeness_kernel_checked"],
                            "fixed_projection_split_actions_on_all_fixed_length_vectors_kernel_checked":formal_report["fixed_projection_split_actions_on_all_fixed_length_vectors_kernel_checked"],
                            "fixed_projection_direct_sum_matrix_identities_kernel_checked":formal_report["fixed_projection_direct_sum_matrix_identities_kernel_checked"],
                            "conditional_split_pair_uniqueness_kernel_checked":formal_report["conditional_split_pair_uniqueness_kernel_checked"],
                            "general_rank_nullity_kernel_checked":False,
                            "fixed_projection_kernel_image_unique_coordinates_kernel_checked":formal_report["fixed_projection_kernel_image_unique_coordinates_kernel_checked"],
                            "finite_boolean_vector_exact_listing_kernel_checked":formal_report["finite_boolean_vector_exact_listing_kernel_checked"],
                            "fixed_projection_kernel_image_exact_listings_kernel_checked":formal_report["fixed_projection_kernel_image_exact_listings_kernel_checked"],
                            "fixed_projection_cardinality_product_kernel_checked":formal_report["fixed_projection_cardinality_product_kernel_checked"],
                            "conditional_additive_fiber_exact_listing_kernel_checked":formal_report["conditional_additive_fiber_exact_listing_kernel_checked"],
                            "fixed_projection_coordinate_product_listing_kernel_checked":formal_report["fixed_projection_coordinate_product_listing_kernel_checked"],
                            "conditional_euler_count_balance_kernel_checked":formal_report["conditional_euler_count_balance_kernel_checked"],
                            "exact_listing_cardinality_invariance_kernel_checked":formal_report["exact_listing_cardinality_invariance_kernel_checked"],
                            "conditional_enumeration_independent_fiber_cardinality_kernel_checked":formal_report["conditional_enumeration_independent_fiber_cardinality_kernel_checked"],
                            "fixed_projection_enumeration_independent_cardinality_kernel_checked":formal_report["fixed_projection_enumeration_independent_cardinality_kernel_checked"],
                            "general_basis_existence_kernel_checked":False,
                            "conditional_finite_subset_sum_basis_existence_kernel_checked":formal_report["conditional_finite_subset_sum_basis_existence_kernel_checked"],
                            "exact_subset_sum_basis_dimension_uniqueness_kernel_checked":formal_report["exact_subset_sum_basis_dimension_uniqueness_kernel_checked"],
                            "fixed_projection_subset_sum_basis_dimension_kernel_checked":formal_report["fixed_projection_subset_sum_basis_dimension_kernel_checked"],
                            "arbitrary_boolean_matrix_exact_witness_generation_kernel_checked":formal_report["arbitrary_boolean_matrix_exact_witness_generation_kernel_checked"],
                            "fixed_projection_generated_matrix_witness_counts_kernel_checked":formal_report["fixed_projection_generated_matrix_witness_counts_kernel_checked"],
                            "general_boolean_matrix_cardinality_product_kernel_checked":formal_report["general_boolean_matrix_cardinality_product_kernel_checked"],
                            "general_boolean_matrix_rank_nullity_for_exact_bases_kernel_checked":formal_report["general_boolean_matrix_rank_nullity_for_exact_bases_kernel_checked"],
                            "general_boolean_matrix_basis_existence_kernel_checked":formal_report["general_boolean_matrix_basis_existence_kernel_checked"],
                            "general_boolean_matrix_rank_nullity_existence_kernel_checked":formal_report["general_boolean_matrix_rank_nullity_existence_kernel_checked"],
                            "fixed_projection_matrix_basis_existence_and_dimensions_kernel_checked":formal_report["fixed_projection_matrix_basis_existence_and_dimensions_kernel_checked"],
                            "conditional_split_certificate_action_kernel_checked":formal_report["conditional_split_certificate_action_kernel_checked"],
                            "fixed_projection_efficient_split_certificate_kernel_checked":formal_report["fixed_projection_efficient_split_certificate_kernel_checked"],
                            "efficient_elimination_algorithm_formally_refined":False,
                            "conditional_row_kernel_equivalence_kernel_checked":formal_report["conditional_row_kernel_equivalence_kernel_checked"],
                            "conditional_chain_class_coordinate_contract_kernel_checked":formal_report["conditional_chain_class_coordinate_contract_kernel_checked"],
                            "fixed_chain_pair_certificates_kernel_checked":formal_report["fixed_chain_pair_certificates_kernel_checked"],
                            "general_chain_complex_homology_kernel_checked":False,
                            "conditional_homology_dimension_kernel_checked":formal_report["conditional_homology_dimension_kernel_checked"],
                            "general_finite_rank_balance_euler_kernel_checked":formal_report["general_finite_rank_balance_euler_kernel_checked"],
                            "fixed_finite_complex_euler_kernel_checked":formal_report["fixed_finite_complex_euler_kernel_checked"],
                            "conditional_induced_homology_map_kernel_checked":formal_report["conditional_induced_homology_map_kernel_checked"],
                            "fixed_persistence_map_identities_kernel_checked":formal_report["fixed_persistence_map_identities_kernel_checked"],
                            "general_persistence_barcode_kernel_checked":False,
                            "general_rectangular_rank_grid_inversion_kernel_checked":formal_report["general_rectangular_rank_grid_inversion_kernel_checked"],
                            "fixed_interval_rank_reconstruction_kernel_checked":formal_report["fixed_interval_rank_reconstruction_kernel_checked"],
                            "interval_module_basis_isomorphism_kernel_checked":False,
                            "general_row_composition_action_kernel_checked":formal_report["general_row_composition_action_kernel_checked"],
                            "fixed_projection_coordinate_action_isomorphism_kernel_checked":formal_report["fixed_projection_coordinate_action_isomorphism_kernel_checked"],
                            "fixed_projection_boundary_block_action_kernel_checked":formal_report["fixed_projection_boundary_block_action_kernel_checked"],
                            "general_column_product_row_product_equivalence_kernel_checked":False,
                            "all_spanning_forests_admit_schedule_formally_proved":False,
                            "h0_kernel_certified":False},
            "graph_witness_metrics":{k:v["metrics"] for k,v in witness_report["cases"].items()},
            "kernel":{"theorem_count":upstream["formal_theorem_count"],
                      "theorem_names":sorted(upstream["transitive_axioms"]),
                      "lean_version":upstream["lean_version"],
                      "full_graph_kernel_certified":False,"h0_kernel_certified":False,
                      "memory_id":rid},
            "obligations":obligations["obligations"],
            "advisory_impact_counts":{k:len(v["affected"]) for k,v in sorted(plans.items())},
            "external_blockers":["Independent held-out software evaluation and licensing review",
                                 "Authenticated external provenance and toolchain trust",
                                 "Current-revision CI, review and release approval",
                                 "Full-graph theorem and formalization fidelity",
                                 "Independent scientific evidence and qualified external assessment"]}

def check_components(root, core, remetheon, toporepair, lean):
    palace.require(bool(lean),"actual Lean required for unified mathematical rehearsal")
    base_report=base.verify(root/"base",core)
    demo=root/"base"/"demo"
    with tempfile.TemporaryDirectory() as tmp:
        fixed=Path(tmp)/"demo"
        palace.demo(fixed)
        base.compare_tree(demo,fixed)
    snapshots=topology.bundle_snapshots(demo)
    topology.verify(snapshots,root/"topology")
    witness_report=witnesses.verify(snapshots,root/"graph-witnesses")
    formal_report=formal_graph.verify(snapshots,lean,root/"formal-graph")
    history=topology.history_snapshots(root/"base"/"workbench.sqlite",base.RECORD)
    topology.verify(history,root/"history-topology")
    bridge.verify(snapshots,remetheon,root/"preflight")
    with closing(base.read_db(root/"memory.sqlite")) as db:
        palace.require(db.execute("PRAGMA user_version").fetchone()[0]==1
                       and db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
                       and db.execute("PRAGMA foreign_key_check").fetchone() is None,
                       "memory database integrity failure")
        ids=memory.candidates(db,snapshots,lean)
        palace.require(len(ids)==1 and db.execute("SELECT COUNT(*) FROM entries").fetchone()[0]==1
                       and db.execute("SELECT COUNT(*) FROM quarantine").fetchone()[0]==0,
                       "unexpected memory inventory")
        rid=ids[0]
        files=memory.replay(db,rid,snapshots,remetheon,lean)
    exact_files(root/"kernel-memory",files)
    plans={}
    palace.require({p.name for p in (root/"advisory").iterdir()}==set(advisory.SCENARIOS),
                   "unexpected advisory scenario inventory")
    for name in sorted(advisory.SCENARIOS):
        advisory.verify(toporepair,name,root/"advisory"/name)
        plans[name]=palace.decode(palace.read(root/"advisory"/name/"plan.json"))
    return summary(base_report,palace.decode(palace.read(root/"topology"/"report.json")),
                   palace.decode(files["upstream-report.json"]),
                   palace.decode(files["obligations.json"]),plans,rid,witness_report,formal_report)

def run(root,core,remetheon,toporepair,lean):
    palace.require(bool(lean),"actual Lean required for unified mathematical rehearsal")
    root=Path(root)
    root.mkdir(parents=True,exist_ok=False)
    base.run(root/"base",core)
    snapshots=topology.bundle_snapshots(root/"base"/"demo")
    palace.write_bundle(topology.build(snapshots),root/"topology")
    palace.write_bundle(witnesses.build(snapshots),root/"graph-witnesses")
    palace.write_bundle(formal_graph.build(snapshots,lean),root/"formal-graph")
    history=topology.history_snapshots(root/"base"/"workbench.sqlite",base.RECORD)
    palace.write_bundle(topology.build(history),root/"history-topology")
    palace.write_bundle(bridge.build(snapshots,remetheon),root/"preflight")
    with closing(memory.connect(root/"memory.sqlite")) as db:
        rid=memory.admit(db,snapshots,remetheon,lean)
        files=memory.replay(db,rid,snapshots,remetheon,lean)
    palace.write_bundle(files,root/"kernel-memory")
    for name in sorted(advisory.SCENARIOS):
        palace.write_bundle(advisory.build(toporepair,name),root/"advisory"/name)
    report=check_components(root,core,remetheon,toporepair,lean)
    (root/"release.json").write_bytes(palace.encode(report))
    (root/"release-manifest.json").write_bytes(palace.encode(base.inventory(root)))
    return report

def verify(root,core,remetheon,toporepair,lean,expected_digest=None):
    root=Path(root)
    observed=check_inventory(root,expected_digest)
    report=check_components(root,core,remetheon,toporepair,lean)
    palace.require(palace.read(root/"release.json")==palace.encode(report),"unified summary mismatch")
    palace.require(check_inventory(root,expected_digest)==observed,"release changed during verification")
    return report

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("run","verify"))
    for key in ("core","remetheon","toporepair","lean","output"):
        p.add_argument("--"+key,required=True)
    p.add_argument("--expected-manifest-sha256")
    a=p.parse_args(argv)
    try:
        root=Path(a.output)
        palace.require(not root.is_symlink(),"symlinked output")
        palace.require(not any(root.resolve().is_relative_to(Path(x).resolve()) for x in
                               (a.core,a.remetheon,a.toporepair)),"output inside source checkout")
        palace.require(a.mode=="verify" or a.expected_manifest_sha256 is None,"external digest is verification-only")
        lean=shutil.which(a.lean)
        palace.require(lean is not None,"trusted Lean executable required")
        lean=str(Path(lean).absolute())
        core=tect_bridge.load_core(Path(a.core).resolve())
        args=(root,core,a.remetheon,a.toporepair,lean)
        report=run(*args) if a.mode=="run" else verify(*args,a.expected_manifest_sha256)
        print(palace.encode(report).decode())
        return 0
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error,subprocess.SubprocessError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
