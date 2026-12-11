# Local baseline reproduced — 11 Dec 2026

Local only, owner-approved. No Nexus/Aqora job or credentials. Python 3.12.3, numpy 2.5.5, pytket 2.18.5. Run `python nexus_calibration/reproduce_local.py`; exact machine-readable output is `local_baseline.json`.

| Case | Ideal P(0) | Rebased counts | Depth | Unitary equivalence |
|---|---:|---|---:|---|
| Benchmark test inputs, tau=0.25 | 0.9675327619677996 | 62 PhasedX, 32 ZZPhase, 82 Rz, 1 Measure | 68 | pass, max error 6.70e-16 |
| Identical phases, tau=0 | 0.9999999999999989 | 58 PhasedX, 32 ZZPhase, 82 Rz, 1 Measure | 67 | pass, max error 6.77e-16 |
| Contrasting, every ligand phase +pi, tau=0 | 0.4999999999999995 | 58 PhasedX, 32 ZZPhase, 82 Rz, 1 Measure | 67 | pass, max error 4.56e-16 |

All are 9 qubits, 1 classical bit. Equivalence excludes measurement and aligns global phase. Tau=0 removes the ligand tube rotation, so calibration counts legitimately differ from benchmark tau=0.25; do not quote 62/68 for tau=0 cases. Source ignores omega_x.

`circuits/*.pytket.json` are raw and aqora-gateset-rebased `Circuit.to_dict()` exports. Official Nexus qnexus examples upload pytket Circuit objects directly, so reload with `Circuit.from_dict` in the authenticated run and let Nexus compile for the confirmed backend; raw is the preferred upload unless workspace docs say otherwise. Backend IDs/quotas remain unverified here.

Calibration unit tests: 3 passed. Full repo test suite was not run in this bounded pass (extra notebook/product dependencies).
