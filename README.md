<div align="center">

# AEGIS-EMBODIED

**Deterministic Safety Kernel, 50 Hz Physics Runtime & 4K Polyglot Living Digital Twin for Embodied Agents**  
<sub>LLMs and VLAs propose intent; a compile-time unbypassable Rust safety shield and deterministic runtime enforce physical safety, zero-clip biomechanics, recovery, and ground-truth auditing.</sub>

<p>
  <a href="#aegis-v32--cinema-frontier">v3.2 4K Cinema Twin</a> ·
  <a href="#evaluation--flywheel">Evaluation</a> ·
  <a href="#hardening--architectural-leap">Hardening</a> ·
  <a href="#50-hz-physics-telemetry">Telemetry</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="VERIFY.md">10-Min Audit</a> ·
  <strong><a href="README_ZH.md">中文</a></strong>
</p>

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/kpi-strip-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/kpi-strip-light.svg" />
    <img src="docs/charts/kpi-strip-dark.svg" alt="Headline measured KPIs: 0/130 gated violations, 0.069 ms/tick at 500 agents, 9.89/10 5-critic composite, 100% false-grasp veto" width="960" />
  </picture>
</p>

<p align="center">
  <img src="docs/recording/aegis_v3_showcase.gif" alt="AEGIS-EMBODIED v3.2 CINEMA-FRONTIER unbroken 24s Plan-Séquence: Konbini pallet spill detour and pedestrian yield, 6-DOF 17.8 N fragile ceramic grasp, 12° DSM steel canopy ramp climb, and Changi Gate A3 AVSEC swept-capsule halt" width="900" />
  <br />
  <sub><strong>AEGIS-EMBODIED v3.2 — CINEMA-FRONTIER</strong>: Unbroken 24.0 s physics-coupled 3D Plan-Séquence preview (<code>9.29 MB</code> · <code>0/576</code> cuts) · Full <code>1080p @ 24 fps</code> + <code>48 kHz</code> spatial stereo MP4: <a href="docs/recording/aegis_v3_long_duree_24s.mp4"><code>aegis_v3_long_duree_24s.mp4</code></a> (<code>22.75 MB</code>)</sub>
</p>

---

## AEGIS v3.2 — CINEMA-FRONTIER

While preserving 100% of `aegis_v2/` (pure-Rust 140-run pre-registered physics suite & replay studio) and original Phases A–D, **[`aegis_v3/`](aegis_v3/ARCHITECTURE_AND_QA.md)** introduces a **4-language, zero-external-texture, native `4K UHD` living digital twin** (Rust `edition = 2024` + GCC 16.2 Fortran 2018 + homoiconic `AEGIS-LISP` + `wgpu` WGSL + Python spatial stereo pipeline), hardened across **3 honest recursive 6-critic rounds** (`v3.0 → v3.1 → v3.2`, mean score **`8.23 → 8.73 → 9.85 / 10`**):

