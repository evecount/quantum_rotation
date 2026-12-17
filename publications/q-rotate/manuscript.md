# Coordinate-Free Blind Parity with Lie-Algebraic Rotation: A Simulation Benchmark of a SWAP-Test Pose-Search Protocol

**Gwendalynn Lim and Benjamin Lim**
Eve Count, Singapore
gwen@evecount.com

Poster manuscript, QIP 2027, Singapore, February 2027.

> **What this paper is:** a complete protocol for comparing two molecular shapes without either side revealing the coordinates. The shapes stay private, only the overlap answer travels. The paper writes the method down end to end, compiles it to a trapped-ion native gate set, estimates its cost from the compiled circuit, adds a two-circuit hardware check of the parity screen alone, and reports honestly where today's classical tools still win.

> © 2026 Gwendalynn Lim and Benjamin Lim. Q-Rotate and the methods described in this manuscript are the intellectual property of Eve Count.
> All rights reserved. Circulation or posting of this manuscript grants no licence, express or implied, to the methods described in it.

## Abstract

We describe a quantum protocol for comparing molecular conformations, and for searching over their relative orientation, in which the evaluating party never sees atomic coordinates. Each conformation is encoded locally, on the client side, as a short list of phase angles: the angular moments of its radial shells. Single-qubit rotations load these angles onto a register. Relative orientation is searched host-side by re-encoding rotated poses; in the circuit actually simulated and compiled, the ligand register then receives the same single-qubit R_y(ω_yτ) and R_z(ω_zτ) rotations on each site. A richer Hamiltonian with phase-mismatch, exchange and dihedral-coupling terms is defined in the codebase for dense-matrix verification, but it was not synthesized into any circuit reported here, and no result below depends on it. Two registers are compared with a SWAP test, whose ancilla outcome satisfies P(0) = (1 + |⟨ψ_pocket|ψ_ligand⟩|²)/2, and a repeat-until-success loop — mid-circuit measurement, feed-forward phase kicks — searches for alignment. We benchmarked the whole thing in simulation, and separately executed two static parity circuits on real hardware as a check of the screen alone. Compiled to the Quantinuum H-series native gate set, the four-site circuit takes 9 qubits, 62 PhasedX and 32 ZZPhase gates at depth 68, and needs no SWAP routing. Across 180 shot-noise trials on six experimental structures, the search locked in 93.3% of trials (95% CI 88.7–96.1%). We also ran the classical methods a practitioner would reach for, and they win: ultrafast shape recognition and ROCS-style Gaussian overlap recover every pose exactly, in milliseconds, and the ranking the quantum fingerprint gives across structures correlates with neither classical score. On IBM Kingston, the identical-pair control read P(0) = 0.918 against an ideal 1.0 and a +60° shifted test read 0.628 against 0.658 (1,024 shots each); this is a two-circuit check at τ = 0, not the pose search. So what we are offering here is the protocol itself: blind parity comparison and pose search written down end to end, with costs attached and a noise ceiling modelled. It is not a quantum advantage, and we do not claim one.

**Keywords:** SWAP test; state overlap estimation; single-qubit rotation search; mid-circuit measurement and feed-forward; quantum information theory.

## 1. Introduction

The SWAP test is one of the oldest primitives in quantum information theory. It turns |⟨ψ|φ⟩|² into the bias of a single ancilla qubit: one controlled-SWAP per register site, one bit of output per shot. This paper takes that primitive as the whole interface of a comparison protocol, and works out what can and cannot be built on top of it.

The motivating application is conformational comparison. There is a reference conformation (the "pocket") and a candidate (the "ligand"); the question is how well they align, and if they align badly, whether some relative orientation does better. Classically, this problem is solved. We document that properly in Section 5 rather than brushing past it. What interests us is the shape of the protocol: the evaluating device gets only a compressed phase fingerprint of each conformation, prepares both registers itself, and returns a single parity statistic. The coordinates stay with the client. That makes the construction reduced-exposure, not cryptographic, and Section 2.3 is precise about what the evaluator does and does not learn.

