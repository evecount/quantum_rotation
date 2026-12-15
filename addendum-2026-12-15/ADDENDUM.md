# Q-Rotate parity runs addendum, 15 December 2026

Q-Rotate repository notes. This is not part of the QIP 2027 manuscript. The runs below are recorded in separate sections for provenance. They are different circuits in different settings, and no comparison between platforms is made or should be read into them.

## Circuit specification and correction

Four-site blind-parity screen, 9 qubits: ancilla q0, pocket q1-q4, ligand q5-q8. Preparation is R_y(pi/2) then R_z(phase) on each register site, followed by H on the ancilla, one controlled-SWAP per site pair (1,5), (2,6), (3,7), (4,8), H on the ancilla, and ancilla measurement. P(0) = (1 + |<psi_pocket|psi_ligand>|^2)/2.

Correction recorded 15 December 2026: the codebase defines a richer Hamiltonian H_tube = H_rot + H_phase + H_dihedral for dense-matrix verification, but H_phase, H_dihedral and the omega_x term were never synthesized into the simulated, compiled or executed circuits. In the simulated benchmark the ligand register receives single-qubit R_y(omega_y tau) and R_z(omega_z tau) rotations, and the pose angle is searched host-side. Register states are product states and the overlap has a closed form. Earlier wording presenting the coupled Hamiltonian as the implemented evolution was wrong.

## IBM Kingston hardware check, 15 December 2026

Two static circuits at tau = 0, plain SWAP test, 1,024 shots each. No rotation step, repeat-until-success loop, pose search or feed-forward was run. Pocket phases are the rhodopsin fingerprint from the codebase documentation: [0.176514690275, -3.039143616109, 0.257549034289, -1.897446165827]. Before submission, an independent nine-qubit statevector calculation agreed with the analytic overlap to below 1e-12, and circuit code and diagram mapping were re-checked immediately before each job.

- A, identical registers: counts 0 = 940, 1 = 84; P(0) = 0.918, ideal 1.000, Wilson 95% interval 0.900-0.933. Job dcgdvgtq9bcs73a93rs0.
- B, every ligand phase shifted +60 degrees: counts 0 = 643, 1 = 381; P(0) = 0.628, ideal 0.658203125, Wilson 95% interval 0.598-0.657. Job dcge15go52fc7383r6tg.

Data: `ibm_parity_rerun_2026-12-15.json`.

An earlier attempt on 4 December 2026, without those equivalence and mapping checks, returned a control below its test. It is inconclusive, because the executed circuit cannot be proven to be the designed circuit, and is not interpreted as a result.

## Quantinuum Nexus emulator runs

Pilot, 11 December 2026: one H2-Emulator pilot of the nine-qubit benchmark circuit at tau = 0.25, 100 shots: counts 0 = 97, 1 = 3; P(0) = 0.97, ideal 0.96753, Wilson 95% interval 0.9155-0.9897. This was an emulator pipeline check that the circuit compiles and runs cleanly in that environment. It is not hardware, not a noise ceiling, and not a performance claim.

Data: `nexus_pilot_2026-12-11.json`.

Identical-pair control, 15 December 2026: the repository `identical_tau0` nine-qubit SWAP-test circuit, pocket and ligand phases [0.3, 0.4, 0.5, 0.6], tau = 0, omega = (1.0, 0.5, 0.25), run once on H2-Emulator in the Q-Rotate Nexus Calibration project, 1,024 shots. Counts 0 = 992, 1 = 32; P(0) = 0.96875, ideal 1.0, Wilson 95% interval 0.956217866916015-0.9777783167964686, Clopper-Pearson 95% interval 0.956169020616092-0.9785288490256405. Exactly one compile job (394f42c6-fe33-4e1c-9f90-1262ce96c9bd) and one execute job (2c0cc87c-2e58-4703-bd44-8e09e2c27273); no hardware. This is an emulator control only, not a noise ceiling and not a performance claim.

Case note: identical phases at tau = 0.25 in the repository give ideal P(0) = 0.9916602311276639, which is a different case from the benchmark-rotation value 0.992157428405. That tau = 0.25 identical case was not submitted here.

Data: `nexus_control_2026-12-15.json`.

## What this shows, and what it does not

It shows the verified parity screen can be executed and returns a noisy overlap statistic in the designed direction on hardware, and that the benchmark circuit compiles and runs in the emulator pipeline. It does not show the pose search locking on hardware, a measured noise ceiling for the search, chemical similarity ranking, or any quantum advantage. Classical shape methods still dominate the benchmark in the manuscript.