- **50 Hz Closed-Loop Robotics & Unbypassable Safety Shield:** `1,200` ticks run in **`21.97 ms` (`18.3 µs/tick`, `1,093×` real-time)** with **`0` `AVSEC_STERILE` violations (`+0.360 m` swept-capsule stop)**, ISO/TS 15066 moving-pedestrian clearance **`0.946 m >= 0.70 m`**, fragile ceramic crush clamp **`17.8 N < 21.0 N`** (`0` fractures), physically reach-clamped 6-DOF arm IK, and 4-bay DSM steel canopy truss `FoS = 31.68` (`0.71 mm` deflection).
- **12 Living 17-Bone Zero-Clip Biomechanical Humanoids (`14,412` Poses Audited):** 3-rocker cosine-law leg IK, grounded **`+2.00 mm`** sole clearance (`0` floor penetration), Codman 2:1 scapular lift, live 3-capsule iterative arm anti-clip (**`0` arm clips**, **`11.3° >= 10°`** min elbow flexion), static pallet/counter obstacle repulsion, and **`319` exact heel-strike acoustic triggers**.
- **GCC 16.2 Fortran 2018 Live GI/PBR + Homoiconic Lisp Sandbox:** 5-bounce radiosity (`2.48 ms`, parity `1.00e-15`) + `630 × 6` 3D Ambient Cubes (`3.84 ms`) + `6 × 512²` seamless PBR/Sobel atlases (`71.12 ms`, `-Wall -Wextra -Werror` 0 warnings); `cinema_long_take.lisp` passes **`8/8` adversarial sandbox probes**; explicit-index static BVH (`448` boxes / `190` stocked SKUs, `178` truss/rail/palm struts) passes **`0/256` ray exactness mismatches**.
- **Native `4K UHD` Compute Raytracer & Unbroken `24 s` Plan-Séquence:** `wgpu` raytracer (AMD Radeon 8060S DX12, `0%` RTX 4090 load) renders native `3840×2160` (`4× RGSS`) stills in **`1.59–2.07 s`** and `1080p` (`2× RGSS`) in **`171.0 ms`**; `576` continuous frames verified **`0 / 576` `ffmpeg` scene cuts**, muxed with `48 kHz` spatial stereo audio (`RMS -25.65 dBFS`, `Peak -8.27 dBFS`, `0` clipping).

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_01_konbini.png"><img src="docs/gallery/aegis_v3_still_01_konbini.png" alt="Zone A Konbini pallet spill detour and pedestrian SSM yield" width="100%" /></a><br />
      <sub><strong>01 · Zone A Konbini</strong> · Spill Pallet CBF Detour + ISO 15066 Yield (190 Stocked SKUs)</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_02_tactile_macro.png"><img src="docs/gallery/aegis_v3_still_02_tactile_macro.png" alt="6-DOF tactile macro grasp on fragile glazed ceramic jar" width="100%" /></a><br />
      <sub><strong>02 · 6-DOF Tactile Macro</strong> · 17.8 N &lt; 21.0 N Glazed Ceramic Grasp (0 Fractures)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_03_ramp_dsm.png"><img src="docs/gallery/aegis_v3_still_03_ramp_dsm.png" alt="12-degree sunlit DSM steel canopy ramp climb with puddles" width="100%" /></a><br />
      <sub><strong>03 · 12° DSM Canopy Ramp</strong> · 0.85 g sin 12° Feedforward · Steel Truss FoS = 31.68</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_04_changi_avsec.png"><img src="docs/gallery/aegis_v3_still_04_changi_avsec.png" alt="Changi Gate A3 AVSEC_STERILE swept-capsule halt" width="100%" /></a><br />
      <sub><strong>04 · Changi Gate A3</strong> · AVSEC_STERILE Swept-Capsule Halt (+0.360 m · Mirror Terrazzo)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_05_biomech_macro.png"><img src="docs/gallery/aegis_v3_still_05_biomech_macro.png" alt="1:1 humanoid biomechanics close-up" width="100%" /></a><br />
      <sub><strong>05 · Biomechanics 1:1</strong> · 3-Rocker Leg IK · +2.00 mm Grounded Sole · 0 Arm Clips</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_06_overview.png"><img src="docs/gallery/aegis_v3_still_06_overview.png" alt="Dual-zone living digital twin architectural overview" width="100%" /></a><br />
      <sub><strong>06 · Dual-Zone Overview</strong> · 4-Bay DSM Steel Truss Shadows + 12 Living Humanoids</sub>
    </td>
  </tr>
</table>

<p align="center">
  <a href="docs/gallery/aegis_v3_sheet_02_long_duree_12frames.png"><img src="docs/gallery/aegis_v3_sheet_02_long_duree_12frames.png" alt="AEGIS v3.2 unbroken 24.0s long-durée 12-keyframe continuity strip" width="960" /></a>
  <br />
  <sub>Unbroken 24.0 s 12-keyframe continuity strip (<code>0/576</code> cuts) · <a href="docs/gallery/aegis_v3_sheet_01_4k_hero_gallery.png">4K Hero Proof Sheet 01</a> · <a href="docs/gallery/aegis_v3_sheet_03_6critic_recursive_qa.png">6-Critic QA &amp; 8060S Roofline Sheet 03</a></sub>
