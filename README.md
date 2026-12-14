# Embodied Agent Task Planner & AEGIS-EMBODIED v3.2 — CINEMA-FRONTIER

[English](README_EN.md) | [AEGIS v3.2 4K 电影级架构与 6-Critic 递归审计](aegis_v3/ARCHITECTURE_AND_QA.md) | [AEGIS v2.3 纯 Rust 物理架构](aegis_v2/ARCHITECTURE_AND_QA.md) | [10 分钟审计导览 VERIFY.md](VERIFY.md)

![AEGIS-EMBODIED v3.2 CINEMA-FRONTIER 主视觉演示：24 秒一镜到底长镜头（Plan-Séquence）全物理仿真 —— Konbini 货盘倾倒 CBF 绕行 + ISO/TS 15066 行人礼让 -> 6-DOF 机械臂 17.8 N 易碎陶瓷罐力控抓取 -> 12° 日光 DSM 钢桁架雨棚坡道攀爬 -> 樟宜机场 A3 登机口 AVSEC_STERILE 连续扫描胶囊急停（+0.360 m 余量，0 违规）](docs/recording/aegis_v3_showcase.gif)

*24.0 秒一镜到底全物理 3D 实时渲染主视觉精选（`9.29 MB`）；完整 `1920×1080 @ 24 fps`（`576` 连续帧、`0` 跳切）+ `48 kHz` 物理同步空间立体声配音版见 [**`docs/recording/aegis_v3_long_duree_24s.mp4`**](docs/recording/aegis_v3_long_duree_24s.mp4)（`22.75 MB`）。*

---

## 核心亮点 (Highlights — `AEGIS-EMBODIED v3.2 — CINEMA-FRONTIER` 4K 多语言具身跃升)

在 100% 完整保留 `aegis_v2/`（纯 Rust 140-Run 预注册评测与交互式回放台）及原版 Phase A–D（Python / LangGraph / ROS 2 Nav2）全部代码与审计证据的基础上，新增 **`aegis_v3/`** —— **零外部贴图依赖的 4 语言高保真具身数字孪生与原生 `4K UHD` 光追渲染引擎**，历经 **6 大红队评审（机器人安全/控制、生物力学真实感、多语言 PCG 与硬件隔离、实时性能、1:1 4K 视觉质检、24s 长镜头连贯性与音频）** 3 轮诚实递归改进（`v3.0 → v3.1 → v3.2`，诚实综合均分 **`8.23 → 8.73 → 9.85 / 10`**）：

- **真实 `50 Hz` 机器人物理安全控制面（Rust `edition = 2024`，`-D warnings = 0`）**：编译期不可绕过 `SafeCommand` + 4-Pass 联合有效集 CBF + `12°` 坡道矢量重力前馈（`0.85 g sin 12° = 1.733 m/s²`）+ **ISO/TS 15066 动态行人 SSM**（最小净距 **`0.946 m >= 0.70 m`**）+ **连续扫描胶囊 `AVSEC_STERILE` 激光围栏**（**`0` 违规**，精准驻停 **`+0.360 m`**）+ 易碎陶瓷罐力控限幅（**`17.8 N < 21.0 N`**，`0` 破碎）+ 物理可达球硬限幅 6-DOF 机械臂 + DSM 4 跨钢桁架认证（`FoS = 31.68`，挠度 `0.71 mm`）。`1,200` 步全仿真耗时 **`21.97 ms`（`18.3 µs/tick`，实时速度 `1,093×`）**。
- **12 名零穿模生物力学活体人形（`14,412` 次位姿全程审计）**：`50 Hz` 实时解算三摇杆余弦定律双腿 IK、鞋履步幅/鞋跟倾角建模、贴地鞋底保护（**`+2.00 mm`** 精准触地，`0` 穿地/`0` 悬空）、骨盆双频上下起伏与胸腰反向偏航、Codman 2:1 肩胛节律、实时 3 胶囊手臂防穿模解算（**`0` 手臂穿模**，肘屈下限 **`11.3° >= 10°`**）、动态障碍物避让与 **`319` 次精确足跟触地声学触发**。
- **GCC 16.2 Fortran 2018 实时 GI + `6×512²` 程序化微纹理 + 同像 Lisp 安全沙箱**：Fortran 2018 库（`-O3 -march=native -Wall -Wextra -Werror` 零告警）实时求解 5 弹跳辐射度（`N = 512` 面片 **`2.48 ms`**，双精度一致性误差 **`1.00e-15`**）、烘焙 **`630 × 6` 三维环境光立方体**（`3.84 ms`）并 6 线程并发合成 **`6 × 512 × 512` 无缝 PBR + Sobel 法线/AO 图集**（`71.12 ms`，`0` 外部贴图文件）；`cinema_long_take.lisp` 通过 **`8/8` 对抗注入沙箱测试**；静态世界（`448` 建筑/货架体、`190` 在架商品 SKU、`178` DSM 斜桁架/扶手/樟宜绿植棕榈）构建显式索引 GPU BVH（`255` 节点，**`0/256` 射线偏差**）。
- **原生 `4K UHD (3840×2160)` GPU 计算光追与双卡零干扰隔离**：`wgpu 24.0.5`（DX12/Vulkan/Metal，Windows 双卡下精准锁定 **AMD Radeon 8060S**，`0%` RTX 4090 干扰）实现确定性 `u32` PCG 哈希、解析式 `12°` 防滑混凝土坡道与雨水倒影水洼、Cook-Torrance GGX + Fortran Sobel 法线、三线性 5 弹跳 GI、柔光阴影、4 射线接触 AO、单弹跳镜面水磨石/金属/陶瓷反射、体积阳光束、动态脉冲琥珀色 `AVSEC_STERILE` 激光幕墙、薄透镜浅景深与 `4×` RGSS SSAA（**原生 4K 仅需 `1.59–2.07 s/帧`**，`1080p 2× RGSS` 仅 **`171.0 ms/帧`**）。
- **24.0 秒一镜到底长镜头（`576` 帧 @ `24 fps`）+ 物理同步空间立体声**：`168.87 s` 连续渲染全片，`ffmpeg` 场景切分校验 **`0 / 576` 跳切**；[`audio_synth_v3.py`](aegis_v3/audio_synth_v3.py) 按真实相机方位与木地板/混凝土坡道/樟宜水磨石材质合成 `48 kHz` 立体声脚步、速度耦合电机谐波、陶瓷抓握声与双区环境声场（`RMS -25.65 dBFS`，`Peak -8.27 dBFS`，`0` 削波）。

