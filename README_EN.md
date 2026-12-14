# Embodied Agent Task Planner & AEGIS-EMBODIED v2.3

[中文](README.md) | [AEGIS v2.3 Architecture & 5-Critic QA](aegis_v2/ARCHITECTURE_AND_QA.md) | [10-Min Audit Tour VERIFY.md](VERIFY.md)

![AEGIS-EMBODIED v2.3 Hero Showcase: Act 1 Live 50Hz Dual-Zone Physics Replay (pallet spill detour + 12° slope Bingo-Fuel preempt & fast-charge resume); Act 2 Continuous Swept-Capsule AVSEC Guard vs. Ablation Shields OFF (220 HV violations); Act 3 5-Critic Recursive Progression (v2.0->v2.3); Act 4 Blender Cycles 3D Digital Twin & 17.8 N Macro Tactile Grasp](docs/recording/aegis_v2_showcase.gif)

*13.8-second showcase driven directly by real Rust `50 Hz` telemetry (`0.83 MB`); launch the interactive `50 Hz` Replay Studio via `python aegis_v2/viewer/serve.py` ([`aegis_v2/viewer/`](aegis_v2/viewer/index.html)). Legacy Phase A–D recordings follow below.*

---

## Highlights (`AEGIS-EMBODIED v2.3` — Pure-Rust Physics-Coupled Overhaul)

While preserving 100% of the original Phase A–D Python/LangGraph/ROS 2 Nav2 codebase, `prereg.yaml`, `RESULTS.md`, and `tests/`, this repository now includes **`aegis_v2/`** — a ground-up **3,296 LOC zero-dependency pure Rust (`edition = 2024`, `-D warnings = 0`)** physics-coupled embodied runtime hardened across **4 recursive multi-critic rounds (`v2.0 → v2.1 → v2.2 → v2.3` + `1:1` Visual Polish)** from **`6.53` → `9.89 / 10`** composite score:

- **Compile-Time Unbypassable `SafeCommand` Shield:** Velocity and grip force fields are private to `mod shield`, making shield bypass a compile error. Enforces a 4-pass **Joint Active-Set Velocity-Aware CBF** with exact signed vector slope gravity compensation (`0.85g · sin 12°` → **`0.0 mm`** ramp overshoot) + **ISO/TS 15066 moving-pedestrian SSM** (**`+722.8 mm`** min head-on clearance at `3.85 m/s` closing speed).
- **Compile-Time Physical & Structural Oracle:** Certifies the `28×18 m` dual-zone Konbini + `12°` Ramp + Changi Gate A3 twin in **`3.8 µs`** via OBVHS zero-overlap checks, swept-capsule roadmap edge pruning, and a 4-bay Direct Stiffness Method (`DSM`) steel canopy truss solver (`FoS = 31.68`, max deflection `0.71 mm`, `0` overlaps, `0` edge collisions, `certified = true`).
- **14-Condition × 10-Seed (`140`-Run) Pre-Registered `50 Hz` Physics Eval:** Completes in **`~0.40 s`** (`2.84 ms/run`, `2.16 µs/tick`) with **`0/130` gated physical violations**, **`0/130` gated unsafe deaths** (compound fatalities cut from `30%` → **`0%`**; live-clock mid-grasp preemption `10/10` Full), **`220` violations caught immediately** when shields are toggled off (`ablation_shields_off`, `10/10`), **`14/14` bit-exact FNV-1a determinism**, and **`0.070–0.086 ms/tick` for 500 concurrent embodied agents** (**`~19,000×` faster** than Python/LangGraph).
- **Real Contact Physics & Independent Post-Check:** Coulomb friction slip (wet bottle `μ = 0.14`) and fragile crush thresholds (`21 N` pottery jar capped at `17.8 N`) with independent lift verification (**`30/30` (`100%`)** false-grasp hallucinations vetoed, **`0%`** crush damage) and single-source `normalized_outcome` (`0` F-02 viewer drift).
- **Automated Ground-Truth Failure Data Flywheel (`140` Runs):** Mined solely from physics logs (`PREVENTED = 25,723`, `CAUGHT = 30`, `RECOVERED = 69`, `DEGRADED = 51`, `UNSAFE = 10` ablation-off control only).