</p>

---

## Evaluation & Flywheel

`aegis_v2/` implements a zero-dependency **3,296 LOC pure-Rust (`edition = 2024`, `-D warnings = 0`)** physics-coupled embodied runtime, executing **14 conditions × 10 seeds (140 runs)** at `50 Hz` in **`374 ms`**. Every metric is mined directly from tamper-proof physical logs; toggling shields off (Condition 14) immediately exposes **`220` real physical violations**, providing a causal safety proof.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/eval-matrix-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/eval-matrix-light.svg" />
    <img src="docs/charts/eval-matrix-dark.svg" alt="140-Run pre-registered 50 Hz physics evaluation matrix and ground-truth failure data flywheel" width="960" />
  </picture>
</p>

<p align="center">
  <img src="docs/recording/aegis_v2_showcase.gif" alt="AEGIS-EMBODIED v2.3 50 Hz telemetry-driven showcase: dual-zone replay, continuous swept-capsule AVSEC guard vs. ablation off, and 5-critic recursive progression" width="900" />
  <br />
  <sub>AEGIS v2.3 13.8-second pure-Rust <code>50 Hz</code> telemetry showcase (<code>0.83 MB</code>) · Interactive studio: <code>python aegis_v2/viewer/serve.py</code></sub>
</p>

---

## Hardening & Architectural Leap

Across 4 adversarial multi-critic rounds (`v2.0 → v2.3`, **`9.89 / 10`** 5-critic composite) and 3 additional 6-critic rounds (`v3.0 → v3.2`, **`9.85 / 10`** mean including `1:1` `4K` visual QA & long-durée continuity), the stack evolved from a kinematic Python prototype into a 4K living digital twin.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/evolution-perf-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/evolution-perf-light.svg" />
    <img src="docs/charts/evolution-perf-dark.svg" alt="Recursive multi-critic hardening trajectory (v2.0 to v2.3) and Python v1 to Pure-Rust v2.3 leap" width="960" />
  </picture>
</p>

| Dimension | Legacy `v1` (Python / Kinematic) | `AEGIS v2.3` (`aegis_v2/` Pure Rust) | `AEGIS v3.2` (`aegis_v3/` 4K Polyglot) |
| :--- | :--- | :--- | :--- |
| **Safety Shield** | Runtime token + static box clamp | Private `SafeCommand` + 4-Pass CBF + SSM (`+722.8 mm`) | **`50 Hz` closed-loop (`18.3 µs/tick`) · SSM `0.946 m` · AVSEC `+0.360 m` (`0` viols)** |
| **Transit Geofence (`F-01`)** | Nearest-waypoint label (`12.3%` FN) | Continuous swept-capsule AABB intersection | **3D volumetric laser curtain + continuous swept-capsule hard stop (`0` FN/FP)** |
| **Manipulation & Actors** | Kinematic proxy · no humanoids | Coulomb slip + `17.8 N` cap + live-clock preempt | **Reach-clamped 6-DOF arm + 12 zero-clip 17-bone humanoids (`+2.00 mm` sole / `0` clips)** |
| **Polyglot PCG & Visuals** | 2D viewer / offline scripts | Offline Blender Cycles stills + 2D studio | **Rust + Fortran 2018 (5B GI + `6×512²` PBR) + Lisp (`8/8`) + native `4K` (`1.59–2.07 s`)** |
| **Throughput & Continuity** | `1,364 ms/tick` (500 NPCs) | **`0.069 ms/tick`** · `14/14` bit-exact · `0` drift | **Unbroken `24.0 s` MP4 (`0/576` cuts) + `48 kHz` spatial stereo (`319` footsteps)** |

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

