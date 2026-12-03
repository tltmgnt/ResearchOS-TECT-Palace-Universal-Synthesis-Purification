# Phase XVI — Governed topological software gap planning

This adapter follows the advisory planning pattern of REMETHEON ATGA-R and invokes the actual TopoRepair-Universal planning CLI at commit 65d04ec12495374a79572614496fec4020a3a27e, blob be0eb13336571fc8cca02f1e1762e3dc0447034b. The pinned file is copied to a temporary import-isolated Python execution directory. This is not a hostile-code sandbox or authenticated upstream release. Use a reviewed disposable environment without secrets. The REMETHEON ATGA-R full planner and executor are not imported.

## Software-only scope

The adapter models eleven explicitly authored software review gates and four fixed scenarios: kernel_control_failure, source_pin_change, graph_contract_change, release_readiness. It independently checks the upstream report digest, downstream reachability, ordering, manual-review disposition and absence of authorization. It adds the transitive prerequisites of affected gates to a review checklist. The fixed graph is not inferred from code; impact is not measured risk. All gates remain unverified in the advisory, regardless of prior CI. No candidate patch, model call, repair execution, lab procedure, physical model, optimization, or release operation is performed.

## Reproduce

With a reviewed checkout at the pinned TopoRepair commit:

    python -m governed_gap_planning run --toporepair /path/to/TopoRepair-Universal --scenario kernel_control_failure --output runs/advisory/kernel
    python -m governed_gap_planning verify --toporepair /path/to/TopoRepair-Universal --scenario kernel_control_failure --output runs/advisory/kernel

Outputs are plan.json and manifest.json. Verification regenerates the exact plan bytes from the independently specified scenario and pinned source. Seven tests cover reachability, omitted nodes, invalid ordering, unauthorized promotion, prerequisite closure, scenario scope and actual pinned integration with replay. CI exercises all four scenarios on Python 3.11–3.13.

## Actual predecessor incident

Phase XV run 47214716842 downloaded Lean 4.14.0 successfully, but the actual control test failed because the name control was already declared by Init. The subsequent certificate generation and persistent kernel replay steps were skipped. The test was corrected on the Phase XV branch by renaming the theorem PalacePhaseXVBooleanControl before branching Phase XVI. Corrected CI must be checked before claiming success. The fixed kernel_control_failure scenario illustrates affected software gates (kernel_controls, scoped_kernel, memory_replay, release_review); it is not an automated diagnosis or repair of the historical log.

Release disposition HOLD, scientific status UNASSURED, authorization NONE. Independent review, formalization fidelity, full-graph proof and physical scientific validation remain separate and outstanding.
