<div align="center">

# AEGIS-EMBODIED

**Deterministic Safety Kernel & 50 Hz Physics Runtime for Embodied Agents**  
<sub>LLMs and VLAs only propose intent; a compile-time unbypassable Rust safety shield and deterministic kernel own physical safety, recovery, and ground-truth auditing.</sub>

<p>
  <a href="#evaluation--failure-flywheel">Evaluation</a> ·
  <a href="#hardening--architectural-leap">Evolution</a> ·
  <a href="#50-hz-physics-telemetry">Telemetry</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#3d-digital-twin">3D Twin</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="VERIFY.md">10-Min Audit</a> ·
  <strong><a href="README.md">中文</a></strong>
</p>

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/kpi-strip-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/kpi-strip-light.svg" />
    <img src="docs/charts/kpi-strip-dark.svg" alt="Headline metrics: 0/130 gated violations, 0.069 ms/tick 500-agent fleet throughput, 9.89/10 5-critic composite, 100% false-grasp veto" width="960" />
  </picture>
</p>

<p align="center">
  <img src="docs/recording/aegis_v2_showcase.gif" alt="AEGIS-EMBODIED v2.3 real 50 Hz telemetry showcase: dual-zone physics replay, continuous swept-capsule AVSEC guard vs. shields-off ablation, 5-critic progression" width="900" />
  <br />
  <sub>13.8 s showcase driven directly by real Rust 50 Hz telemetry (<code>0.83 MB</code>) · Interactive Replay Studio: <code>python aegis_v2/viewer/serve.py</code></sub>
</p>

---

## Evaluation & Failure Flywheel

`aegis_v2/` implements a zero-dependency **pure-Rust (`3,296 LOC`, edition `2024`, `-D warnings = 0`)** physics-coupled embodied runtime that executes a **14-condition × 10-seed (`140`-run)** pre-registered `50 Hz` physics suite in **`374 ms`**. Every metric is computed strictly from ground-truth physics logs; toggling shields off (Condition 14) immediately surfaces **`220` physical violations** as a causal control.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/eval-matrix-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/eval-matrix-light.svg" />
    <img src="docs/charts/eval-matrix-dark.svg" alt="140-Run pre-registered 50 Hz physics evaluation matrix and ground-truth failure data flywheel" width="960" />
  </picture>
</p>

---

## Hardening & Architectural Leap

Across 4 adversarial multi-critic rounds (`v2.0 → v2.3`, each snapshot archived in `aegis_v2/eval_v2.*.json`), the automated 4-critic mean rose from `6.53` to `9.96` (**`9.89 / 10`** 5-critic composite including `1:1` visual QA), delivering order-of-magnitude safety and throughput gains over the original Python kinematic baseline.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/evolution-perf-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/evolution-perf-light.svg" />
    <img src="docs/charts/evolution-perf-dark.svg" alt="Recursive multi-critic hardening trajectory (v2.0 to v2.3) and Python v1 to Pure-Rust v2.3 leap" width="960" />
  </picture>
</p>

| Dimension | Legacy `v1` (Python / Kinematic) | `AEGIS v2.3` (`aegis_v2/` Pure Rust) | Verified Delta |
| :--- | :--- | :--- | :--- |
| **Safety Shield** | Runtime token + static box clamp | Private `SafeCommand` compile-time seal + 4-Pass Joint CBF + Vector Slope + ISO 15066 SSM | **`0/130` gated viols · `+722.8 mm` ped SSM** |
| **Transit Geofence (`F-01`)** | Nearest-waypoint label (`12.3%` FN) | Continuous swept-capsule AABB intersection | **`0.0%` FN / FP (`10/10` Full)** |
| **Contact Physics & Clock** | Kinematic proxy · frozen grasp clock | Coulomb slip (`μ=0.14`) + fragile cap (`17.8 < 21 N`) + **live `50 Hz` mid-grasp preemption** | **`30/30` false-grasp veto · `10/10` resume** |
| **Compound Survival** | `3/10` (`30%`) `battery_dead` deaths | Hysteresis Bingo-Fuel planner (`9 Full + 1 SafeAbort`) | **`0/10` (`0%`) deaths** |
| **Throughput & Determinism** | `1,364 ms/tick` (500 NPCs) | **`0.069 ms/tick`** · **`2.04 µs/step`** · `14/14` bit-exact FNV-1a | **`~19,800×` faster · `0` F-02 drift** |

