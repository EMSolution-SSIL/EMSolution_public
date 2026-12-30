"""Planning checks for the public PMSM D-model case; never launches a solver."""
import argparse
import sys
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(name + " must be finite and positive")
    return value

def preflight(request):
    if request.get("kind") != "pmsm-study-request":
        raise ValueError("Expected a study request, not an EMSolution input.json")
    machine = request["machine"]
    poles = positive(machine["poles"], "poles")
    slots = positive(machine["slots"], "slots")
    if int(poles) != poles or int(slots) != slots or int(poles) % 2:
        raise ValueError("Use an even integer pole count and integer slots")
    conditions = request["conditions"]
    if conditions.get("waveform") != "sinusoidal":
        raise ValueError("RMS-to-peak conversion is supported only for sinusoidal phase current")
    if request.get("case_id") != "pmsm-dmodel" or (poles, slots, machine.get("phases")) != (4, 24, 3):
        raise ValueError("This case is the 4-pole, 24-slot, three-phase D-model; prepare a separate case for variants")
    rpm = positive(conditions["rotor_speed_rpm"], "rotor_speed_rpm")
    samples = positive(conditions["samples_per_electrical_cycle"], "samples_per_electrical_cycle")
    if int(samples) != samples:
        raise ValueError("Sample count must be an integer")
    currents = conditions["phase_current_rms_a"]
    if not isinstance(currents, list) or not currents:
        raise ValueError("Expected a nonempty list of phase RMS currents")
    for value in currents:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError("Phase RMS currents must be finite and nonnegative")
    frequency = rpm * (poles / 120)
    if not math.isfinite(frequency) or frequency <= 0:
        raise ValueError("Derived electrical frequency must be finite and positive")
    period = 1 / frequency
    step = period / samples
    peaks = [value * math.sqrt(2) for value in currents]
    if not all(math.isfinite(value) for value in [frequency, period, step, *peaks]) or step <= 0:
        raise ValueError("Derived quantities must remain finite and the time step positive")
    return {"case_id": request["case_id"], "validation_level": "planning-only",
            "electrical_frequency_hz": frequency,
            "electrical_period_s": period,
            "requested_time_step_s": step,
            "mechanical_degrees_per_electrical_cycle": 720 / poles,
            "sinusoidal_phase_current_peak_a": peaks,
            "sampling_note": "Requested resolution; actual step must also satisfy the chosen mesh/motion scheme",
            "unresolved": ["Prepared EMSolution model/input and mesh",
                           "Geometry units, winding map, polarity and phase-angle convention",
                           "Material curves, active length, sector and circuit scaling",
                           "Compatible installed product and output definitions",
                           "Reader acceptance, convergence and physical comparison not executed"],
            "solver_executed": False, "mesh_generated": False}

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, default=ROOT / "case-studies/pmsm-dmodel/study-request.json")
    parser.add_argument("--cad", type=Path, help="Optional locally obtained CAD; only a file hash is computed")
    args = parser.parse_args(argv)
    try:
        report = preflight(json.loads(args.request.read_text(encoding="utf-8")))
        if args.cad:
            report["local_cad_sha256"] = hashlib.sha256(args.cad.read_bytes()).hexdigest()
            report["cad_note"] = "Hash only; shape, units and mesh not verified"
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2  # Unresolved model/runtime checks are intentionally retained.
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, str(exc) + "\n")

if __name__ == "__main__":
    raise SystemExit(main())