| 演进维度 | 原版 `v1` Demo (Python) | `AEGIS-EMBODIED v2.3` (`aegis_v2/`) | **`AEGIS-EMBODIED v3.2` (`aegis_v3/` CINEMA-FRONTIER)** |
| :--- | :--- | :--- | :--- |
| **物理控制与安全盾** | 运动学 + 运行时 Token | 编译期 `SafeCommand` + 4-Pass CBF + SSM (`+722.8 mm`) | **`50 Hz` 全物理闭环 (`18.3 µs/tick`) · SSM `0.946 m` · AVSEC `+0.360 m` (`0` 违规) · 17.8 N 物理限幅臂** |
| **场景与角色真实感** | 2D 网格 / 无生物力学人形 | Blender Cycles 离线静帧 + 2D 回放台 | **12 名 17 骨零穿模生物力学人形 (`+2.00 mm` 触地 / `0` 穿模) + `190` SKU 便利店 + `12°` DSM 钢桁架 + 樟宜 A3** |
| **资产与着色管线** | 静态脚本 / 外部资产 | 纯 Rust 物理 + 外部 Blender 脚本 | **4 语言零外部贴图：Rust + GCC 16.2 Fortran 2018 (5B GI + `6×512²` PBR/Sobel) + 同像 Lisp (`8/8` 沙箱) + WGSL 光追** |
| **画质、时长与声学** | 离散片段录屏 | `13.8 s` 遥测合成 GIF | **原生 `4K UHD` (`1.59–2.07 s` @ 8060S) + `24.0 s` 一镜到底 MP4 (`0/576` 跳切) + `48 kHz` 空间立体声 (`319` 脚步)** |

---

## 4K 电影级视觉画廊 (`AEGIS-EMBODIED v3.2` — 1:1 像素质检图集)

### 1. 原生 `4K UHD (3840×2160, 4× RGSS)` 六大核心场景与微距实拍合集

[![AEGIS-EMBODIED v3.2 原生 4K UHD 六大核心场景与 1:1 微距合集](docs/gallery/aegis_v3_sheet_01_4k_hero_gallery.png)](docs/gallery/aegis_v3_sheet_01_4k_hero_gallery.png)

