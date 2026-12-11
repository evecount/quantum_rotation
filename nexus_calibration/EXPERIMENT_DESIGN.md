# Experiment design and schema

Proposed, not yet run.

- Circuit: 4-site, 9-qubit single-ancilla blind parity test from the frozen baseline. Name the representation (pytket or Guppy) in every result; do not mix gate counts.
- Pair types: identical and contrasting.
- Shot budgets: 100, 1024, 4096.
- Seeds: 10 fixed seeds, recorded explicitly.
- Metric: empirical ancilla P(0) with 95% Wilson and Clopper-Pearson binomial confidence intervals against ideal statevector P(0). For a one-bit outcome, total variation distance collapses to the absolute P(0) difference, so intervals are the primary report.

Per-run fields:

`baseline_commit_hash, representation, backend_id, sdk_versions, circuit_qubits, native_gate_counts, circuit_depth, equivalence_passed, run_mode, pair_type, system_id, shots, seed_id, seed, count_0, count_1, p0_empirical, p0_ideal, ci95_wilson_low, ci95_wilson_high, ci95_clopper_pearson_low, ci95_clopper_pearson_high, job_id, timestamp_utc`

`backend_id` and `job_id` stay null for local dry runs. No result is public-facing until raw counts, seeds, budgets and intervals are present and checked.