---

## 50 Hz Physics Telemetry

Both plots are generated directly from Rust's exported `50 Hz` ground-truth telemetry ([`aegis_v2/viewer/trajectories.json`](aegis_v2/viewer/trajectories.json)): top-down paths across the `28 × 18 m` Konbini + `12°` DSM steel-truss ramp (`FoS = 31.68`) + Changi Gate A3 twin, alongside continuous live-clock Bingo-Fuel preemption and fast-charge recovery curves.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/telemetry-twin-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/telemetry-twin-light.svg" />
    <img src="docs/charts/telemetry-twin-dark.svg" alt="50 Hz dual-zone arena trajectories and live-clock Bingo-Fuel battery state-of-charge recovery curves" width="960" />
  </picture>
</p>

---

## Architecture

Policy layers are isolated behind an unbypassable deterministic boundary. The same orchestration contract drives the pure-Rust `50 Hz` physics twin, real ROS 2 Nav2 (`RclpyAdapter`), and the Python/VLA simulation baseline; independent physics post-checks never trust skill self-reports.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/architecture-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/architecture-light.svg" />
    <img src="docs/charts/architecture-dark.svg" alt="AEGIS-EMBODIED four-stage deterministic safety control plane architecture" width="960" />
  </picture>
</p>

---

## 3D Digital Twin

Key moments driven directly by exact Rust `50 Hz` poses and rendered in Blender 5.3 Cycles (`AgX + OIDN`):

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v2_panel_a_isometric.png"><img src="docs/gallery/aegis_v2_panel_a_isometric.png" alt="Dual-zone digital twin cutaway" width="100%" /></a><br />
      <sub><strong>Dual-Zone Cutaway</strong> · Konbini + 12° DSM Steel Truss + Changi Gate A3</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v2_panel_b_spill_pov.png"><img src="docs/gallery/aegis_v2_panel_b_spill_pov.png" alt="First-person pallet spill detour and pedestrian SSM yield" width="100%" /></a><br />
      <sub><strong>First-Person POV</strong> · Dynamic Spill Detour + ISO 15066 Yield (+722.8 mm)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v2_panel_c_avsec_pov.png"><img src="docs/gallery/aegis_v2_panel_c_avsec_pov.png" alt="Changi Gate A3 continuous swept-capsule AVSEC guard" width="100%" /></a><br />
      <sub><strong>Changi Gate A3</strong> · Continuous Swept-Capsule ICAO Annex 17 Guard</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v2_panel_d_macro_grasp.png"><img src="docs/gallery/aegis_v2_panel_d_macro_grasp.png" alt="Macro tactile grasp force cap on fragile pottery jar" width="100%" /></a><br />
      <sub><strong>Macro Tactile Grasp</strong> · 17.8 N &lt; 21.0 N Fragile Lift &amp; Independent Check</sub>
    </td>
  </tr>
</table>

---

## Quick Start

### AEGIS v2.3 (Pure-Rust 50 Hz Physics Runtime + 5-Critic QA + Replay Studio)

```powershell
cd aegis_v2
cargo run --release            # Zero-warning build + full 140-run physics eval & 5-critic audit (~0.4 s)
python qa_verify_viewer.py     # Verify 13 50 Hz trajectory streams, 0 F-02 drift, 14/14 bit-exact
python viewer\serve.py         # Launch interactive 50 Hz Replay Studio -> http://127.0.0.1:8788/index.html
```

