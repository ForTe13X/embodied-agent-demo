<div align="center">

# AEGIS-EMBODIED

**具身智能体的确定性安全内核、50 Hz 物理运行时与 4K 多语言活体数字孪生**  
<sub>LLM 与 VLA 仅提出意图；编译期不可绕过的 Rust 安全盾与确定性内核全权负责物理安全、生物力学防穿模、恢复与真值审计。</sub>

<p>
  <a href="#aegis-v32-cinema-frontier">v3.2 4K 电影级孪生</a> ·
  <a href="#评测与失败飞轮">评测矩阵</a> ·
  <a href="#递归演进与架构跃升">演进与跃升</a> ·
  <a href="#50-hz-物理遥测">物理遥测</a> ·
  <a href="#系统架构">系统架构</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="VERIFY.md">10 分钟审计</a> ·
  <strong><a href="README_EN.md">English</a></strong>
</p>

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/kpi-strip-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/kpi-strip-light.svg" />
    <img src="docs/charts/kpi-strip-dark.svg" alt="核心实测指标：0/130 门禁违规、0.069 ms/tick 500 并发吞吐、9.89/10 五维评审总分、100% 假抓取否决" width="960" />
  </picture>
</p>

<p align="center">
  <img src="docs/recording/aegis_v3_showcase.gif" alt="AEGIS-EMBODIED v3.2 CINEMA-FRONTIER 24 秒一镜到底长镜头演示：Konbini 货盘绕行与行人礼让、6-DOF 17.8 N 陶瓷罐抓取、12° DSM 钢桁架坡道攀爬与樟宜 A3 AVSEC 扫描胶囊急停" width="900" />
  <br />
  <sub><strong>AEGIS-EMBODIED v3.2 — CINEMA-FRONTIER</strong>：24.0 秒一镜到底全物理 3D 长镜头预览（<code>9.29 MB</code> · <code>0/576</code> 跳切）· 完整 <code>1080p @ 24 fps</code> + <code>48 kHz</code> 空间立体声版见 <a href="docs/recording/aegis_v3_long_duree_24s.mp4"><code>aegis_v3_long_duree_24s.mp4</code></a>（<code>22.75 MB</code>）</sub>
</p>

---

## AEGIS v3.2 — CINEMA-FRONTIER

在 100% 保留 `aegis_v2/`（纯 Rust 140-Run 预注册物理评测与交互式回放台）及原版 Phases A–D 的前提下，新增 **[`aegis_v3/`](aegis_v3/ARCHITECTURE_AND_QA.md)** —— **零外部贴图的 4 语言高保真具身数字孪生与原生 `4K UHD` 计算光追引擎**（Rust `edition = 2024` + GCC 16.2 Fortran 2018 + 同像 `AEGIS-LISP` + `wgpu` WGSL + Python 空间立体声管线），历经 **6 大红队评审 3 轮诚实递归改进**（`v3.0 → v3.1 → v3.2`，综合均分 **`8.23 → 8.73 → 9.85 / 10`**）：