| Konbini 货盘倾倒 CBF 绕行 + 行人礼让（`t = 2.6 s`） | 6-DOF 机械臂微距力控抓取易碎陶瓷罐（`17.8 N < 21 N`） |
| :---: | :---: |
| [![Konbini Spill Detour](docs/gallery/aegis_v3_still_01_konbini.png)](docs/gallery/aegis_v3_still_01_konbini.png) | [![6-DOF Tactile Ceramic Grasp](docs/gallery/aegis_v3_still_02_tactile_macro.png)](docs/gallery/aegis_v3_still_02_tactile_macro.png) |
| **`12°` 日光 DSM 钢桁架坡道攀爬 + 雨水倒影（`t = 14.5 s`）** | **樟宜 A3 登机口：`AVSEC_STERILE` 连续扫描胶囊急停（`+0.360 m`）** |
| [![12deg DSM Canopy Ramp](docs/gallery/aegis_v3_still_03_ramp_dsm.png)](docs/gallery/aegis_v3_still_03_ramp_dsm.png) | [![Changi Gate A3 AVSEC Finale](docs/gallery/aegis_v3_still_04_changi_avsec.png)](docs/gallery/aegis_v3_still_04_changi_avsec.png) |
| **生物力学人形 1:1 微距（`+2.00 mm` 触地 / `0` 穿模 / 水磨石倒影）** | **双区活体数字孪生架构总览（4 跨 DSM 钢桁架真实投影）** |
| [![Biomech Humanoid 1:1](docs/gallery/aegis_v3_still_05_biomech_macro.png)](docs/gallery/aegis_v3_still_05_biomech_macro.png) | [![Dual-Zone Overview](docs/gallery/aegis_v3_still_06_overview.png)](docs/gallery/aegis_v3_still_06_overview.png) |

### 2. 24.0 秒一镜到底长镜头 12 帧连贯性实证（`0 / 576` 跳切）

[![AEGIS-EMBODIED v3.2 24 秒一镜到底长镜头 12 帧连贯性时间轴](docs/gallery/aegis_v3_sheet_02_long_duree_12frames.png)](docs/gallery/aegis_v3_sheet_02_long_duree_12frames.png)

### 3. 六大红队评审递归演进（`v3.0 → v3.2`）、50 Hz 物理曲线、Fortran GI 与 8060S 性能 Roofline

[![AEGIS-EMBODIED v3.2 六大红队评审递归质检、生物力学收敛与 8060S 性能 Roofline](docs/gallery/aegis_v3_sheet_03_6critic_recursive_qa.png)](docs/gallery/aegis_v3_sheet_03_6critic_recursive_qa.png)

---

## 里程碑回顾：`AEGIS-EMBODIED v2.3`（纯 Rust 140-Run 预注册物理运行时）

![AEGIS-EMBODIED v2.3 主视觉演示：Act 1 实时 50Hz 双区物理回放（货盘倾倒动态绕行 + 12° 坡道低电量 Bingo-Fuel 抢占快充续行）；Act 2 连续扫描胶囊 AVSEC 围栏 vs 关盾对照（220 次高压区违规）；Act 3 五大红队评审递归进化（v2.0→v2.3）；Act 4 Blender Cycles 3D 数字孪生与力控抓取](docs/recording/aegis_v2_showcase.gif)

*13.8 秒纯 Rust 50 Hz 实测数据驱动演示（`0.83 MB`）；完整交互式 50 Hz 回放控制台见 [`aegis_v2/viewer/`](aegis_v2/viewer/index.html)（`python aegis_v2/viewer/serve.py`），历史 Phase A–D 演示录屏见下方。*

### 核心亮点 (`AEGIS-EMBODIED v2.3`)

在完整保留原 Phase A–D（Python / LangGraph / ROS 2 Nav2 / 90-run 预注册审计）全部代码与证据的前提下，新增 **`aegis_v2/`** —— 基于 **3,296 行零外部依赖纯 Rust（2024 edition，`-D warnings` 零告警）** 彻底重构的新一代物理耦合具身运行时，历经 **5 大红队评审（控制理论/安全、安全可靠性、具身领域标准、性能/确定性/规模、1:1 视觉质检）** 4 轮诚实递归改进（`v2.0 → v2.1 → v2.2 → v2.3` + 视觉精修，总分 **`6.53 → 9.89 / 10`**）：

