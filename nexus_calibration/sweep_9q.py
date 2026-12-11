"""Dry-run schema for the 9-qubit calibration; remote pilot is gated.

The circuit is not re-implemented. `--build-local` lazily imports
qrotate.runner.SwapTestProgram from the frozen baseline and hard-fails
on the MockCircuit fallback. It was not executed in the audit pass that
created this branch, so treat it as integration scaffolding to verify
in an owner-approved local environment. `--dry-run` only validates the
planned run matrix and schema; it produces no counts and no results.
"""
import argparse, json, sys
BASELINE="38a5a6e4e6e21086eff25aadd0a68f19ce5355dd"
SHOTS=(100,1024,4096); SEEDS=tuple(range(10))
FIELDS="baseline_commit_hash representation backend_id sdk_versions circuit_qubits native_gate_counts circuit_depth equivalence_passed run_mode pair_type system_id shots seed_id seed count_0 count_1 p0_empirical p0_ideal ci95_wilson_low ci95_wilson_high ci95_clopper_pearson_low ci95_clopper_pearson_high job_id timestamp_utc".split()
def plan():
    return [{"baseline_commit_hash":BASELINE,"run_mode":"dry_run","pair_type":p,"shots":s,"seed_id":i,"seed":i,"circuit_qubits":9,"backend_id":None,"job_id":None,"count_0":None,"count_1":None}
            for p in ("identical","contrasting") for s in SHOTS for i in SEEDS]
def build_local(pocket,ligand):
    from qrotate.circuits import HAS_PYTKET
    from qrotate.runner import SwapTestProgram
    if not HAS_PYTKET: raise RuntimeError("pytket/aqora gate set unavailable; refusing MockCircuit")
    prog=SwapTestProgram.build(pocket,ligand,label="nexus-9q-calibration")
    if prog.n_qubits!=9 or prog.circuit_json() is None: raise RuntimeError("expected a real compiled 9-qubit circuit")
    return prog
if __name__=="__main__":
    a=argparse.ArgumentParser(); a.add_argument("--dry-run",action="store_true"); a.add_argument("--pilot",action="store_true"); x=a.parse_args()
    if x.pilot:
        print("BLOCKED: pilot needs reproduced local baseline, unitary-equivalence gate, and account owner's authenticated Nexus workspace/backend check.",file=sys.stderr); raise SystemExit(2)
    if x.dry_run:
        rows=plan(); assert len(rows)==60 and all(set(r)<=set(FIELDS) for r in rows)
        print(json.dumps({"mode":"dry_run","planned_runs":len(rows),"fields":FIELDS,"rows":rows},indent=2))
    else: a.error("choose --dry-run or --pilot")