- **50 Hz 闭环物理控制与零违规安全盾**：`1,200` 步全仿真耗时 **`21.97 ms`（`18.3 µs/tick`，实时速度 `1,093×`）**；`AVSEC_STERILE` 扫描胶囊 **`0` 违规（精准余量 `+0.360 m`）**，ISO/TS 15066 动态行人最小净距 **`0.946 m >= 0.70 m`**，易碎陶瓷罐力控 **`17.8 N < 21.0 N`**，物理可达球硬限幅 6-DOF 机械臂，DSM 4 跨钢桁架 `FoS = 31.68`（挠度 `0.71 mm`）。
- **12 名 17 骨零穿模生物力学活体人形（`14,412` 次位姿全检）**：三摇杆余弦定律双腿 IK、精准贴地 **`+2.00 mm`**（`0` 穿地 / `0` 悬空）、Codman 2:1 肩胛节律、实时 3 胶囊手臂防穿模（**`0` 穿模**，肘屈下限 **`11.3° >= 10°`**）、货盘/柜台障碍避让与 **`319` 次精确足跟触地声学事件**。
- **GCC 16.2 Fortran 2018 实时 GI/PBR + 同像 Lisp 沙箱**：5 弹跳辐射度（`2.48 ms`，双精度一致性 `1.00e-15`）+ `630 × 6` 三维环境光立方体（`3.84 ms`）+ `6 × 512²` 无缝 PBR/Sobel 图集（`71.12 ms`，`0` 告警）；`cinema_long_take.lisp` 通过 **`8/8` 对抗沙箱测试**；显式索引静态 BVH（`448` 建筑与 `190` 在架 SKU、`178` 钢桁架/棕榈结构件）**`0/256` 射线偏差**。
- **原生 `4K UHD` 光追与 24 秒一镜到底长镜头**：`wgpu` 计算光追（AMD Radeon 8060S DX12，`0%` RTX 4090 干扰）原生 `3840×2160`（`4× RGSS`）仅 **`1.59–2.07 s/帧`**，`1080p`（`2× RGSS`）**`171.0 ms/帧`**；`576` 帧连续长镜头 `ffmpeg` 校验 **`0 / 576` 跳切**，并合成 `48 kHz` 空间立体声（`RMS -25.65 dBFS`，`Peak -8.27 dBFS`，`0` 削波）。

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_01_konbini.png"><img src="docs/gallery/aegis_v3_still_01_konbini.png" alt="Zone A Konbini 货盘倾倒绕行与行人礼让" width="100%" /></a><br />
      <sub><strong>01 · Zone A Konbini</strong> · 货盘倾倒 CBF 绕行 + ISO 15066 行人礼让（190 在架 SKU）</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_02_tactile_macro.png"><img src="docs/gallery/aegis_v3_still_02_tactile_macro.png" alt="6-DOF 机械臂微距力控抓取易碎陶瓷罐" width="100%" /></a><br />
      <sub><strong>02 · 6-DOF 微距力控</strong> · 17.8 N &lt; 21.0 N 易碎釉面陶瓷罐零损抓取</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_03_ramp_dsm.png"><img src="docs/gallery/aegis_v3_still_03_ramp_dsm.png" alt="12° 日光 DSM 钢桁架雨棚坡道攀爬" width="100%" /></a><br />
      <sub><strong>03 · 12° 日光雨棚坡道</strong> · 0.85 g sin 12° 重力前馈 · DSM 钢桁架 FoS = 31.68</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_04_changi_avsec.png"><img src="docs/gallery/aegis_v3_still_04_changi_avsec.png" alt="樟宜 A3 登机口 AVSEC_STERILE 连续扫描胶囊急停" width="100%" /></a><br />
      <sub><strong>04 · 樟宜 A3 登机口</strong> · AVSEC_STERILE 扫描胶囊精准急停（+0.360 m · 水磨石倒影）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_05_biomech_macro.png"><img src="docs/gallery/aegis_v3_still_05_biomech_macro.png" alt="1:1 生物力学人形微距" width="100%" /></a><br />
      <sub><strong>05 · 生物力学 1:1 微距</strong> · 3-Rocker 步态 · +2.00 mm 贴地触地 · 0 穿模</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v3_still_06_overview.png"><img src="docs/gallery/aegis_v3_still_06_overview.png" alt="双区活体数字孪生架构总览" width="100%" /></a><br />
      <sub><strong>06 · 双区架构总览</strong> · 4 跨 DSM 斜桁架实景投影 + 12 活体生物力学角色</sub>
    </td>
  </tr>
</table>

<p align="center">
  <a href="docs/gallery/aegis_v3_sheet_02_long_duree_12frames.png"><img src="docs/gallery/aegis_v3_sheet_02_long_duree_12frames.png" alt="AEGIS v3.2 24 秒一镜到底长镜头 12 帧连贯性时间轴" width="960" /></a>
  <br />
  <sub>24.0 秒一镜到底 12 关键帧连贯性图谱（<code>0/576</code> 跳切）· <a href="docs/gallery/aegis_v3_sheet_01_4k_hero_gallery.png">4K 全景校样图 Sheet 01</a> · <a href="docs/gallery/aegis_v3_sheet_03_6critic_recursive_qa.png">6-Critic 递归质检与 8060S Roofline Sheet 03</a></sub>
</p>

---

## 评测与失败飞轮

