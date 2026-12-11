#!/usr/bin/env python3
"""One 100-shot Q-Rotate pilot on Quantinuum Nexus H2-Emulator.

Run inside Nexus Lab, where qnexus authentication is automatic. No
credentials are read or stored here. Official Quantinuum examples document:
  qnx.projects.get_or_create(name=...)
  qnx.circuits.upload(name=..., circuit=..., project=...)
  qnx.QuantinuumConfig(device_name="H2-Emulator")
  qnx.start_compile_job / qnx.start_execute_job / qnx.jobs.wait_for
  qnx.jobs.results(ref)[0].download_result().get_counts()

This submits one compile job and ONE execute job (100 shots, emulator only).
It refuses to run again if the result or pending-submission file exists,
unless --force is explicitly supplied.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
CIRCUIT_PATH = HERE / "circuits" / "benchmark_test_inputs.raw.pytket.json"
DEFAULT_OUTPUT = HERE / "results" / "nexus_lab_pilot_h2_emulator_100.json"
PROJECT_NAME = "Q-Rotate Nexus Calibration"
DEVICE_NAME = "H2-Emulator"
SHOTS = 100
BASELINE = {
    "case": "benchmark_test_inputs",
    "tau": 0.25,
    "ideal_p0_statevector": 0.9675327619677996,
    "baseline_commit": "38a5a6e4e6e21086eff25aadd0a68f19ce5355dd",
    "branch_commit_before_pilot_script": "886573f7f59676a0fbd54ba8c00f6b5615dbe1df",
    "qubits": 9,
    "classical_bits": 1,
}


def wilson(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0.0, (c - h) / d), min(1.0, (c + h) / d)]


def _binom_cdf(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def clopper_pearson(k: int, n: int, alpha: float = 0.05) -> list[float]:
    """Exact interval by bisection; avoids a scipy dependency."""
    def solve(fn, target):
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if fn(mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    lower = 0.0 if k == 0 else solve(lambda p: 1 - _binom_cdf(k - 1, n, p), alpha / 2)
    # CDF decreases in p, so invert the comparison via negative values.
    upper = 1.0 if k == n else solve(lambda p: -_binom_cdf(k, n, p), -alpha / 2)
    return [lower, upper]


def ref_id(ref) -> str | None:
    for obj in (ref, getattr(ref, "annotations", None)):
        for attr in ("id", "uuid", "_id"):
            value = getattr(obj, attr, None) if obj is not None else None
            if value is not None:
                return str(value)
    dump = getattr(ref, "model_dump", None)
    if callable(dump):
        try:
            data = dump(mode="json")
            for key in ("id", "uuid", "_id"):
                if data.get(key) is not None:
                    return str(data[key])
        except Exception:
            pass
    return None


def ancilla_counts(result) -> tuple[dict[str, int], dict[str, int]]:
    raw = result.get_counts()
    if not raw:
        raise RuntimeError("Nexus result contained no counts")
    # Locate c[0] if pytket exposes result bit order; otherwise require 1 bit.
    index = 0
    bits = list(getattr(result, "c_bits", []) or [])
    if bits:
        labels = [str(b) for b in bits]
        matches = [i for i, x in enumerate(labels) if x in {"c[0]", "c0"}]
        if len(matches) != 1:
            raise RuntimeError(f"Cannot uniquely locate ancilla c[0] in result bits {labels}")
        index = matches[0]
    counts, raw_json = {"0": 0, "1": 0}, {}
    for key, value in raw.items():
        key_tuple = key if isinstance(key, tuple) else tuple(key)
        if not bits and len(key_tuple) != 1:
            raise RuntimeError(f"Expected one measured bit, got count key {key_tuple!r}")
        bit = str(int(key_tuple[index]))
        if bit not in counts:
            raise RuntimeError(f"Unexpected ancilla outcome {bit!r}")
        counts[bit] += int(value)
        raw_json["".join(str(int(x)) for x in key_tuple)] = int(value)
    if sum(counts.values()) != SHOTS:
        raise RuntimeError(f"Expected {SHOTS} shots, result contains {sum(counts.values())}")
    return counts, raw_json


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="allow replacing an existing result/pending guard")
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    ap.add_argument("--check", action="store_true", help="validate local files/plan only; import no qnexus and submit nothing")
    args = ap.parse_args()
    pending = args.output.with_suffix(".pending.json")
    circuit_dict = json.loads(CIRCUIT_PATH.read_text())
    print(json.dumps({
        "plan": "ONE Nexus compile job, then ONE execute job",
        "project": PROJECT_NAME, "backend": DEVICE_NAME, "shots": SHOTS,
        "circuit": str(CIRCUIT_PATH), "output": str(args.output),
        "hardware": False, "baseline": BASELINE,
    }, indent=2))
    if args.check:
        print("CHECK ONLY: no qnexus import, no job submitted.")
        return 0
    for path in (args.output, pending):
        if path.exists() and not args.force:
            print(f"REFUSING duplicate submission: {path} exists (use --force only deliberately)", file=sys.stderr)
            return 2

    import qnexus as qnx
    from pytket import Circuit

    circuit = Circuit.from_dict(circuit_dict)
    if circuit.n_qubits != 9 or circuit.n_bits != 1:
        raise RuntimeError(f"Expected 9 qubits/1 bit, got {circuit.n_qubits}/{circuit.n_bits}")
    try:
        config = qnx.QuantinuumConfig(device_name=DEVICE_NAME)
    except Exception as exc:
        print(f"Documented {DEVICE_NAME!r} config was rejected by installed qnexus: {exc}", file=sys.stderr)
        print("QuantinuumConfig fields:", getattr(qnx.QuantinuumConfig, "model_fields", None), file=sys.stderr)
        print("QuantinuumConfig doc:", qnx.QuantinuumConfig.__doc__, file=sys.stderr)
        print("STOPPING before any job. Check Nexus Backends/device_name in this Lab version.", file=sys.stderr)
        return 3

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    project = qnx.projects.get_or_create(name=PROJECT_NAME)
    qnx.context.set_active_project(project)
    circuit_ref = qnx.circuits.upload(
        name=f"Q-Rotate benchmark tau0.25 raw {stamp}", circuit=circuit, project=project
    )
    compile_ref = qnx.start_compile_job(
        programs=[circuit_ref], name=f"Q-Rotate H2-Emulator compile {stamp}",
        optimisation_level=1, backend_config=config, project=project,
        skip_intermediate_circuits=False,
    )
    print(f"Compile job: {ref_id(compile_ref) or compile_ref}")
    qnx.jobs.wait_for(compile_ref)
    compiled = [item.get_output() for item in qnx.jobs.results(compile_ref)]
    if len(compiled) != 1:
        raise RuntimeError(f"Expected one compiled circuit, got {len(compiled)}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    pending.write_text(json.dumps({"state": "about_to_submit_execute", "stamp": stamp,
                                   "compile_job_id": ref_id(compile_ref)}, indent=2) + "\n")
    execute_ref = qnx.start_execute_job(
        programs=compiled, name=f"Q-Rotate H2-Emulator pilot 100 shots {stamp}",
        n_shots=[SHOTS], backend_config=config, project=project,
    )
    execute_id = ref_id(execute_ref)
    pending.write_text(json.dumps({"state": "execute_submitted", "stamp": stamp,
                                   "compile_job_id": ref_id(compile_ref),
                                   "execute_job_id": execute_id}, indent=2) + "\n")
    print(f"Execute job: {execute_id or execute_ref}")
    qnx.jobs.wait_for(execute_ref)
    refs = qnx.jobs.results(execute_ref)
    if len(refs) != 1:
        raise RuntimeError(f"Expected one execution result, got {len(refs)}")
    counts, raw_counts = ancilla_counts(refs[0].download_result())
    k = counts["0"]
    record = {
        "schema": "qrotate.nexus_lab_pilot.v1", "submitted_utc_stamp": stamp,
        "project": PROJECT_NAME, "project_id": ref_id(project),
        "backend": DEVICE_NAME, "backend_config": "qnx.QuantinuumConfig(device_name='H2-Emulator')",
        "hardware": False, "shots": SHOTS, "optimisation_level": 1,
        "circuit_file": "nexus_calibration/circuits/benchmark_test_inputs.raw.pytket.json",
        "circuit_id": ref_id(circuit_ref), "compiled_circuit_id": ref_id(compiled[0]),
        "compile_job_id": ref_id(compile_ref), "execute_job_id": execute_id,
        "result_id": ref_id(refs[0]), "counts": counts, "raw_counts": raw_counts,
        "p0_empirical": k / SHOTS, "ci95_wilson": wilson(k, SHOTS),
        "ci95_clopper_pearson": clopper_pearson(k, SHOTS), "baseline": BASELINE,
        "note": "One 100-shot emulator pilot; not hardware, not a performance or advantage claim.",
    }
    args.output.write_text(json.dumps(record, indent=2) + "\n")
    pending.unlink()
    print(json.dumps(record, indent=2))
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