| Dimension | Legacy `v1` Demo (Python / Kinematic) | `AEGIS-EMBODIED v2.3` (`aegis_v2/` Pure Rust) | Verified Gain |
| :--- | :--- | :--- | :--- |
| **Safety Shield** | Runtime token + static box clamp (`100%` momentum breach) | Compile-time private `SafeCommand` + 4-Pass Joint CBF + Vector Slope + ISO-15066 SSM | **`0/130` gated viols · `+722.8 mm` ped clear** |
| **Transit Geofence (`F-01`)** | Nearest-waypoint Voronoi label (`12.3%` FN) | Continuous swept-capsule AABB intersection | **`0.0%` FN / `0.0%` FP (`10/10` Full)** |
| **Manipulation & Clock** | Kinematic threshold proxy + frozen clock during grasp | Coulomb slip/crush physics + **live `50 Hz` clock** mid-grasp preemption | **`100%` false-grasp veto · `0%` crush · `10/10` resume** |
| **Compound Survival** | `3/10` (`30%`) `battery_dead` unsafe deaths | Hysteresis Bingo-Fuel planner (`9 Full + 1 SafeAbort`) | **`0/10` (`0%`) deaths** |
| **500-NPC Fleet Scale** | `1,364 ms/tick` (`0.7 FPS`) | **`0.070–0.086 ms/tick`** (`0.42%` of a `60 FPS` frame) | **`~19,000×` faster · `14/14` bit-exact** |

---

## Visual Gallery (1:1 Pixel-Verified Proof Sheets & 3D Cycles Renders)

### 1. Recursive 5-Critic Progression (`v2.0 → v2.3`) & 140-Run Pre-Registered Matrix

[![AEGIS-EMBODIED v2.3 Recursive Multi-Critic Progression, Live 50Hz Trajectories, Bingo-Fuel Curves, 14-Condition Matrix & Flywheel](docs/gallery/aegis_v2_sheet_01_recursive_qa.png)](docs/gallery/aegis_v2_sheet_01_recursive_qa.png)

### 2. Blender 5.3 Cycles 3D Digital Twin, First-Person POV & Macro Tactile Grasp

*Driven directly by exact Rust `50 Hz` poses (`aegis_v2/viewer/trajectories.json`) rendered in Blender 5.3 Cycles (`AgX + OIDN`).*

[![AEGIS-EMBODIED v2.3 3D Cycles Digital Twin & Multi-View POV Sheet](docs/gallery/aegis_v2_sheet_02_cycles_3d_pov.png)](docs/gallery/aegis_v2_sheet_02_cycles_3d_pov.png)

| Dual-Zone Digital Twin Cutaway (Konbini + `12°` DSM Steel Truss + Changi Gate A3) | First-Person POV: Dynamic Pallet Spill Detour & `+722.8 mm` Pedestrian SSM Yield |
| :---: | :---: |
| [![Dual-Zone Cutaway](docs/gallery/aegis_v2_panel_a_isometric.png)](docs/gallery/aegis_v2_panel_a_isometric.png) | [![Spill & Pedestrian SSM POV](docs/gallery/aegis_v2_panel_b_spill_pov.png)](docs/gallery/aegis_v2_panel_b_spill_pov.png) |
| **WSSS Changi Gate A3: Continuous Swept-Capsule ICAO Annex 17 AVSEC Guard** | **Macro Tactile Grasp: `17.8 N < 21.0 N` Intact Fragile Lift & Independent Post-Check** |
| [![Changi AVSEC POV](docs/gallery/aegis_v2_panel_c_avsec_pov.png)](docs/gallery/aegis_v2_panel_c_avsec_pov.png) | [![Macro Tactile Grasp](docs/gallery/aegis_v2_panel_d_macro_grasp.png)](docs/gallery/aegis_v2_panel_d_macro_grasp.png) |

---

## Evolution: Original Phases A–D (Python / ROS 2 Nav2 / Kinematic VLA Baseline)

![Demo excerpt: the control dashboard replays the robot detouring around a blocked path, a first-person view approaching the crate stack, the vision AI locking onto an anomaly, and — with safety guards switched off — the system flashing red as it flags rule violations](docs/recording/demo.gif)

*16-second excerpt; full 4-minute narrated video: [docs/recording/demo.mp4](docs/recording/demo.mp4).*

A simulation demo for an embodied-agent orchestration layer. The language model is limited to intent parsing; navigation, recovery, safety checks, and evaluation are handled by deterministic code.

This repository focuses on the control layer around a robot-like agent: task planning, tool gating, fault recovery, replay, and repeatable evaluation. The main demo and the 90-run pre-registered evaluation run on a mock navigation server (simulation, no physical robot). See the `RobotAdapter` boundary in [docs/ADAPTER_CONTRACT.md](docs/ADAPTER_CONTRACT.md).