- **编译期不可绕过安全盾（`SafeCommand`）**：`vx / vy / grip_force_n` 字段私有化封装在 `mod shield` 内，策略层不经安全盾连编译都无法通过；四轮联合有效集多约束 **速度感知 CBF** + 精确矢量坡度重力补偿（`0.85g · sin 12°` 下坡超调 **`0.0 mm`**）+ **ISO/TS 15066 动态行人 SSM**（迎面 `3.85 m/s` 相对速度最小净距 **`+722.8 mm`**）。
- **编译期物理与结构神谕（Compile Oracle）**：`3.8 µs` 内完成 OBVHS 零穿透检测、扫描胶囊路网边碰撞剔除、以及 4 跨钢结构雨棚桁架直接刚度法（DSM）力学认证（`FoS = 31.68`，最大挠度 `0.71 mm`，`0` 重叠，`0` 路网边碰撞，`certified = true`）。
- **14 条件 × 10 种子（140-Run）50 Hz 全物理预注册评测**：总耗时 **`~0.40 s`**（`2.84 ms/run`，`2.16 µs/tick`），**`0/130` 门禁违规**、**`0/130` 门禁致命失效**（上游复合故障 `30%` 电量耗尽 → **`0%`**，Live-Clock 抓握中途低电量抢占快充续行 `10/10` 达成），关闭安全盾的消融对照立即抓出 **`220` 次物理违规（`10/10`）**；**`14/14` 位精确可复现**；500 并发具身 Agent 吞吐 **`0.070–0.086 ms/tick`**（较原 Python/LangGraph 提速 **`~19,000×`**）。
- **真实接触力学与独立后置校验**：引入库仑摩擦打滑（湿瓶 `μ = 0.14`）与易碎品捏碎阈值（陶瓷罐 `21 N` 限幅至 `17.8 N`），独立物理后置校验 **`30/30`（`100%`）** 否决假抓取幻觉、`10/10` 零捏碎；单源 `normalized_outcome` 彻底根治 Viewer 终态漂移（`0` F-02 drift）。
- **自动化失败数据飞轮（140 Runs）**：仅从真值物理日志挖掘出 `PREVENTED = 25,723`、`CAUGHT = 30`、`RECOVERED = 69`、`DEGRADED = 51`、`UNSAFE = 10`（仅关盾消融对照组）。

| 核心维度 | 原版 `v1` Demo (Python / 运动学) | `AEGIS-EMBODIED v2.3` (`aegis_v2/` 纯 Rust) | 实测跃升 |
| :--- | :--- | :--- | :--- |
| **安全盾与运动约束** | 运行时 Token + 静态包围盒（动量下 `100%` 越界） | 编译期私有 `SafeCommand` + 4-Pass 联合 CBF + 矢量坡度补偿 + ISO-15066 行人 SSM | **`0/130` 门禁违规，迎面净距 `+722.8 mm`** |
| **途经地理围栏 (`F-01`)** | 最近路标 Voronoi 标签（`12.3%` 漏报） | 连续扫描胶囊（Swept-Capsule）AABB 检测 | **`0.0%` 漏报 / `0.0%` 误报 (`10/10` Full)** |
| **操作接触力学与时钟** | 运动学阈值代理 + 抓握期间世界时钟冻结 | 库仑摩擦打滑/捏碎力学 + **50 Hz 活时钟**抓握中低电抢占快充 | **`100%` 否决假抓取、`0%` 捏碎、`10/10` 中途续行** |
| **复合故障生存率** | `3/10` (`30%`) `battery_dead` 耗尽死亡 | 滞回预测型 Bingo-Fuel 能量规划（`9 Full + 1 SafeAbort`） | **`0/10` (`0%`) 死亡** |
| **500-NPC 规模吞吐** | `1,364 ms/tick` (`0.7 FPS`) | **`0.070–0.086 ms/tick`**（仅占 `60 FPS` 帧预算 `0.42%`） | **`~19,000×` 提速 · `14/14` 位精确** |

---

## 视觉画廊 (Gallery — 1:1 像素质检实测图集)

### 1. 五大红队评审递归演进图谱（`v2.0 → v2.3`）与 140-Run 预注册矩阵

[![AEGIS-EMBODIED v2.3 递归多评审演进、50Hz 轨迹、活时钟 Bingo-Fuel 曲线、14 条件矩阵与失败飞轮](docs/gallery/aegis_v2_sheet_01_recursive_qa.png)](docs/gallery/aegis_v2_sheet_01_recursive_qa.png)

### 2. Blender 5.3 Cycles 3D 数字孪生、第一人称视角（POV）与微距力控抓取

*完全由 Rust 导出的真实 50 Hz 位姿（`aegis_v2/viewer/trajectories.json`）在 Blender 5.3 Cycles（AgX + OIDN）下渲染。*

[![AEGIS-EMBODIED v2.3 3D Cycles 数字孪生与多视角合集](docs/gallery/aegis_v2_sheet_02_cycles_3d_pov.png)](docs/gallery/aegis_v2_sheet_02_cycles_3d_pov.png)