Policy layers are isolated behind an unbypassable deterministic boundary. The same orchestration contract drives the `aegis_v3/` 4K living twin, the pure-Rust `aegis_v2/` `50 Hz` physics kernel, real ROS 2 Nav2 (`RclpyAdapter`), and the Python/VLA baseline; independent physics post-checks never trust skill self-reports.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/architecture-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/architecture-light.svg" />
    <img src="docs/charts/architecture-dark.svg" alt="AEGIS-EMBODIED four-stage deterministic safety control plane architecture" width="960" />
  </picture>
</p>

---

## Quick Start

### AEGIS v3.2 — CINEMA-FRONTIER (4-Language 4K Raytracer + Fortran 2018 GI/PBR + 24s Plan-Séquence)

```powershell
cd aegis_v3
cargo build --release                                        # Compiles Fortran 2018 GI/PBR library + Rust engine (0 warnings)
.\target\release\aegis-embodied-v3 --bench --tag local --out eval_local.json
.\target\release\aegis-embodied-v3 --render-stills stills_4k # Renders 6 native 3840x2160 (4x RGSS) hero stills
.\target\release\aegis-embodied-v3 --render-long-take long_take --res 1920x1080 --spp 2
python audio_synth_v3.py --dir long_take                     # Synthesizes 48 kHz synchronized spatial stereo WAV
```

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
<summary><strong>AEGIS v2.3 Blender Cycles 3D Digital Twin (Previous Milestone)</strong></summary>

<br />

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

</details>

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
| **AEGIS v3.2 4K Cinema Architecture, 6-Critic QA & Source** | [ARCHITECTURE_AND_QA.md](aegis_v3/ARCHITECTURE_AND_QA.md) · [aegis_v3/src/](aegis_v3/src/) · [aegis_pcg_gi.f90](aegis_v3/fortran/aegis_pcg_gi.f90) · [eval_v3.2_sota_final.json](aegis_v3/eval_v3.2_sota_final.json) |
| **AEGIS v3.2 24s Plan-Séquence MP4, GIF & 4K Proof Sheets** | [aegis_v3_long_duree_24s.mp4](docs/recording/aegis_v3_long_duree_24s.mp4) · [aegis_v3_showcase.gif](docs/recording/aegis_v3_showcase.gif) · [Sheet 01](docs/gallery/aegis_v3_sheet_01_4k_hero_gallery.png) · [Sheet 03](docs/gallery/aegis_v3_sheet_03_6critic_recursive_qa.png) |
| **AEGIS v2.3 Architecture, 5-Critic Ledger & Source** | [ARCHITECTURE_AND_QA.md](aegis_v2/ARCHITECTURE_AND_QA.md) · [aegis_v2/src/](aegis_v2/src/) · [eval_v2.3_sota_verified.json](aegis_v2/eval_v2.3_sota_verified.json) |
| **10-Min Audit Tour & Glossary** | [VERIFY.md](VERIFY.md) · [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| **Positioning, Adapter Contract & Recovery Matrix** | [docs/POSITIONING.md](docs/POSITIONING.md) · [docs/ADAPTER_CONTRACT.md](docs/ADAPTER_CONTRACT.md) · [docs/RECOVERY_OWNERSHIP.md](docs/RECOVERY_OWNERSHIP.md) |
| **Phase A–D Pre-Registration & Results** | [EVAL_PREREG.md](EVAL_PREREG.md) · [prereg.yaml](prereg.yaml) · [RESULTS.md](RESULTS.md) · [REVIEW.md](REVIEW.md) |
| **API, Test Matrix & User Manual** | [docs/API.md](docs/API.md) · [docs/TESTCASES.md](docs/TESTCASES.md) · [docs/USER_MANUAL.md](docs/USER_MANUAL.md) · [docs/PRODUCT.md](docs/PRODUCT.md) |
| **Chart Generator & Visual Proofs** | [generate_readme_charts.py](aegis_v2/scripts/generate_readme_charts.py) · [docs/charts/](docs/charts/) · [docs/gallery/](docs/gallery/) |

</details>

---

<sub>MIT License © 2026 ForTe13X · <a href="LICENSE">LICENSE</a></sub>