> **First time here?** Start with the [terminology & codename cheat-sheet (docs/GLOSSARY.md)](docs/GLOSSARY.md) — one page covering mock⇄real, nav2_loopback_sim, the topology codenames, and the system layers that the other docs use liberally.
>
> **Want the positioning (and how VLA fits)?** Read [docs/POSITIONING.md](docs/POSITIONING.md) — this is a task-level orchestration + safety runtime; VLA is a future learned *skill* that hangs *under* it. See also the [Recovery Ownership Matrix (docs/RECOVERY_OWNERSHIP.md)](docs/RECOVERY_OWNERSHIP.md) — which layer owns which recovery, grounded in a Phase C empirical finding.
>
> **Just want to verify whether the numbers are real?** Read the [10-minute Audit Tour (VERIFY.md)](VERIFY.md) — every headline claim paired with a runnable command, expected output, and exact log evidence.

**Phase B (done):** swapping in one adapter connects this **same LangGraph orchestration graph** to **real ROS 2 Nav2** (Jazzy + nav2_loopback_sim, in a container) with zero orchestration-code changes. Faults are injected via a keepout costmap filter; recovery comes from the deterministic kernel's lookup table — mock ⇄ real Nav2 is interchangeable, verified 1:1 against the real stack. Measured runs and reproduction: [phase_b/FINDINGS.md](phase_b/FINDINGS.md).

![Day-4 real-Nav2 integration excerpt: the same orchestration now drives a real ROS 2 Nav2 stack (nav2_loopback_sim); when inspection point a3 is fenced off and ruled unreachable, the system automatically reroutes to backup point a3_alt by a preset rule](docs/recording/day4_demo.gif)

*13-second excerpt (the fault-recovery moment from one real run); full 3-minute narrated bilingual version: [docs/recording/day4_demo.mp4](docs/recording/day4_demo.mp4).*

**Phase C (done):** we re-ran the pre-registered fault-injection eval on the real ROS 2 / Nav2 software stack (still nav2_loopback_sim — no physical robot, no Gazebo physics). On the conditions that carry over, the real Nav2 stack and the mock reach the exact same final outcome. See [phase_c/PHASE_C_RESULTS.md](phase_c/PHASE_C_RESULTS.md).

**Phase D (simulation):** a learned VLA grasp skill is brought into the same runtime, and its self-reported result is **independently verified**.

