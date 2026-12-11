# Gated emulator-first plan

No hardware access, emulator access or quota is assumed. Public Quantinuum documentation checked 11 December 2026 lists Nexus client `qnexus`, Guppy `guppylang`, TKET `pytket` and Selene `selene-sim` among compatible components, and says Nexus targets are selected through a backend configuration. Documentation device names are examples only and do not establish workspace availability.

Sources:
- https://docs.quantinuum.com/platform/releases/
- https://docs.quantinuum.com/workflows/run-on-helios/
- https://docs.quantinuum.com/nexus/_sources/nexus_api/backend_configs.md.txt
- https://docs.quantinuum.com/nexus/_sources/support/faq.md.txt

1. **Reproduce the frozen baseline.** In an owner-approved local environment, install pinned dependencies, run the relevant tests, rebuild the 4-site pytket circuit from `SwapTestProgram`, hard-fail on `MockCircuit`, and record counts, depth and exact P(0) against baseline `38a5a6e4e6e21086eff25aadd0a68f19ce5355dd`.
2. **Authenticated workspace check.** The account owner signs in, confirms which emulator targets and capabilities are actually available, and decides aqora path versus qnexus path. Only then name a backend or write API calls. Verify compilation equivalence for the chosen representation.
3. **Dry-run scaffolding.** Add local-only dry run, fixed seeds, shot budgets, raw-result schema and analysis, with credentials only in the local environment.
4. **Tiny pilot.** One seed, minimal shots, to verify output shape and usage before scaling.
5. **9-qubit emulator sweep.** Identical and contrasting pairs, fixed budgets and seeds, raw ancilla counts and job identifiers recorded.
6. **Lock-rule recalibration and gate.** Recalibrate the repeat-until-success stopping rule against the measured emulator P(0) ceiling, compare false-accept/false-reject rates, and document a go/no-go decision on even requesting hardware.

Guardrails: no live-hardware claim, no chemical-similarity/docking performance claim, no zero-knowledge claim, no unverified Nexus features, no credentials in the repository.
