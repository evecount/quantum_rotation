# Repository audit — baseline `38a5a6e4e6e21086eff25aadd0a68f19ce5355dd`

Audited 11 December 2026 from `main`. This was a source and committed-results audit; the local baseline was not re-executed in this pass, so counts below are not presented as fresh runs.

## Actual 4-site / 9-qubit circuit

Canonical pytket circuit: `src/qrotate/circuits.py::build_pytket_swap_test_circuit(pocket_phases, ligand_phases, tau, omega)`.

- Generic in `n = len(pocket_phases)`, with `2n + 1` qubits. Four sites therefore give 9 qubits and one classical bit: ancilla q0, pocket q1-4, ligand q5-8.
- Per site it loads phases on both registers, applies the ligand-only tube rotations, then a SWAP test with CSWAP decomposition and ancilla-only measurement.
- `rebase_to_h2_gateset()` applies pytket `AutoRebase` to the aqora pytket backend gate set.

Caveats verified in source:

- `omega_x` is unpacked and ignored in both the pytket circuit and the statevector simulator. The richer Hamiltonian in `src/qrotate/operators.py` is not what the compiled circuit implements.
- Flexible-rotamer dihedral ZZPhase couplings are described in code as not yet in the compiled circuit.
- If pytket or the aqora gate-set import fails, the builder can return a `MockCircuit`. Any future runner must hard-fail instead of accepting that fallback.
- `circuits.py::guppy_qrotate_rus_demo` is a hardcoded 1-site demo. The n-site Guppy path is `src/qrotate/guppy_kernel.py::build_rus_kernel` / `build_single_test_kernel`, and its static gate counts differ from the pytket path. Do not mix the two.

Encoder: `src/qrotate/hpc_bridge.py`. Structures: `src/qrotate/structures.py` and `benchmarks/active_sites.json`. The benchmark compares a ligand with a rotated copy of itself for pose recovery; it is not pocket-ligand docking.

## Counts in code and committed results

For the pytket single-test circuit at benchmark settings (`tau=0.25`, `omega=(1.0, 0.5, 0.25)`), code and committed JSON are consistent with 9 qubits, 62 PhasedX, 32 ZZPhase and depth 68. The closed form in code is `15n+2` PhasedX and `8n` ZZPhase; depth is read from the compiled circuit, not hardcoded. Counts are setting-dependent, for example rotations can vanish at `tau=0`.

Committed Guppy RUS results for n=4 record different static counts. Future reports must name the representation being measured.

## Simulator, benchmarks and evidence

- Local simulator: `simulate_swap_test_statevector` plus binomial shot sampling in `circuits.py`; `runner.py::StatevectorBackend` wraps it and cross-checks pytket statevector probability.
- `runner.py::SeleneBackend` is a local Selene path via guppylang.
- Noise model: `src/qrotate/noise_study.py` (depolarising model; not a device model).
- Classical baselines: `src/qrotate/classical_baseline.py`. They win in-repo. The mock brute-force grid step-count speedup figures in older showdown material are explicitly unfair and must not be quoted.
- Committed `benchmarks/` JSON and `evidence/` manifests are simulation/local-emulator evidence only. The committed Selene manifest records a different commit from current `main`, so it is not a reproduced baseline for this branch.

## Dependencies and integration gap

`pyproject.toml` declares Python >=3.10 and core numpy, scipy, aqora, guppylang, hugr-qir and pytket. Gaps found: `selene-sim` is not declared, the guppylang floor is below what `guppy_kernel.py` requires, and no `qnexus` SDK is declared.

`runner.py::NexusBackend` is an aqora QPU-based path, not a qnexus integration. `node.py::NexusBackend` is a stale stub. A decision and authenticated workspace check are required before writing Nexus API calls; no backend names are hard-coded in this branch.

## Tests present, not run here

Six test files cover the encoder, statevector versus closed form, compiled counts, runner/evidence, classical baselines, Guppy kernel, noise study and client/node fingerprint privacy. CI exists. None were run during this audit, and no pass/fail claim is made.

## Genuine connection point for later scaffolding

`runner.py::SwapTestProgram.build(...)` already builds the real circuit and compiled pytket circuit, with exact P(0), circuit JSON and cost estimate. `evidence.py::showdown_inputs` / `build_programs` supply real per-system phases. Later dry-run work should import those, assert a real pytket circuit, and never re-implement the circuit.