The protocol has three parts. A *phase fingerprint* (Section 2.1) encodes a structure as one phase angle per radial shell; the map is deterministic and many-to-one. A *rotation step* (Section 2.2) applies single-qubit SU(2) rotations to the ligand register, while the pose angle itself is searched host-side; the richer Hamiltonian defined alongside it in the codebase is not part of the simulated or compiled circuit. And a *blind parity check with feedback* (Section 2.4): the SWAP-test ancilla is measured mid-circuit and, when a test fails, a phase kick is applied and the test runs again — a repeat-until-success (RUS) loop, implemented in the Guppy language for trapped-ion control hardware.

The benchmark below is simulation, with one narrow hardware exception in Section 4.1. We evaluated the compiled gate sequence exactly, as a statevector, with binomial shot sampling on top, and we ran a separate depolarising-noise study on the compiled circuit. Section 4 gives the simulated performance and the two-circuit hardware check. Section 5 puts the classical methods next to it. Section 6 lists the limitations, which are substantial; we count them as part of the result.

## 2. The protocol

### 2.1 Phase fingerprints

The client encodes a structure locally. Atoms are grouped into radial shells about the centroid. For each shell we compute a weighted angular moment M_k of the atomic positions about the z axis, and the shell contributes one phase angle, φ = arg(M_k)/k. A fingerprint is then the list of shell phases (4 or 8 sites in everything reported here), an element census, and a SHA-256 hash of the rounded phases. The encoder takes N atoms × 3 coordinates down to a handful of angles. Radii, the z-profile and all per-atom detail are discarded. The map is many-to-one, so a fingerprint does not fix the geometry. One property does a lot of work later: rotating a structure about z shifts all of its phases by the same amount, which is what makes a one-parameter pose search on fingerprints well-defined at all.

State preparation is shallow by design. Site qubit i of each register is prepared as

&nbsp;&nbsp;&nbsp;&nbsp;R_y(π/2) then R_z(φ_i) applied to |0⟩, i.e. the state (|0⟩ + e^{iφ_i}|1⟩)/√2.

For two registers prepared this way, the SWAP-test probability has a closed form, P(0) = (1 + Π_i cos²(Δφ_i/2))/2, where Δφ_i is the per-site phase difference. Two things follow, and both shape the rest of the paper. P(0) can never drop below 1/2, so the "dissimilar" end of the scale is squeezed into [0.5, ~0.65]. And one ancilla outcome on its own says almost nothing: parity is a statistic over hundreds of shots, not a verdict per shot.

### 2.2 Rotation: what the circuit does, and what it does not

In every circuit simulated or compiled for this paper, the rotation step is single-qubit only. After state preparation, each ligand site receives the same two rotations, R_y(ω_yτ) then R_z(ω_zτ); the benchmarks use τ = 0.25 and ω = (1.0, 0.5, 0.25), and ω_x is not used by the circuit builder at all. The pose angle being searched is changed host-side, by rotating the probe coordinates and re-encoding the fingerprint, not by an entangling evolution on the register. The register states therefore remain product states, which is why the overlap in Section 2.1 has a closed form.

The codebase also defines, in its operators module, a richer Hamiltonian

&nbsp;&nbsp;&nbsp;&nbsp;H_tube = H_rot + H_phase + H_dihedral,

with H_rot = Σ_k (ω_x X_k + ω_y Y_k + ω_z Z_k), H_phase = Σ_m ΔΦ_m Z_m + Σ_{⟨j,k⟩} J_jk (X_jX_k + Y_jY_k), and H_dihedral = χ Σ_m Z_mZ_{m+1}, together with its dense matrix and exp(−iτH_tube) for classical verification; the SU(2) generator closure [S_a, S_b] = iε_abc S_c is checked there to an error below 1e-12. None of H_phase (neither its phase-mismatch nor its exchange term), H_dihedral, or the ω_x term was synthesized into the pytket circuit, the statevector benchmark, the noise study, or the gate counts in Section 3, whose two-qubit gates come from the controlled-SWAPs alone. Earlier wording that presented U_tube(τ) = exp[−iτ(H_rot + H_phase)] as the implemented evolution was wrong, and has been corrected here. Synthesizing the coupled Hamiltonian is future work, and would change both the circuit cost and the product-state analysis.

### 2.3 Blind parity (the SWAP test as an interface)

The evaluator holds two registers of n sites each, plus one ancilla: 2n + 1 qubits in total (9 or 17 in our experiments). It puts the ancilla in superposition, applies a controlled-SWAP per site, and measures the ancilla. The outcome distribution gives P(0) = (1 + |⟨ψ_pocket|ψ_ligand⟩|²)/2. The classical controller sees one bit per shot; neither register is ever read out.

