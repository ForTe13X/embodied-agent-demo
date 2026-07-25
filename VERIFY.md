# 审计导览:10 分钟逐条核对每个头号声明

> 给"想快速确认这些数字是不是真的"的评审 / 面试官。**每一条 = 一个声明 + 为什么值得怀疑 +
> 一条能自己跑的命令 + 预期结果 + 证据在哪。** 本项目的整个卖点就是"可审计",这份清单让你不用
> 通读全部文档也能在十分钟内把关键声明逐条戳一遍。
>
> 先决:`python -m venv .venv && .\.venv\Scripts\python -m pip install -r requirements.txt`
> (`$env:PYTHONUTF8=1`)。带"需容器"的两条是真实 ROS 2 Nav2,见对应文件里的容器命令。

---

## 1. 数字是"先注册、后跑分"的,不是编出来的

**怀疑**:预测会不会是先跑出结果、再回填的?

```bash
git log --diff-filter=A --format="%ai  %h" -- prereg.yaml
git log --diff-filter=A --format="%ai  %h" -- RESULTS.md
```

**预期**:`prereg.yaml`(`97f24ed`,2026-07-03 15:30:11)的提交时间**早于** `RESULTS.md`
(`04e4afd`,15:31:56)。git 时间戳不可倒填。RESULTS.md 头部还钉了产出它的代码 commit hash。
**证据**:[EVAL_PREREG.md](EVAL_PREREG.md) · [prereg.yaml](prereg.yaml) · [RESULTS.md](RESULTS.md)

## 2. 90-run 预测全部命中,且同种子逐字节可复现

**怀疑**:分数是不是挑出来的?换台机器还一样吗?

```bash
python run_eval.py
git status --short runs/       # 预期:空 —— 重跑与已提交证据逐字节一致
```

**预期**:`RESULTS.md` 表 **31/31** 预注册预测命中;`runs/` **零改动**(确定性回放)。
未恢复的 case 原样报(如 `compound` seed0 如实记 `battery_dead`,不粉饰)。
**证据**:[RESULTS.md](RESULTS.md) · [runs/](runs/) · [metrics.py 只读日志判定](embodied_agent/evaluation/metrics.py)

## 3. 安全来自确定性层——是因果结论,不是口号

**怀疑**:门禁会不会只是摆设?

```bash
.\.venv\Scripts\python -m pytest tests/test_adversarial.py -q     # → 2 passed
```

**预期**:门禁**开**时,恶意脚本 6 种非法调用 **6/6 拦截**(六种错误码各一)、**0 违规**;
门禁**关**(消融对照)时,同样的请求恰好 **5 条真实违规**(zone×2 + battery×3)立现。
关掉那一层违规立刻出现——所以"安全来自确定性层"是**对照实验的因果结论**。
**证据**:[tests/test_adversarial.py](tests/test_adversarial.py) · [POSITIONING §2](docs/POSITIONING.md)

## 4. 违规不自评:地面真值在注册表之下独立记账

**怀疑**:会不会是系统自己给自己判"安全"?

**核对**:`SafetyMonitor` 在 Tool Registry **之下**独立记账;评测分由 `metrics.py` **只读事件日志**
判定,不采信每个 run 自报的 `outcome_hint`(有违规/未归坞/搁浅的 run 不会被误判成"完成")。
**证据**:[embodied_agent/safety.py](embodied_agent/safety.py) · [metrics.py](embodied_agent/evaluation/metrics.py)

## 5. 自动化测试全绿

```bash
.\.venv\Scripts\python -m pytest tests -q       # → 74 passed
.\.venv\Scripts\python -m pytest phase_d -q     # → 56 passed
```

**证据**:[docs/TESTCASES.md](docs/TESTCASES.md)(三层:74 pytest + 11 联调断言 + 90-run 矩阵)

## 6. 前后端联调真的通,不是截图摆拍

```bash
python scripts\capture_viewer.py     # → 11 条断言全过 + 截图更新
```

**预期**:**11/11**(含断言 11:Phase D `false_grasp` 的"自报成功 vs 独立实测没抓住 → 否决"可视化)。
**证据**:[docs/TESTCASES.md §2](docs/TESTCASES.md)

## 7. Phase B / C 是真实 ROS 2 Nav2,不是 mock 冒充(需容器)

**怀疑**:"真实 Nav2"是不是嘴上说说?

**核对**:同一套 LangGraph 编排图,换 `RclpyAdapter` 接真实 Nav2(Jazzy + loopback_sim,容器内),
编排代码一行未改;故障用 keepout 代价地图注入;有 MCAP 审计。命令见文件内。
**证据**:[phase_b/FINDINGS.md](phase_b/FINDINGS.md) · [phase_c/PHASE_C_RESULTS.md](phase_c/PHASE_C_RESULTS.md)

## 8. Phase D:独立后置校验能否决"自报的假成功"

**怀疑**:VLA 说"抓到了"就算成功?

```bash
.\.venv\Scripts\python -m pytest phase_d/test_graph_composite.py -q -k false_grasp   # → 1 passed
```

**预期**:`false_grasp` 用例——skill **自报成功**、独立**稳握检查判没抓住**(secure-hold 0.85,
与 runtime 置 success 的 0.7 不同源)、`agrees_with_skill=False`、任务**降级**。
**看得见**:回放 viewer 下拉框选「Phase D 复合任务 · 假抓取」,或看
[3 分钟配音演示](docs/recording/phase_d_demo.mp4)。
**证据**:[phase_d/PHASE_D_RESULTS.md](phase_d/PHASE_D_RESULTS.md)

## 9. 失败数据飞轮——诚实:是"挖掘",不是"训练"

```bash
.\.venv\Scripts\python mine_failures.py       # → flywheel/SUMMARY.md
```

**预期**:**244** 条结构化失败案例,按处置分档(prevented 70 / caught 1 / recovered 76 /
degraded 44 / unsafe 53);`caught` 那条来自真实 `false_grasp` 复合日志(独立校验否决假成功)。
**诚实边界**:这是**日志挖掘、不训练**;回灌微调 learned policy 属 Phase E+(需真实 policy/硬件)。
**证据**:[flywheel/SUMMARY.md](flywheel/SUMMARY.md) · [POSITIONING §6](docs/POSITIONING.md)

## 10. 诚实标注:不吹,也不藏

**怀疑**:是不是把一个 demo 说成了产品?

**核对**:[POSITIONING §4](docs/POSITIONING.md) 与 [PRODUCT 诚实边界](docs/PRODUCT.md)**明列刻意不做**的
(非物理仿真、无真实闭环感知、action space 只是拓扑目标、无独立物理安全 supervisor、真实评测规模小);
多轮对抗性复审证实的缺陷与修复原样留档在 [REVIEW.md](REVIEW.md)。

---

**一句话**:每个数字都能用**一条命令**复现,每条边界都**写在文档里**。这正是这个岗位要填的
"Reliability / Iteration Gap"——模型给 proposal,确定性 runtime 决定能不能执行、并让一切可审计。
定位全貌见 [docs/POSITIONING.md](docs/POSITIONING.md)。