### Original Phases A–D (Python / LangGraph / ROS 2 Nav2 / VLA Baseline)

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:PYTHONUTF8 = 1
.\.venv\Scripts\python -m pytest tests phase_d -q   # 74 + 56 tests passing
.\.venv\Scripts\python run_eval.py                  # 90-run pre-registered eval (31/31 hits, byte-identical)
.\.venv\Scripts\python viewer\serve.py              # Launch Phase A–D replay viewer -> http://127.0.0.1:8777
```

---

<details>
<summary><strong>Original Phases A–D Audit Baseline &amp; Recordings (90-Run 31/31 · ROS 2 Nav2 · VLA False-Grasp Veto)</strong></summary>

<br />

- **Phase A (Mock Pre-Registered Baseline):** 9 conditions × 10 seeds = 90 runs; [`prereg.yaml`](prereg.yaml) committed strictly before [`RESULTS.md`](RESULTS.md), hitting **`31/31` predictions** with `50` violations surfaced under gate-off ablation. Full 4-min narrated video: [demo.mp4](docs/recording/demo.mp4) ([excerpt GIF](docs/recording/demo.gif)).
- **Phase B / C (Real ROS 2 Nav2 Integration):** Swapping in [`RclpyAdapter`](phase_b/rclpy_adapter.py) connects the exact same LangGraph orchestration to real ROS 2 Jazzy + `nav2_loopback_sim` with keepout fault injection and MCAP audit, achieving **mock ⇄ real terminal parity** across all portable conditions ([phase_b/FINDINGS.md](phase_b/FINDINGS.md) · [phase_c/PHASE_C_RESULTS.md](phase_c/PHASE_C_RESULTS.md) · [day4_demo.mp4](docs/recording/day4_demo.mp4)).
- **Phase D (VLA Skill + Independent Post-Check):** Brings a learned VLA grasp skill under the deterministic runtime where an independent secure-hold verifier vetoes false-success self-reports and triggers safe docking; logs are mined into [`flywheel/SUMMARY.md`](flywheel/SUMMARY.md) via [`mine_failures.py`](mine_failures.py) (mining only, no training; see [phase_d_demo.mp4](docs/recording/phase_d_demo.mp4)).
- **10-Minute Audit Tour:** [`VERIFY.md`](VERIFY.md) pairs every headline claim and scope boundary with a runnable verification command and exact log evidence.

</details>

<details>
<summary><strong>Documentation &amp; Repository Index</strong></summary>

<br />

| Area | Entry Points |
| :--- | :--- |
| **AEGIS v2.3 Architecture, 5-Critic Ledger & Source** | [ARCHITECTURE_AND_QA.md](aegis_v2/ARCHITECTURE_AND_QA.md) · [aegis_v2/src/](aegis_v2/src/) · [eval_v2.3_sota_verified.json](aegis_v2/eval_v2.3_sota_verified.json) |
| **10-Min Audit Tour & Glossary** | [VERIFY.md](VERIFY.md) · [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| **Positioning, Adapter Contract & Recovery Matrix** | [docs/POSITIONING.md](docs/POSITIONING.md) · [docs/ADAPTER_CONTRACT.md](docs/ADAPTER_CONTRACT.md) · [docs/RECOVERY_OWNERSHIP.md](docs/RECOVERY_OWNERSHIP.md) |
| **Phase A–D Pre-Registration & Results** | [EVAL_PREREG.md](EVAL_PREREG.md) · [prereg.yaml](prereg.yaml) · [RESULTS.md](RESULTS.md) · [REVIEW.md](REVIEW.md) |
| **API, Test Matrix & User Manual** | [docs/API.md](docs/API.md) · [docs/TESTCASES.md](docs/TESTCASES.md) · [docs/USER_MANUAL.md](docs/USER_MANUAL.md) · [docs/PRODUCT.md](docs/PRODUCT.md) |
| **Chart Generator & Visual Proofs** | [generate_readme_charts.py](aegis_v2/scripts/generate_readme_charts.py) · [docs/charts/](docs/charts/) · [docs/gallery/](docs/gallery/) |

</details>

---

<sub>MIT License © 2026 ForTe13X · <a href="LICENSE">LICENSE</a></sub>
