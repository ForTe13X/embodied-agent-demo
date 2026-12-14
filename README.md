<div align="center">

# AEGIS-EMBODIED

**具身智能体的确定性安全内核与 50 Hz 物理运行时**  
<sub>LLM 与 VLA 仅提出意图；编译期不可绕过的 Rust 安全盾与确定性内核全权负责物理安全、恢复与真值审计。</sub>

<p>
  <a href="#评测与失败飞轮">评测矩阵</a> ·
  <a href="#递归演进与架构跃升">演进与跃升</a> ·
  <a href="#50-hz-物理遥测">物理遥测</a> ·
  <a href="#系统架构">系统架构</a> ·
  <a href="#3d-数字孪生">3D 孪生</a> ·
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
  <img src="docs/recording/aegis_v2_showcase.gif" alt="AEGIS-EMBODIED v2.3 50 Hz 实测数据驱动演示：双区物理回放、连续扫描胶囊 AVSEC 围栏 vs 关盾对照、五维递归审计演进" width="900" />
  <br />
  <sub>13.8 秒纯 Rust 50 Hz 实测数据驱动演示（<code>0.83 MB</code>）· 交互式回放控制台：<code>python aegis_v2/viewer/serve.py</code></sub>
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

---

## 递归演进与架构跃升

经历 4 轮多评审红队递归硬化（`v2.0 → v2.3`，每轮快照留档于 `aegis_v2/eval_v2.*.json`），4-Critic 均分从 `6.53` 提升至 `9.96`（含 1:1 视觉质检 5-Critic 总分 **`9.89 / 10`**），所有核心安全与性能维度较初版 Python 运动学原型实现数量级跃升。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/evolution-perf-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/evolution-perf-light.svg" />
    <img src="docs/charts/evolution-perf-dark.svg" alt="v2.0 至 v2.3 递归多评审演进曲线与 Python v1 至 Rust v2.3 核心指标对比" width="960" />
  </picture>
</p>

| 工程维度 | 原版 `v1`（Python / 运动学） | `AEGIS v2.3`（`aegis_v2/` 纯 Rust） | 实测变化 |
| :--- | :--- | :--- | :--- |
| **安全盾与碰撞约束** | 运行时 Token + 静态包围盒 | 私有 `SafeCommand` 编译期封死 + 4-Pass 联合 CBF + 矢量坡度补偿 + ISO 15066 SSM | **`0/130` 门禁违规 · `+722.8 mm` 净距** |
| **途经地理围栏（`F-01`）** | 最近路标标签（`12.3%` 漏报） | 连续扫描胶囊（Swept-Capsule）AABB 检测 | **`0.0%` 漏报 / 误报（`10/10` Full）** |
| **接触力学与活时钟** | 运动学阈值代理 · 抓握时钟冻结 | 库仑摩擦打滑（`μ=0.14`）+ 易碎限幅（`17.8 < 21 N`）+ **50 Hz 活时钟抢占快充** | **`30/30` 假抓取否决 · `10/10` 续行** |
| **复合故障生存率** | `3/10`（`30%`）耗尽死亡 | 滞回预测型 Bingo-Fuel 规划（`9 Full + 1 SafeAbort`） | **`0/10`（`0%`）死亡** |
| **规模吞吐与确定性** | `1,364 ms/tick`（500 NPC） | **`0.069 ms/tick`** · **`2.04 µs/step`** · `14/14` FNV-1a 位精确 | **`~19,800×` 提速 · `0` F-02 漂移** |

---

## 50 Hz 物理遥测

以下轨迹与电量曲线直接读取自 Rust 导出的 50 Hz 真值快照（[`aegis_v2/viewer/trajectories.json`](aegis_v2/viewer/trajectories.json)）：左侧为 `28 × 18 m` 便利店 + `12°` 钢桁架坡道（DSM `FoS = 31.68`）+ 樟宜 A3 登机口双区轨迹对比；右侧为持续 50 Hz 耗电下的 Bingo-Fuel 快充抢占与续行曲线。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/telemetry-twin-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/telemetry-twin-light.svg" />
    <img src="docs/charts/telemetry-twin-dark.svg" alt="50 Hz 双区实测轨迹图与活时钟 Bingo-Fuel 电量恢复曲线" width="960" />
  </picture>
</p>

---

## 系统架构

策略层与底层执行器严格解耦：同一控制契约既驱动纯 Rust 50 Hz 物理孪生，也无缝对接真实 ROS 2 Nav2（`RclpyAdapter`）与 Python/VLA 仿真基线；后置物理校验完全独立于技能自报结果。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/architecture-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/architecture-light.svg" />
    <img src="docs/charts/architecture-dark.svg" alt="AEGIS-EMBODIED 四阶段确定性安全控制架构" width="960" />
  </picture>
</p>

---

## 3D 数字孪生

由 Rust 真实 50 Hz 轨迹位姿在 Blender 5.3 Cycles（AgX + OIDN）下渲染的关键场景：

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

---

## 快速开始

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
| **AEGIS v2.3 架构、5-Critic 账本与源码** | [ARCHITECTURE_AND_QA.md](aegis_v2/ARCHITECTURE_AND_QA.md) · [aegis_v2/src/](aegis_v2/src/) · [eval_v2.3_sota_verified.json](aegis_v2/eval_v2.3_sota_verified.json) |
| **10 分钟审计导览与术语速查** | [VERIFY.md](VERIFY.md) · [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| **项目定位、适配契约与恢复职责矩阵** | [docs/POSITIONING.md](docs/POSITIONING.md) · [docs/ADAPTER_CONTRACT.md](docs/ADAPTER_CONTRACT.md) · [docs/RECOVERY_OWNERSHIP.md](docs/RECOVERY_OWNERSHIP.md) |
| **Phase A–D 预注册协议与评测结果** | [EVAL_PREREG.md](EVAL_PREREG.md) · [prereg.yaml](prereg.yaml) · [RESULTS.md](RESULTS.md) · [REVIEW.md](REVIEW.md) |
| **API、测试矩阵与用户手册** | [docs/API.md](docs/API.md) · [docs/TESTCASES.md](docs/TESTCASES.md) · [docs/USER_MANUAL.md](docs/USER_MANUAL.md) · [docs/PRODUCT.md](docs/PRODUCT.md) |
| **图表生成与视觉证明资产** | [generate_readme_charts.py](aegis_v2/scripts/generate_readme_charts.py) · [docs/charts/](docs/charts/) · [docs/gallery/](docs/gallery/) |

</details>

---

<sub>MIT License © 2026 ForTe13X · <a href="LICENSE">LICENSE</a></sub>
