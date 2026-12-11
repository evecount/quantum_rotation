# Nexus 9-qubit emulator calibration

Status: audit plus local dry-run scaffolding. Emulator-first calibration plan; no Nexus jobs have been submitted from this branch and no live QPU runs are claimed.

Q-Rotate here is a coordinate-free, reduced-exposure blind parity protocol. Results so far are simulation/local-emulator work, and the classical baselines in this repository win on the measured pose-recovery axes. This is not a chemical-similarity or docking competitor claim, not a zero-knowledge proof, and not a quantum-advantage claim.

Baseline frozen for this pass: `main` at `38a5a6e4e6e21086eff25aadd0a68f19ce5355dd`.

## Contents

- `REPO_AUDIT.md` — actual circuit source, simulator, results, dependencies and caveats found in the baseline.
- `PLAN.md` — gated six-step emulator-first protocol, corrected against the audit and public Quantinuum documentation.
- `EXPERIMENT_DESIGN.md` — shot budgets, seeds, metrics and per-run schema.
- `USAGE_STATEMENT.md` — draft usage statement, not yet sent.

The local baseline was not re-executed during this audit; remote execution is gated on a reproduced baseline and an authenticated workspace backend check. Credentials must stay in the local environment and must never be committed.

Update: local-only scaffolding is included (`check_env.py`, `sweep_9q.py --dry-run`, `stats.py`, `recalibrate_rus.py`, tests). Dry run produces a 60-row planned matrix with no counts. `--pilot` and `check_env.py --live` fail clearly until the local baseline is reproduced and the account owner completes an authenticated workspace backend check.

## Nexus Lab pilot (prepared, not yet run)

Workspace checked 11 Dec 2026: Eve Count Quantum Systems, Nexus Lab available, H2-Emulator visible, no hardware plan. Local benchmark baseline is in `LOCAL_BASELINE.md` (tau=0.25, ideal P(0)=0.9675327619677996).

`run_nexus_lab_pilot.py` uses the official qnexus example API and documented `qnx.QuantinuumConfig(device_name="H2-Emulator")`. Authentication is automatic in Nexus Lab; no credentials are in code. It get-or-creates `Q-Rotate Nexus Calibration`, uploads the raw benchmark pytket circuit, submits one compile job and one 100-shot emulator execute job, then writes counts, P(0), Wilson and Clopper-Pearson intervals, job IDs and baseline to `results/nexus_lab_pilot_h2_emulator_100.json`. Existing result/pending files block duplicate submission unless `--force` is deliberate.

In a Nexus Lab terminal:

```bash
git clone --branch nexus-9q-emulator --single-branch https://github.com/evecount/quantum_rotation.git
cd quantum_rotation
python nexus_calibration/run_nexus_lab_pilot.py --check
python nexus_calibration/run_nexus_lab_pilot.py
```

If installed qnexus rejects the documented device name, the script prints the config fields/docs and stops before any job.