`aegis_v2/` 以 **3,296 行零外部依赖纯 Rust（2024 edition，`-D warnings = 0`）** 实现了全物理耦合具身运行时，在 **`374 ms`** 内完成 **14 条件 × 10 种子（140 Runs）** 50 Hz 预注册评测。所有指标均由底层不可篡改物理日志计算；关盾消融对照（条件 14）立即暴露 **`220` 次真实物理违规**，提供因果级安全证明。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/eval-matrix-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/eval-matrix-light.svg" />
    <img src="docs/charts/eval-matrix-dark.svg" alt="140-Run 预注册 50 Hz 物理评测矩阵与自动化失败数据飞轮" width="960" />
  </picture>
</p>

<p align="center">
  <img src="docs/recording/aegis_v2_showcase.gif" alt="AEGIS-EMBODIED v2.3 50 Hz 实测数据驱动演示：双区物理回放、连续扫描胶囊 AVSEC 围栏 vs 关盾对照、五维递归审计演进" width="900" />
  <br />
  <sub>AEGIS v2.3 13.8 秒纯 Rust 50 Hz 实测数据驱动演示（<code>0.83 MB</code>）· 交互式回放控制台：<code>python aegis_v2/viewer/serve.py</code></sub>
</p>

---

## 递归演进与架构跃升

经历 4 轮多评审红队递归硬化（`v2.0 → v2.3`，5-Critic 总分 **`9.89 / 10`**）及 `v3.0 → v3.2` 6-Critic 4K 生物力学与长镜头升级（均分 **`9.85 / 10`**），核心安全、真实感与性能维度实现跨越式跃升。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/evolution-perf-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/evolution-perf-light.svg" />
    <img src="docs/charts/evolution-perf-dark.svg" alt="v2.0 至 v2.3 递归多评审演进曲线与 Python v1 至 Rust v2.3 核心指标对比" width="960" />
  </picture>
</p>

| 工程维度 | 原版 `v1`（Python / 运动学） | `AEGIS v2.3`（`aegis_v2/` 纯 Rust） | `AEGIS v3.2`（`aegis_v3/` 4K 多语言） |
| :--- | :--- | :--- | :--- |
| **安全盾与碰撞约束** | 运行时 Token + 静态包围盒 | 私有 `SafeCommand` + 4-Pass CBF + SSM（`+722.8 mm`） | **50 Hz 全物理闭环（`18.3 µs/tick`）· SSM `0.946 m` · AVSEC `+0.360 m`（`0` 违规）** |
| **途经地理围栏（`F-01`）** | 最近路标标签（`12.3%` 漏报） | 连续扫描胶囊（Swept-Capsule）AABB 检测 | **3D 脉冲激光幕墙 + 连续扫描胶囊硬围栏（`0` 漏报 / 误报）** |
| **接触力学与角色真实感** | 运动学阈值 · 无生物力学人形 | 库仑滑移 + 17.8 N 限幅 + 活时钟抢占快充 | **物理限幅 6-DOF 臂 + 12 名 17 骨零穿模人形（`+2.00 mm` 触地 / `0` 穿模）** |
| **渲染与多语言 PCG** | 2D 回放 / 外部录屏脚本 | 离线 Blender Cycles 静帧 + 2D 回放台 | **Rust + Fortran 2018（5B GI + `6×512²` PBR）+ Lisp（`8/8`）+ 原生 4K 光追（`1.59–2.07 s`）** |
| **规模吞吐与长镜头** | `1,364 ms/tick`（500 NPC） | **`0.069 ms/tick`** · `14/14` 位精确 · `0` F-02 漂移 | **24.0 s 一镜到底 MP4（`0/576` 跳切）+ `48 kHz` 空间立体声（`319` 脚步）** |

---

## 50 Hz 物理遥测

以下轨迹与电量曲线直接读取自 Rust 导出的 50 Hz 真值快照（[`aegis_v2/viewer/trajectories.json`](aegis_v2/viewer/trajectories.json)）：左侧为 `28 × 18 m` 便利店 + `12°` 钢桁架坡道（DSM `FoS = 31.68`）+ 樟宜 A3 登机口双区轨迹对比；右侧为持续 50 Hz 耗电下的 Bingo-Fuel 快充抢占与续行曲线。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/telemetry-twin-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/telemetry-twin-light.svg" />
    <img src="docs/charts/telemetry-twin-dark.svg" alt="50 Hz 双区真实物理轨迹与活时钟 Bingo-Fuel 电量抢占恢复曲线" width="960" />
  </picture>
</p>

---

## 系统架构