What does the evaluator actually learn? The fingerprints it was handed (shell angles and an element census), and the overlap statistic it computed. It does not learn any atomic coordinate, radius, bond or residue identity — none of that is transmitted, and the client code has no path that serialises one. But this is **not** a zero-knowledge guarantee, and the protocol's own documentation says so: the fingerprint is a deterministic, lossy function of the structure, and an evaluator who accumulates fingerprints of related structures can compare them against each other. The accurate label is *coordinate-free, reduced-exposure* comparison.

### 2.4 Repeat-until-success feedback

A pose search is a sequence of parity tests with corrections in between. Each test block is 100 shots; afterwards, the host estimates P(0) and its one-sided 95% lower confidence bound. If the bound clears 0.90, the search *locks* and stops. Otherwise the ligand register is re-prepared, a phase kick R_y(δθ) is applied — from a deterministic sweep schedule or a random walk, in the implementation — and the test repeats, up to 15 iterations. The re-preparation step matters. After a failed SWAP test the two registers are left in a correlated state, and kicking that state is not a kick on a fresh ligand; re-preparing is what makes every test block an independent Bernoulli trial with the stated P(0).

The loop is implemented as a native Guppy kernel with mid-circuit measurement of the ancilla and feed-forward branching, targeting trapped-ion control hardware. Two quirks of the toolchain shaped the code, and they are worth writing down for anyone trying to reproduce it: the compiler lowers only loops with compile-time trip counts (so the kernel is a static loop over a fixed slot budget with a guard), and kick angles must fold to compile-time constants. The protocol's decision rule, however, is host-side statistics, and is independent of these constraints.

## 3. Compilation to trapped-ion native gates

Circuits are built in pytket and rebased to the Quantinuum H-series native gate set (PhasedX, virtual R_z, ZZPhase), exploiting all-to-all QCCD connectivity. One controlled-SWAP per site compiles to 8 ZZPhase gates, so the four-site circuit carries:

| Quantity | 4 sites | 8 sites |
|---|---|---|
| Qubits (2n + 1) | 9 | 17 |
| PhasedX gates | 62 | 122 |
| ZZPhase gates | 32 | 64 |
| SWAP routing gates | 0 | 0 |
| Circuit depth | 68 | ~120 |
| Estimated cost, 100 shots | ≈ 13.6 HQC | — |

These are compilation results only. Compilation to a gate set is not execution, and no circuit in this project has been run on H-series hardware. The hardware check in Section 4.1 was a separate two-circuit run on a superconducting device and does not validate these trapped-ion costs.

## 4. Simulation results and a hardware check

**Method.** Outcomes are obtained by exact statevector simulation of the compiled gate sequence with binomial sampling of the ancilla at 100 shots per circuit, using the lock rule of Section 2.4 (one-sided 95% lower bound on P(0) above 0.90; at most 15 iterations). Benchmark structures are six experimental systems — ligands from RCSB PDB entries 1U19, 1EMA, 7VH8, 3LN1, PubChem 2272, and molecular hydrogen as an analytic reference — each started from a fixed misalignment and resampled over 30 independent shot-noise trials (180 trials per configuration).

**Lock rates (ideal simulation).** The four-site search locked in 168/180 trials (93.3%, 95% CI 88.7–96.1%), using a mean of 4.3 circuits per trial. Per system, lock rates were 100% for rhodopsin (1U19), the GFP chromophore (1EMA), Mpro–nirmatrelvir (7VH8) and molecular hydrogen; 86.7% for COX-2–celecoxib (3LN1); and 73.3% for azobenzene (2272). Scoring recovered poses by heavy-atom RMSD to the deposited pose, 94.4% of four-site trials finished within 2 Å (65% within 1 Å), with mean angular errors of 10–50° depending on system. The eight-site configuration was worse, not better: 88.3% within 2 Å and an 87.8% lock rate, because each additional site multiplies another cos² factor into P(0) and compresses the signal the lock rule must detect.