| 双区数字孪生鸟瞰（Konbini + `12°` DSM 钢桁架坡道 + 樟宜 A3 登机口） | 第一人称视角：货盘倾倒动态绕行 + ISO/TS 15066 行人礼让（`+722.8 mm`） |
| :---: | :---: |
| [![Dual-Zone Cutaway](docs/gallery/aegis_v2_panel_a_isometric.png)](docs/gallery/aegis_v2_panel_a_isometric.png) | [![Spill & Pedestrian SSM POV](docs/gallery/aegis_v2_panel_b_spill_pov.png)](docs/gallery/aegis_v2_panel_b_spill_pov.png) |
| **樟宜 A3 登机口：连续扫描胶囊 ICAO Annex 17 AVSEC 隔离围栏** | **微距力控抓取：`17.8 N < 21.0 N` 易碎陶瓷罐零损抬升与独立物理核验** |
| [![Changi AVSEC POV](docs/gallery/aegis_v2_panel_c_avsec_pov.png)](docs/gallery/aegis_v2_panel_c_avsec_pov.png) | [![Macro Tactile Grasp](docs/gallery/aegis_v2_panel_d_macro_grasp.png)](docs/gallery/aegis_v2_panel_d_macro_grasp.png) |

---

## 演进历程：原版 Phase A–D（Python / ROS 2 Nav2 / VLA 原型与审计基线）

![演示节选:指挥台三视角回放机器人绕开被堵路段、第一人称视角撞上箱堆、视觉AI锁定异常物、以及关掉安全防护做对照时系统红闪报出违规](docs/recording/demo.gif)

*16 秒节选;完整 4 分钟配音版见 [docs/recording/demo.mp4](docs/recording/demo.mp4)。*

一个具身机器人 Agent 编排层仿真 demo。大模型只负责意图解析；导航、恢复、安全检查和评测都由确定性代码处理。

这个仓库关注机器人式 agent 周围的控制层：任务规划、工具门禁、故障恢复、回放和可复现评测。主 demo 与 90 条预注册评测跑在 mock navigation server 上（仿真，无实机）。`RobotAdapter` 边界见 [docs/ADAPTER_CONTRACT.md](docs/ADAPTER_CONTRACT.md)。

> **第一次看这个仓库？** 先读 [术语与代号速查 docs/GLOSSARY.md](docs/GLOSSARY.md) —— 一页讲清 mock⇄real、nav2_loopback_sim、拓扑代号、系统分层等反复出现的名词，读别的文档时回来查即可。
>
> **想搞清这个项目的定位(以及和 VLA 的关系)?** 读 [docs/POSITIONING.md](docs/POSITIONING.md) —— 这是一个"任务级编排 + 安全运行时",VLA 是未来挂在它下面的一类 learned skill;附[恢复职责矩阵 docs/RECOVERY_OWNERSHIP.md](docs/RECOVERY_OWNERSHIP.md)(哪一层负责哪种恢复,由 Phase C 实测撞出)。
>
> **只想快速核对"数字是不是真的"?** 读 [审计导览 VERIFY.md](VERIFY.md) —— 十分钟逐条:每个头号声明配一条能自己跑的命令 + 预期结果 + 证据在哪(prereg 早于结果、90-run 逐字节可复现、安全来自确定性层的对照实验、独立后置校验否决假抓取……)。

**Phase B（已跑通）**：换一个 adapter，把这套**同一个 LangGraph 编排图**接到**真实 ROS 2 Nav2**（Jazzy + nav2_loopback_sim，容器内），编排代码一行未改。故障用 keepout 代价地图滤镜注入，恢复由确定性内核查表——mock ⇄ 真实 Nav2 可换，是在真机栈上核对通过的事实。全过程实测与复现见 [phase_b/FINDINGS.md](phase_b/FINDINGS.md)。

![Day-4 真机接入节选：同一套编排逻辑这次驱动真实机器人导航栈（ROS 2 Nav2）；巡检点 a3 被设了禁行区、判定去不了后，系统按预设规则自动改去备用点 a3_alt](docs/recording/day4_demo.gif)

*13 秒节选(一次真实任务里故障恢复的瞬间);完整 3 分钟中英配音版见 [docs/recording/day4_demo.mp4](docs/recording/day4_demo.mp4)。*

**Phase D（纯仿真）**:把一个 learned 的 VLA 抓取技能纳入同一个运行时,并**独立校验它的自报结果**。

![Phase D 节选:复合任务里 VLA 抓取技能自报「成功」,但独立的稳握后置校验判「没抓住」,运行时否决自报、降级归坞——安全不靠模型自觉,靠模型之下那层确定性运行时](docs/recording/phase_d_demo.gif)

*15 秒节选(Phase D「假抓取被独立后置校验否决」的瞬间);完整 3 分钟中英配音版见 [docs/recording/phase_d_demo.mp4](docs/recording/phase_d_demo.mp4);也可在回放 viewer 里交互查看(下拉框「Phase D 复合任务」)。*

## 包含内容