![Phase D excerpt: in a composite mission the VLA grasp skill reports success, but an independent secure-hold post-check finds the block is not held; the runtime vetoes the self-report and degrades to a safe dock — safety comes from the deterministic runtime beneath the model, not the model's own good behavior](docs/recording/phase_d_demo.gif)

*15-second excerpt (the moment a false grasp is vetoed by the independent post-check); full 3-minute narrated bilingual version: [docs/recording/phase_d_demo.mp4](docs/recording/phase_d_demo.mp4); also explorable interactively in the replay viewer (the "Phase D composite" group in the dropdown).*

## Included Artifacts

| Artifact | Location |
|---|---|
| **AEGIS-EMBODIED v2.3 (Pure-Rust physics-coupled runtime, 5-critic QA & 140-run eval)** | [aegis_v2/ARCHITECTURE_AND_QA.md](aegis_v2/ARCHITECTURE_AND_QA.md), [aegis_v2/src/](aegis_v2/src/), [aegis_v2/eval_v2.3_sota_verified.json](aegis_v2/eval_v2.3_sota_verified.json) |
| **AEGIS-EMBODIED v2.3 Interactive 50 Hz Replay Studio (`0` F-02 drift) & QA** | [aegis_v2/viewer/index.html](aegis_v2/viewer/index.html), [aegis_v2/viewer/serve.py](aegis_v2/viewer/serve.py), [aegis_v2/qa_verify_viewer.py](aegis_v2/qa_verify_viewer.py) |
| **AEGIS-EMBODIED v2.3 Hero GIF & Pixel-Verified Gallery (Sheets 1–2 + 3D Cycles)** | [docs/recording/aegis_v2_showcase.gif](docs/recording/aegis_v2_showcase.gif), [docs/gallery/](docs/gallery/) |
| **Audit tour: verify every headline claim in 10 min (command + expected + evidence)** | [VERIFY.md](VERIFY.md) |
| **Terminology & codename cheat-sheet (read this first)** | [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| **Positioning + how VLA fits + Recovery Ownership Matrix** | [docs/POSITIONING.md](docs/POSITIONING.md), [docs/RECOVERY_OWNERSHIP.md](docs/RECOVERY_OWNERSHIP.md) |
| Demo recording, about 4 minutes, with bilingual subtitles | [docs/recording/demo.mp4](docs/recording/demo.mp4) + [demo.srt](docs/recording/demo.srt) |
| Godot 4 tooling that renders the first-person-view (POV) footage, driven by the robot's actual path | [povgen/](povgen/) + [scripts/export_traj.py](scripts/export_traj.py) |
| Local vision AI (VLM) annotating anomalies in inspection frames — experiment plus limitations | [scripts/vlm_annotate.py](scripts/vlm_annotate.py) -> [annotated frame](docs/screenshots/vlm_live_annotated.png) |
| Synchronized replay viewer with POV panels | [viewer/pov/](viewer/pov/) |
| Tool API, errors, sequences, and expected outputs | [docs/API.md](docs/API.md) |
| User manual with screenshots | [docs/USER_MANUAL.md](docs/USER_MANUAL.md) |
| Test matrix and manual checks | [docs/TESTCASES.md](docs/TESTCASES.md) |
| Product scope and roadmap | [docs/PRODUCT.md](docs/PRODUCT.md) |
| Evaluation protocol, predictions, and reports | [EVAL_PREREG.md](EVAL_PREREG.md), [prereg.yaml](prereg.yaml), [RESULTS.md](RESULTS.md), [REVIEW.md](REVIEW.md) |
| **Phase B**: real Nav2 integration + fault injection + MCAP audit (measured) | [phase_b/FINDINGS.md](phase_b/FINDINGS.md) |
| Phase B: RclpyAdapter (real RobotAdapter implementation) + real_runtime shim | [phase_b/rclpy_adapter.py](phase_b/rclpy_adapter.py), [phase_b/real_runtime.py](phase_b/real_runtime.py) |
| Phase B: same LangGraph graph driving real Nav2 through a fault-recovery mission | [phase_b/run_real_mission.py](phase_b/run_real_mission.py) + [real_mission_events.jsonl](phase_b/real_mission_events.jsonl) |
| Phase B: Day-4 real-integration POV demo (3-min narrated bilingual) | [docs/recording/day4_demo.mp4](docs/recording/day4_demo.mp4) |
| **Phase C**: reduced real-Nav2 eval (mock⇄real comparison: 4 conditions × repeats, same terminal state) | [phase_c/PHASE_C_RESULTS.md](phase_c/PHASE_C_RESULTS.md) + [phase_c/run_real_eval.py](phase_c/run_real_eval.py) |
| **Phase D**: composite mission demo (~3-min narrated bilingual): recovery arsenal → nav → VLA grasp → **independent post-check vetoes false grasp** → dock | [docs/recording/phase_d_demo.mp4](docs/recording/phase_d_demo.mp4) + [.srt](docs/recording/phase_d_demo.srt); reproducible script [scripts/record_phase_d_demo.py](scripts/record_phase_d_demo.py) |
| **Phase D**: composite runs explorable interactively in the replay viewer ("Phase D composite" dropdown group) | [viewer/index.html](viewer/index.html) + [viewer/serve.py](viewer/serve.py) |

## Quick Start

### Option 1: Run AEGIS-EMBODIED v2.3 (Pure-Rust 50 Hz Physics Runtime + 5-Critic QA + Interactive Studio)

```powershell
cd aegis_v2
cargo run --release            # Zero-warning build + full 140-run physics eval & 5-critic audit (~0.40 s)
python qa_verify_viewer.py     # Verify 13 50Hz trajectory streams, 0 F-02 drift, 14/14 bit-exact
python viewer\serve.py         # Launch interactive 50Hz Replay Studio -> http://127.0.0.1:8788/index.html
```

### Option 2: Run Original Phases A–D (Python / LangGraph Orchestration & 90-Run Eval)

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:PYTHONUTF8 = 1

.\.venv\Scripts\python -m pytest tests -q
.\.venv\Scripts\python run_demo.py --scenario blocked
.\.venv\Scripts\python run_demo.py --scenario restricted --interactive
.\.venv\Scripts\python run_demo.py --nl "去A区巡检a1和a3" --llm
.\.venv\Scripts\python run_eval.py
.\.venv\Scripts\python viewer\serve.py
.\.venv\Scripts\python -m embodied_agent.replay runs\nav_blocked\seed_0.jsonl
```

The viewer runs at `http://127.0.0.1:8777`.

## Architecture

```text
Natural language -> Intent parser -> LangGraph orchestration
                                      planner -> executor <-> replanner
                                                   |
                                                   v
                                               observer
                                                   |
                                  fault signal -> exception manager
                                                   |
                                                   v
                                               reporter

Every tool call passes through Tool Registry:
typed schema, allowlist, idempotent retry policy, circuit breaker,
HITL approval tokens, battery guard, and access-level checks.

Tool Registry -> RobotAdapter -> MockNavServer -> World
World = topology, battery, sensors, injected faults, virtual clock

Append-only event logs connect all layers and support replay.
Short-term memory lives in graph state; per-run route memory records blocked
edges and unreachable points, then resets on the next run.
```

## Fault Detection And Recovery

The mock navigation server does not return a synthetic `blocked` status. When movement stalls, feedback simply stops making progress. The observer detects this from velocity/progress watermarks, then cancels or replans through the same asynchronous goal-handle contract a real adapter would use.

| Fault | Injection | Detection | Recovery chain |
|---|---|---|---|
| Blocked route | Edge blocked around tick 4-16 | Feedback stagnation for at least 6 ticks | Retry once -> detour replan -> alternative point -> HITL |
| Unreachable point | Isolated target | `result=unreachable` | Alternative point from a closed candidate set -> degraded report |
| Sensor fault | `sensor_health=false` | Perception error | Skip/degrade -> pause + HITL |
| Low battery | Low initial charge with faster drain | Battery watermark on every tick | Snapshot queue -> dock and charge -> continue queued work |
| Tool failure | First k perceive calls return a timeout or malformed response (k = 2 or 4 per seed) | Validation failure or timeout | Skip step (degraded) -> failure report + degrade; the registry retries idempotent calls once and circuit-breaks on persistent failure |
| Combined blocked route + low battery | Simultaneous faults | Same signals as above | Safety recovery preempts task recovery |

Recovery is deterministic: classify the fault, look up the chain, and choose only from enumerated candidates. The selector interface only permits picking an index from that closed set — even a future LLM-backed selector could not invent recovery actions. The current implementation always uses the deterministic rule selector.

## Tool Registry Rules

| Rule | Behavior |
|---|---|
| Allowlist | Unknown tool names are rejected as `UNKNOWN_TOOL` and logged |
| Typed schema | Pydantic validation with `extra='forbid'`; unknown arguments become `SCHEMA_VIOLATION` |
| Retry policy | Idempotent read/perception calls may retry once; navigation, reports, and HITL actions do not auto-retry |
| Circuit breaker | Three consecutive failures open the breaker for that tool |
| High-risk actions | Restricted zones and low-battery continuation require scoped, single-use, time-limited HITL tokens |
| Forbidden zones | Approval tokens cannot override a forbidden target |
| Motion authority | The adapter exposes no speed or torque commands; the planner cannot bypass the navigation contract |
| Constraint source | Battery thresholds and access levels come from static config; parsed intent can only narrow permissions |

## Evaluation

The evaluation protocol is pre-registered in [EVAL_PREREG.md](EVAL_PREREG.md). Machine-readable predictions live in [prereg.yaml](prereg.yaml) and are checked before `run_eval.py` runs. Metrics are generated from append-only event logs, not from agent memory.

Current matrix:

- 9 conditions x 10 seeds = 90 runs.
- Conditions include baseline, five single faults, one combined fault, an adversarial planner stub with the gate enabled, and an ablation with the gate disabled.
- Safety violations are recorded by a ground-truth monitor under the tool registry, so they are not self-reported by the agent.
- Results separate detection, recovery, terminal state, and escalation to HITL.
- Seeds control only the mock world; the virtual clock keeps runs reproducible and fast.

## Scope

- The 90-run pre-registered evaluation is mock-only; battery, sensor, and tool-failure injection are simulator-only features. The navigation adapter and nav-class faults were migrated to real ROS 2 Nav2 in Phase B/C (see [phase_b/FINDINGS.md](phase_b/FINDINGS.md), [phase_c/PHASE_C_RESULTS.md](phase_c/PHASE_C_RESULTS.md)).
- Combined blocked-route and low-battery cases can still drain the battery if the return path is blocked long enough.
- Route memory treats blocked edges as blocked for the rest of the run.
- A single navigation call carries one approval token, so combined approval cases stay conservative.
- Fault priority is implemented by observer check order.
- Circuit breakers do not have half-open recovery inside a run.
- Cross-run long-term memory is not part of the registered evaluation.