策略层被隔离在不可绕过的确定性边界之外：同一套任务编排契约同时覆盖 `aegis_v3/` 4K 活体数字孪生、`aegis_v2/` 纯 Rust 50 Hz 物理内核、真实 ROS 2 Nav2（`RclpyAdapter`）与 Python/VLA 基线，独立物理后置校验绝不信任技能自报。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/architecture-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/architecture-light.svg" />
    <img src="docs/charts/architecture-dark.svg" alt="AEGIS-EMBODIED 四段式确定性安全控制架构" width="960" />
  </picture>
</p>

---

## 快速开始

### AEGIS v3.2 — CINEMA-FRONTIER（4 语言 4K 光追 + Fortran 2018 GI/PBR + 24s 长镜头）

```powershell
cd aegis_v3
cargo build --release                                        # 编译 Fortran 2018 GI/PBR 动态库与 Rust 引擎（零告警）
.\target\release\aegis-embodied-v3 --bench --tag local --out eval_local.json
.\target\release\aegis-embodied-v3 --render-stills stills_4k # 渲染 6 张原生 3840x2160 (4x RGSS) 剧照
.\target\release\aegis-embodied-v3 --render-long-take long_take --res 1920x1080 --spp 2
python audio_synth_v3.py --dir long_take                     # 合成 48 kHz 物理同步空间立体声音轨
```

### AEGIS v2.3（纯 Rust 50 Hz 物理引擎 + 5-Critic 审计 + 回放控制台）

```powershell
cd aegis_v2
cargo run --release            # 零告警编译并完成 140-run 全物理评测与 5-Critic 审计 (~0.4 s)
python qa_verify_viewer.py     # 校验 13 条 50 Hz 轨迹、0 F-02 漂移、14/14 位精确
python viewer\serve.py         # 启动 50 Hz 交互式回放控制台 -> http://127.0.0.1:8788/index.html
```