**Noise ceiling.** Placing a depolarising channel on the compiled circuit (two-qubit error probability p2 after each ZZPhase, p1 = p2/10 after each PhasedX, readout flip 2×10⁻³) shows the lock rule, not the search, failing first: a lock needs a true P(0) of ≈ 0.945 for a 100-shot lower bound to clear 0.90, and gate noise caps the attainable P(0) at a perfect pose. At the published H2 operating range (p2 = 1–2×10⁻³) the nine-qubit lock rate is essentially unchanged (91.7% at both points); it crosses 80% at p2 ≈ 4.2×10⁻³. The 17-qubit configuration crosses 80% at p2 ≈ 1.3×10⁻³ — inside the typical-to-maximum range of the H2 data sheet — and should not be described as hardware-ready under the current lock rule. These are model results: the channel omits crosstalk, leakage, memory and transport errors, which on a QCCD device are not negligible at depth 68–120.

**Step counts, with the caveat attached.** Counting search steps against a naive three-axis 30° orientation grid gives reductions of up to 3,360×. We report this number only to disown it: Section 5 shows the grid is not the classical method anyone runs, and the comparison does not survive contact with a fair baseline.

### 4.1 A two-circuit hardware check

On 15 December 2026 we executed two static four-site parity circuits on IBM Kingston (Open Plan), 1,024 shots each. These are the plain SWAP test at τ = 0: R_y(π/2) then R_z(φ_i) preparation on both registers, one controlled-SWAP per site, ancilla measured. No rotation step, no repeat-until-success loop, no pose search, and no mid-circuit feed-forward was run. The pocket phases are the rhodopsin fingerprint in the codebase documentation. Before submission, an independent nine-qubit statevector calculation agreed with the analytic overlap to below 1e-12 for both circuits, and the circuit code and diagram mapping (ancilla q0; controlled-SWAPs on site pairs (1,5), (2,6), (3,7), (4,8); ancilla measured) were re-checked immediately before each job.

| Circuit | Ideal P(0) | Counts 0/1 | Measured P(0) | Wilson 95% interval | Job |
|---|---:|---:|---:|---:|---|
| A, identical registers | 1.000 | 940/84 | 0.918 | 0.900–0.933 | dcgdvgtq9bcs73a93rs0 |
| B, every ligand phase +60° | 0.658 | 643/381 | 0.628 | 0.598–0.657 | dcge15go52fc7383r6tg |

The ordering and neighbourhood are as designed, with the control showing the expected device ceiling below 1.0 rather than a perfect lock. This shows only that the verified parity screen executes on hardware and returns a noisy overlap statistic in the right direction. It does not show that the pose search locks on hardware, does not measure the Section 4 noise ceiling, and is not evidence of quantum advantage; the classical baseline in Section 5 still dominates. An earlier attempt on 4 December 2026, without the equivalence and mapping checks above, returned a control below its test and is inconclusive: we cannot prove the circuit executed then was the circuit designed, so those numbers are disclosed here as a failed verification, not interpreted as a result.

## 5. The classical baseline, fairly stated

We benchmarked the same six systems, from the same starting misalignments, with the two standard classical tools for this problem: USR (ultrafast shape recognition; twelve distance moments, exactly rotation-invariant) and Gaussian volume overlap in the style of ROCS (closed-form overlap integrals, optimised over orientation). The findings, which we regard as a result of this work rather than an embarrassment to it:

- Gaussian overlap with standard inertial-frame starts recovers **every** deposited pose **exactly** (0.00° error, 0.000 Å RMSD) in 8 score evaluations and 2–3 ms per system; a one-parameter z-grid at the quantum search's own angular resolution needs 24 evaluations and is within 5° and 0.3 Å everywhere. USR identifies each shape in under a millisecond with no search at all (it returns no pose, being rotation-invariant by construction; the quantum fingerprint is rotation-*equivariant*, which is precisely why it can support a pose search and why it needs one).
- The quantum search, on identical inputs, needs 430–560 shots across 4–6 circuits to reach 10–50° mean error, and misses the 2 Å bar in 6–12% of trials. There is no axis — accuracy, evaluations, wall-clock, robustness — on which it beats the classical baseline on these systems.
- Across the 30 off-diagonal structure pairs, the quantum fingerprint's similarity ranking has **no rank correlation** with either classical score (Spearman ρ = +0.03 against USR, −0.10 against Gaussian Tanimoto; the two classical scores agree with each other at ρ = +0.77). A four-angle fingerprint is simply too lossy to order chemical similarity: unrelated pairs land at P(0) ≈ 0.5–0.65, in the shot noise, because P(0) is bounded below by 1/2.

