"""Reproduce frozen 9q local baseline and export pytket circuit JSON.
No network jobs or credentials. Official Nexus qnexus examples upload pytket
Circuit objects directly; JSON here is Circuit.to_dict() for exact reload.
"""
import json, math, platform, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
import numpy, pytket
from pytket.circuit import Circuit, OpType
from qrotate.circuits import build_pytket_swap_test_circuit, rebase_to_h2_gateset, simulate_swap_test_statevector, HAS_PYTKET
if not HAS_PYTKET: raise RuntimeError("pytket/aqora unavailable; refusing MockCircuit")
OUT=Path(__file__).resolve().parent; (OUT/"circuits").mkdir(exist_ok=True)
P=[0.3,0.4,0.5,0.6]; OMEGA=(1.0,0.5,0.25)
CASES={
 "benchmark_test_inputs":(P,[0.6,0.5,0.4,0.3],0.25),
 "identical_tau0":(P,P,0.0),
 "contrasting_plus_pi_tau0":(P,[x+math.pi for x in P],0.0),
}
def counts(c): return dict(sorted(Counter(x.op.type.name for x in c.get_commands()).items()))
def unitary(c):
 d=Circuit(c.n_qubits)
 for x in c.get_commands():
  if x.op.type != OpType.Measure: d.add_gate(x.op, x.args)
 return d.get_unitary()
rows={}
for name,(p,l,tau) in CASES.items():
 raw=build_pytket_swap_test_circuit(p,l,tau,OMEGA); reb=rebase_to_h2_gateset(raw)
 u,v=unitary(raw),unitary(reb)
 # align global phase using largest raw entry
 i=numpy.unravel_index(numpy.argmax(numpy.abs(u)),u.shape); phase=v[i]/u[i]
 err=float(numpy.max(numpy.abs(v-phase*u)))
 for label,c in (("raw",raw),("rebased",reb)):
  (OUT/"circuits"/f"{name}.{label}.pytket.json").write_text(json.dumps(c.to_dict(),indent=2)+"\n")
 rows[name]={"pocket_phases":p,"ligand_phases":l,"tau":tau,"omega":list(OMEGA),
  "qubits":raw.n_qubits,"bits":raw.n_bits,"ideal_p0_statevector":simulate_swap_test_statevector(p,l,tau,OMEGA),
  "raw":{"counts":counts(raw),"depth":raw.depth()},
  "rebased_aqora_gateset":{"counts":counts(reb),"depth":reb.depth()},
  "unitary_equivalence_max_abs_error_global_phase_aligned":err,"unitary_equivalence_passed":bool(err<1e-8)}
result={"baseline_commit":"38a5a6e4e6e21086eff25aadd0a68f19ce5355dd",
 "branch_start_commit":"68bb71bb2ff7a33ea3d09f646982bed04cd73420",
 "python":platform.python_version(),"numpy":numpy.__version__,"pytket":pytket.__version__,
 "scope":"local only; no Nexus/Aqora job; omega_x ignored by source circuit",
 "cases":rows}
(OUT/"local_baseline.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