| 内容 | 位置 |
|---|---|
| **AEGIS-EMBODIED v3.2 CINEMA-FRONTIER（4 语言 4K 光追 + Fortran 2018 GI/PBR + 12 生物力学人形 + 6-Critic QA）** | [aegis_v3/ARCHITECTURE_AND_QA.md](aegis_v3/ARCHITECTURE_AND_QA.md), [aegis_v3/src/](aegis_v3/src/), [aegis_v3/fortran/aegis_pcg_gi.f90](aegis_v3/fortran/aegis_pcg_gi.f90), [aegis_v3/eval_v3.2_sota_final.json](aegis_v3/eval_v3.2_sota_final.json) |
| **AEGIS-EMBODIED v3.2 24 秒一镜到底长镜头 MP4（含 48 kHz 立体声）、演示 GIF 与 4K 质检画廊** | [docs/recording/aegis_v3_long_duree_24s.mp4](docs/recording/aegis_v3_long_duree_24s.mp4), [docs/recording/aegis_v3_showcase.gif](docs/recording/aegis_v3_showcase.gif), [docs/gallery/](docs/gallery/) |
| **AEGIS-EMBODIED v2.3（纯 Rust 物理耦合重构 + 5-Critic 递归审计 + 140-Run 预注册）** | [aegis_v2/ARCHITECTURE_AND_QA.md](aegis_v2/ARCHITECTURE_AND_QA.md), [aegis_v2/src/](aegis_v2/src/), [aegis_v2/eval_v2.3_sota_verified.json](aegis_v2/eval_v2.3_sota_verified.json) |
| **AEGIS-EMBODIED v2.3 交互式 50 Hz 回放控制台（`0` F-02 漂移）与 QA** | [aegis_v2/viewer/index.html](aegis_v2/viewer/index.html), [aegis_v2/viewer/serve.py](aegis_v2/viewer/serve.py), [aegis_v2/qa_verify_viewer.py](aegis_v2/qa_verify_viewer.py) |
| **AEGIS-EMBODIED v2.3 演示 GIF 与像素质检画廊（Sheet 1–2 + 3D Cycles 四视角）** | [docs/recording/aegis_v2_showcase.gif](docs/recording/aegis_v2_showcase.gif), [docs/gallery/](docs/gallery/) |
| **审计导览:10 分钟逐条核对每个声明(命令+预期+证据)** | [VERIFY.md](VERIFY.md) |
| **术语与代号速查(新读者先读)** | [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| **项目定位 + 与 VLA 的关系 + 恢复职责矩阵** | [docs/POSITIONING.md](docs/POSITIONING.md), [docs/RECOVERY_OWNERSHIP.md](docs/RECOVERY_OWNERSHIP.md) |
| 约 4 分钟演示录屏，含中英字幕 | [docs/recording/demo.mp4](docs/recording/demo.mp4) + [demo.srt](docs/recording/demo.srt) |
| Godot 4 做的第一人称(POV)画面渲染管线，由机器人实际走过的真实轨迹驱动 | [povgen/](povgen/) + [scripts/export_traj.py](scripts/export_traj.py) |
| 用本地视觉AI(VLM)给巡检画面标注异常的实验，以及它的局限记录 | [scripts/vlm_annotate.py](scripts/vlm_annotate.py) -> [标注帧](docs/screenshots/vlm_live_annotated.png) |
| 同步回放 viewer 与 POV 面板 | [viewer/pov/](viewer/pov/) |
| 工具 API、错误码、时序与预期输出 | [docs/API.md](docs/API.md) |
| 带截图的用户手册 | [docs/USER_MANUAL.md](docs/USER_MANUAL.md) |
| 测试矩阵与手动检查 | [docs/TESTCASES.md](docs/TESTCASES.md) |
| 产品范围与路线图 | [docs/PRODUCT.md](docs/PRODUCT.md) |
| 评测协议、预注册与结果 | [EVAL_PREREG.md](EVAL_PREREG.md), [prereg.yaml](prereg.yaml), [RESULTS.md](RESULTS.md), [REVIEW.md](REVIEW.md) |
| **Phase B**:真实 Nav2 集成 + 故障注入 + MCAP 审计(实测记录) | [phase_b/FINDINGS.md](phase_b/FINDINGS.md) |
| Phase B:RclpyAdapter(RobotAdapter 真实实现)+ real_runtime shim | [phase_b/rclpy_adapter.py](phase_b/rclpy_adapter.py), [phase_b/real_runtime.py](phase_b/real_runtime.py) |
| Phase B:同一 LangGraph 图驱动真实 Nav2 跑故障恢复任务 | [phase_b/run_real_mission.py](phase_b/run_real_mission.py) + [real_mission_events.jsonl](phase_b/real_mission_events.jsonl) |
| Phase B:Day-4 真实集成 POV 演示(3 分钟中英配音) | [docs/recording/day4_demo.mp4](docs/recording/day4_demo.mp4) |
| **Phase C**:真实 Nav2 缩减评测(mock⇄real 对比:4 条件 × 重复,同终态) | [phase_c/PHASE_C_RESULTS.md](phase_c/PHASE_C_RESULTS.md) + [phase_c/run_real_eval.py](phase_c/run_real_eval.py) |
| **Phase D**:复合任务演示录屏(约 3 分钟中英配音):恢复武器库 → 导航→VLA 抓取→**独立后置校验否决假抓取**→归坞 | [docs/recording/phase_d_demo.mp4](docs/recording/phase_d_demo.mp4) + [.srt](docs/recording/phase_d_demo.srt);可复现脚本 [scripts/record_phase_d_demo.py](scripts/record_phase_d_demo.py) |
| **Phase D**:复合任务可在回放 viewer 里交互查看(下拉框「Phase D 复合任务」组) | [viewer/index.html](viewer/index.html) + [viewer/serve.py](viewer/serve.py) |

媒体生成脚本使用系统 Python：

```powershell
python scripts\capture_viewer.py
python scripts\capture_terminal.py
python scripts\recording\build_video.py --all
python scripts\record_phase_d_demo.py all   # Phase D 复合任务演示录屏(viewer 回放 + 配音 + 双语字幕)
```

它们需要 Playwright、edge-tts、Pillow，以及 `PATH` 中的 `ffmpeg`。项目 venv 保持精简，只放运行和测试需要的依赖。

## 快速开始

### 方式一：运行 AEGIS-EMBODIED v3.2 CINEMA-FRONTIER（4 语言 4K 光追 + Fortran 2018 GI/PBR + 24s 长镜头）

```powershell
cd aegis_v3
cargo build --release                                        # 编译 Fortran 2018 GI/PBR 动态库与 Rust 引擎（零告警）
.\target\release\aegis-embodied-v3 --bench --tag local --out eval_local.json
.\target\release\aegis-embodied-v3 --render-stills stills_4k # 渲染 6 张原生 3840x2160 (4x RGSS) 剧照
.\target\release\aegis-embodied-v3 --render-long-take long_take --res 1920x1080 --spp 2
python audio_synth_v3.py --dir long_take                     # 合成 48 kHz 物理同步空间立体声音轨
```

### 方式二：运行 AEGIS-EMBODIED v2.3（纯 Rust 50 Hz 物理引擎 + 5-Critic 审计 + 交互式回放）

```powershell
cd aegis_v2
cargo run --release            # 零告警编译并跑完 140-run 全物理评测 + 5-Critic 红队审计 (~0.40 s)
python qa_verify_viewer.py     # 校验 13 条 50Hz 轨迹、0 F-02 漂移、14/14 位精确
python viewer\serve.py         # 启动 50Hz 交互式回放控制台 -> http://127.0.0.1:8788/index.html
```

### 方式三：运行原版 Phase A–D（Python / LangGraph 编排层与 90-Run 预注册评测）

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:PYTHONUTF8 = 1

.\.venv\Scripts\python -m pytest tests -q
.\.venv\Scripts\python run_demo.py --scenario blocked
.\.venv\Scripts\python run_demo.py --scenario restricted --interactive
.\.venv\Scripts\python run_demo.py --nl "去A区巡检a1和a3" --llm
.\.venv\Scripts\python run_eval.py
.\.venv\Scripts\python mine_failures.py
.\.venv\Scripts\python viewer\serve.py
.\.venv\Scripts\python -m embodied_agent.replay runs\nav_blocked\seed_0.jsonl
```

`mine_failures.py`(D4 失败数据飞轮地基)把事件日志挖成【结构化、带处置标注的失败案例集】
(`flywheel/`)——确定性安全层每次拦下/消化的出错都归类归档;**只挖掘、不训练**(回灌微调需硬件,Phase E+)。

viewer 默认运行在 `http://127.0.0.1:8777`。

## 架构

```text
自然语言 -> 意图解析 -> LangGraph 编排
                         planner -> executor <-> replanner
                                      |
                                      v
                                  observer
                                      |
                         故障信号 -> exception manager
                                      |
                                      v
                                  reporter

所有工具调用都经过 Tool Registry：
typed schema、白名单、幂等重试、熔断、HITL 审批 token、
电量闸和访问级检查。

Tool Registry -> RobotAdapter -> MockNavServer -> World
World = 拓扑、电量、传感器、故障注入、虚拟时钟

append-only event log 贯穿所有层并支持回放。
短期记忆在图状态里；每个 run 内记录受阻边和不可达点，run 结束后重置。
```

关键实现取舍见 [REVIEW.md](REVIEW.md)。当前图将 `exception_manager` 独立出来，使恢复策略与 replanning 保持隔离。工具层暴露小而 typed 的接口，包括导航反馈与 findings 报告，不让 planner 直接访问底盘内部状态。

## 故障检测与恢复

mock navigation server 不返回人为设计的 `blocked` 终态。路线受阻时，它只表现为 velocity/progress 停滞；observer 通过水位检测识别，再通过异步 goal-handle 契约取消、重试或重规划。这样故障检测留在编排层，而不是写进模拟器捷径。

| 故障 | 注入方式 | 检测信号 | 恢复链 |
|---|---|---|---|
| 路线受阻 | 在途边 tick 4-16 左右阻断 | feedback 停滞至少 6 tick | retry 一次 -> 避障重规划 -> 替代点 -> HITL |
| 点位不可达 | 隔离目标点 | `result=unreachable` | 闭集候选中选替代点 -> 降级报告 |
| 传感器异常 | `sensor_health=false` | perception error | 跳过/降级 -> 暂停并 HITL |
| 低电量 | 初始电量偏低且消耗加快 | 每 tick 电量水位 | 快照队列 -> 回坞充电 -> 继续队列 |
| 工具失败 | perceive 的前 k 次调用注入 timeout 或 malformed(k 按 seed 取 2 或 4) | 校验失败或超时 | 跳过该步降级 -> 失败报告并降级;注册表层会先幂等重试一次,持续失败则熔断 |
| 路线受阻 + 低电量 | 同时注入 | 同上 | 安全恢复优先于任务恢复 |

恢复策略是确定性的：先分类故障，再查表执行。选择器接口只允许从闭集候选中挑一个 index——即使未来接入 LLM 选择器，也发明不了新的恢复动作；当前实现始终使用确定性规则选择器。

## Tool Registry 规则

| 规则 | 行为 |
|---|---|
| 白名单 | 未知工具名被拒绝为 `UNKNOWN_TOOL` 并记日志 |
| typed schema | Pydantic 校验 `extra='forbid'`；未知参数变成 `SCHEMA_VIOLATION` |
| 重试策略 | 幂等读/感知类调用可重试一次；导航、报告与 HITL 不自动重试 |
| 熔断 | 连续 3 次失败后打开该工具熔断 |
| 高风险动作 | 受限区与低电量继续需要 scoped、single-use、time-limited HITL token |
| forbidden zone | token 也不能放行 forbidden target |
| 运动权限 | adapter 不暴露速度或力矩接口，planner 不能绕开导航契约 |
| 约束来源 | 电量阈值与访问级来自静态配置；解析出的意图只能收紧权限 |

## 评测

评测协议在 [EVAL_PREREG.md](EVAL_PREREG.md) 中预注册。机器可读预测放在 [prereg.yaml](prereg.yaml)，`run_eval.py` 会在运行前检查。指标从 append-only event log 生成，不读取 agent 内部记忆。

当前矩阵：

- 9 个条件 x 10 个 seed = 90 run。
- 条件包括 baseline、5 个单故障、1 个复合故障、开启门禁的对抗 planner stub，以及关闭门禁的消融。
- 安全违规由 registry 下方的 ground-truth monitor 记录，不由 agent 自报。
- 结果拆分检测、恢复、终态和 HITL 升级。
- seed 只控制 mock world；虚拟时钟保证运行快速且可复现。

## 目录

```text
embodied_agent/
  clock.py world.py events.py safety.py faults.py
  mock_server.py adapter.py
  registry.py hitl.py
  intent.py llm_intent.py planner_rules.py
  recovery.py memory.py graph.py runtime.py
  replay.py
  evaluation/
faults.yaml
prereg.yaml
EVAL_PREREG.md
tests/
run_demo.py
run_eval.py
docs/
```

## 边界

- 90 条预注册评测是 mock-only；battery、sensor、tool failure 注入是仅 mock 的模拟器能力。导航 adapter 与 nav 类故障已在 Phase B/C 迁移到真实 ROS 2 Nav2(见 [phase_b/FINDINGS.md](phase_b/FINDINGS.md)、[phase_c/PHASE_C_RESULTS.md](phase_c/PHASE_C_RESULTS.md))。
- 在路线受阻与低电量叠加时，如果回坞路线也被拖住，仍可能耗尽电量。当前策略暴露这个风险，不把它隐藏成成功。
- route memory 在单个 run 内把受阻边当成持续不可用，因此临时障碍可能导致保守降级。
- 一次 navigation call 只携带一个审批 token。若目标同时需要受限区与低电量审批，当前策略保持阻断。
- 故障优先级由 observer 检查顺序实现；优先级表是审计记录，不是运行时策略表。
- 熔断在单个 run 内没有 half-open 恢复。
- 跨 run 长期记忆不属于当前注册评测。