### 原版 Phases A–D（Python / LangGraph / ROS 2 Nav2 / VLA 基线）

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:PYTHONUTF8 = 1
.\.venv\Scripts\python -m pytest tests phase_d -q   # 74 + 56 测试全绿
.\.venv\Scripts\python run_eval.py                  # 90-run 预注册评测 (31/31 命中，逐字节可复现)
.\.venv\Scripts\python viewer\serve.py              # 启动 Phase A–D 回放面板 -> http://127.0.0.1:8777
```

---

<details>
<summary><strong>AEGIS v2.3 Blender Cycles 3D 数字孪生四视角（历史里程碑）</strong></summary>

<br />

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v2_panel_a_isometric.png"><img src="docs/gallery/aegis_v2_panel_a_isometric.png" alt="双区数字孪生鸟瞰" width="100%" /></a><br />
      <sub><strong>双区鸟瞰</strong> · Konbini + 12° DSM 钢桁架坡道 + 樟宜 A3</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v2_panel_b_spill_pov.png"><img src="docs/gallery/aegis_v2_panel_b_spill_pov.png" alt="货盘倾倒动态绕行与行人礼让" width="100%" /></a><br />
      <sub><strong>第一人称视角</strong> · 货盘倾倒绕行 + ISO 15066 行人礼让（+722.8 mm）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v2_panel_c_avsec_pov.png"><img src="docs/gallery/aegis_v2_panel_c_avsec_pov.png" alt="樟宜 A3 扫描胶囊 AVSEC 围栏" width="100%" /></a><br />
      <sub><strong>樟宜 A3 围栏</strong> · 连续扫描胶囊 ICAO Annex 17 隔离防护</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/gallery/aegis_v2_panel_d_macro_grasp.png"><img src="docs/gallery/aegis_v2_panel_d_macro_grasp.png" alt="微距力控抓取易碎陶瓷罐" width="100%" /></a><br />
      <sub><strong>微距力控抓取</strong> · 17.8 N &lt; 21.0 N 易碎零损抬升与独立核验</sub>
    </td>
  </tr>
</table>

</details>

<details>
<summary><strong>原版 Phases A–D 审计基线与历史演示（90-Run 31/31 · ROS 2 Nav2 · VLA 假抓取否决）</strong></summary>

<br />

- **Phase A（Mock 预注册基线）**：9 条件 × 10 种子 = 90 Runs，[`prereg.yaml`](prereg.yaml) 早于 [`RESULTS.md`](RESULTS.md) 提交，**`31/31` 预测全命中**，关门禁对照立现 50 次违规；4 分钟配音演示见 [demo.mp4](docs/recording/demo.mp4)（[节选 GIF](docs/recording/demo.gif)）。
- **Phase B / C（真实 ROS 2 Nav2 集成）**：通过 [`RclpyAdapter`](phase_b/rclpy_adapter.py) 将同一 LangGraph 编排图零改动接入 ROS 2 Jazzy + `nav2_loopback_sim`，keepout 注入故障并输出 MCAP 审计，可移植条件达成 **mock ⇄ real 同终态**（见 [phase_b/FINDINGS.md](phase_b/FINDINGS.md) · [phase_c/PHASE_C_RESULTS.md](phase_c/PHASE_C_RESULTS.md) · [day4_demo.mp4](docs/recording/day4_demo.mp4)）。
- **Phase D（VLA 技能接入与独立后置校验）**：在复合任务中将 learned VLA 抓取纳入同一运行时，独立稳握校验否决技能自报的假成功并安全归坞；日志经 [`mine_failures.py`](mine_failures.py) 挖掘沉淀至 [`flywheel/SUMMARY.md`](flywheel/SUMMARY.md)（仅挖掘、不训练，见 [phase_d_demo.mp4](docs/recording/phase_d_demo.mp4)）。
- **10 分钟逐条审计**：按 [`VERIFY.md`](VERIFY.md) 可用单条命令逐项复现并核对每一项声明与诚实边界。

</details>

<details>
<summary><strong>文档与目录索引</strong></summary>

<br />

| 模块 / 文档 | 入口 |
| :--- | :--- |
| **AEGIS v3.2 4K 电影级架构、6-Critic 审计与源码** | [ARCHITECTURE_AND_QA.md](aegis_v3/ARCHITECTURE_AND_QA.md) · [aegis_v3/src/](aegis_v3/src/) · [aegis_pcg_gi.f90](aegis_v3/fortran/aegis_pcg_gi.f90) · [eval_v3.2_sota_final.json](aegis_v3/eval_v3.2_sota_final.json) |
| **AEGIS v3.2 24 秒长镜头 MP4、GIF 与 4K 校样图** | [aegis_v3_long_duree_24s.mp4](docs/recording/aegis_v3_long_duree_24s.mp4) · [aegis_v3_showcase.gif](docs/recording/aegis_v3_showcase.gif) · [Sheet 01](docs/gallery/aegis_v3_sheet_01_4k_hero_gallery.png) · [Sheet 03](docs/gallery/aegis_v3_sheet_03_6critic_recursive_qa.png) |
| **AEGIS v2.3 架构、5-Critic 账本与源码** | [ARCHITECTURE_AND_QA.md](aegis_v2/ARCHITECTURE_AND_QA.md) · [aegis_v2/src/](aegis_v2/src/) · [eval_v2.3_sota_verified.json](aegis_v2/eval_v2.3_sota_verified.json) |
| **10 分钟审计导览与术语表** | [VERIFY.md](VERIFY.md) · [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| **项目定位、适配契约与恢复矩阵** | [docs/POSITIONING.md](docs/POSITIONING.md) · [docs/ADAPTER_CONTRACT.md](docs/ADAPTER_CONTRACT.md) · [docs/RECOVERY_OWNERSHIP.md](docs/RECOVERY_OWNERSHIP.md) |
| **Phase A–D 预注册与结果** | [EVAL_PREREG.md](EVAL_PREREG.md) · [prereg.yaml](prereg.yaml) · [RESULTS.md](RESULTS.md) · [REVIEW.md](REVIEW.md) |
| **API、测试矩阵与用户手册** | [docs/API.md](docs/API.md) · [docs/TESTCASES.md](docs/TESTCASES.md) · [docs/USER_MANUAL.md](docs/USER_MANUAL.md) · [docs/PRODUCT.md](docs/PRODUCT.md) |
| **图表生成与视觉证据** | [generate_readme_charts.py](aegis_v2/scripts/generate_readme_charts.py) · [docs/charts/](docs/charts/) · [docs/gallery/](docs/gallery/) |

</details>

---

<sub>MIT License © 2026 ForTe13X · <a href="LICENSE">LICENSE</a></sub>