## 6. Limitations

1. **Benchmark in simulation, hardware check narrow.** Every benchmark number in Section 4 is from classical simulation (statevector with shot sampling; Pauli-trajectory sampling for the noise study). The only hardware execution is the two static τ = 0 parity circuits in Section 4.1; the rotation step, RUS loop and pose search have not been run on hardware.
2. **No quantum advantage is claimed or implied.** On the benchmark systems the classical baseline dominates the quantum protocol on every measured axis (Section 5). The step-count reductions quoted in earlier project material compare against a grid search nobody uses and should not be cited as evidence of advantage.
3. **The fingerprint is lossy.** Four to eight shell angles cannot carry chemical similarity; cross-structure rankings from P(0) do not reproduce classical similarity orderings. Self-recognition and pose search at fixed identity are the regimes the protocol actually addresses.
4. **Blindness is reduced exposure, not zero knowledge.** Section 2.3 states what the evaluator learns. The same fingerprint comparison could be performed classically on a trusted machine; blindness is a property of this protocol's data flow, not an advantage over the classical baseline.
5. **Noise model is a model.** Uniform depolarising noise with p1 = p2/10 omits crosstalk, leakage, memory and shuttling errors. The 17-qubit configuration is already marginal under this optimistic model.
6. **Small, fixed benchmark.** Six structures, fixed starting misalignments, one search axis family. Nothing here tests the regime in which a richer quantum encoding might behave differently; the present encoder is too lossy for that question to arise.

## 7. Conclusion

As it stands, Q-Rotate is a working piece of protocol engineering. It has a coordinate-free fingerprint, a single-qubit rotation step (with a coupled Hamiltonian defined but not synthesized), a SWAP-test parity interface, and a mid-circuit feed-forward search loop, compiled to a real device's native gate set and costed in that device's own currency. And it has been benchmarked — including against the classical methods that currently beat it on every axis. That is what we are submitting to QIP: overlap estimation used as an interface, formulated precisely and evaluated without trimming the awkward parts. The negative results are stated as sharply as the constructions: the compression floor of P(0), the lock rule's noise ceiling, how lossy small fingerprints turn out to be. What is left open is concrete. Richer encodings whose fingerprints can carry similarity. Lock rules calibrated to a measured device ceiling rather than a modelled one. And a hardware execution of the actual search, beyond the two-circuit parity check in Section 4.1, to replace the noise model of Section 4 with data. A recursive refinement of the fingerprint map has been proposed in project notes as one route to richer encodings; it is not implemented in the current codebase and no result here depends on it.

## References

1. H. Buhrman, R. Cleve, J. Watrous, R. de Wolf, "Quantum fingerprinting," *Physical Review Letters* 87, 167902 (2001). (SWAP-test overlap estimation.)
2. P. J. Ballester, W. G. Richards, "Ultrafast shape recognition to search compound databases for similar molecular shapes," *Journal of Computational Chemistry* 28, 1711–1723 (2007).
3. J. A. Grant, M. A. Gallardo, B. T. Pickup, "A fast method of molecular shape comparison: a simple application in the Gaussian approximation," *Journal of Computational Chemistry* 17, 1653–1666 (1996).
4. Quantinuum, *System Model H2 Product Data Sheet*, v2.00 (October 2024). Gate and SPAM error figures used in Section 4.
5. G. Lim et al., Project Q-Rotate source code and documentation, release v3.0.0, https://github.com/evecount/quantum_rotation — including docs/08 (classical baseline), docs/09 (noise study) and docs/10 (client/node protocol), from which Sections 4–5 are drawn.
6. RCSB Protein Data Bank entries 1U19, 1EMA, 7VH8, 3LN1; PubChem CID 2272 (azobenzene).

## Acknowledgements

Benchmarks were produced with the open-source Q-Rotate codebase (pytket, Guppy/guppylang, NumPy/SciPy). AI tools helped with drafting and editing the text; the authors reviewed the manuscript in full, checked every reported number against the project benchmark files, and remain solely responsible for its correctness. This manuscript contains no molecular docking coordinate mappings, no per-structure pose tables beyond the aggregate statistics above, and no commercial material.
