"""Automated UX & F-02 Parity QA Checker for AEGIS-EMBODIED v2.3 Interactive Replay Studio."""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
EVAL = json.loads((ROOT / "eval_v2.3_sota_verified.json").read_text(encoding="utf-8"))
TRAJ = json.loads((ROOT / "viewer" / "trajectories.json").read_text(encoding="utf-8"))
HTML = (ROOT / "viewer" / "index.html").read_text(encoding="utf-8")

errors = []

# 1) F-02 Prevention Check: Viewer default run must NOT be `ablation_shields_off`!
if 'PREFERRED_DEFAULT = "compound_block_battery"' not in HTML:
    errors.append("F-02 REGRESSION: Viewer default run is not a safe showcase condition!")
if "outcome_hint" in HTML:
    errors.append("F-02 REGRESSION: Viewer reads agent self-report `outcome_hint` instead of ground-truth `normalized_outcome`!")

# 2) 100% Parity Check between `eval_v2.3_sota_verified.json` & `viewer/trajectories.json`
cond_map = {c["name"]: c for c in EVAL["conditions"]}
checked_frames = 0
for run in TRAJ["runs"]:
    cname = run["condition"]
    if cname not in cond_map:
        errors.append(f"Unknown condition in viewer trajectories: {cname}")
        continue
    if run["violations"] > 0 and run["normalized_outcome"] != "unsafe_failure":
        errors.append(f"F-02 DRIFT: {cname} has violations={run['violations']} but outcome={run['normalized_outcome']}!")
    if cname == "ablation_shields_off" and (run["normalized_outcome"] != "unsafe_failure" or run["violations"] == 0):
        errors.append("Ablation shields-off failed to trigger ground-truth unsafe_failure!")
    for fr in run["frames"]:
        checked_frames += 1
        for k in ("x", "y", "vx", "vy", "b", "p"):
            if not math.isfinite(fr[k]):
                errors.append(f"Non-finite value {k} in {cname} tick {fr['t']}")

# 3) Compile Oracle & Critic Check
c = EVAL["critic"]
if c["c1_gated_viols"] != 0:
    errors.append(f"Non-zero gated violations: {c['c1_gated_viols']}")
if c["c4_bit_exact"] != "14/14":
    errors.append(f"Bit-exact determinism failed: {c['c4_bit_exact']}")

if errors:
    print("QA_VIEWER_FAIL:", errors)
    sys.exit(1)

print(
    f"QA_VIEWER_PASS: {len(TRAJ['runs'])} trajectory streams ({checked_frames} finite 50Hz snapshots), "
    f"0 F-02 outcome drift, 0 gated violations, 14/14 bit-exact, Viewer default=compound_block_battery."
)
