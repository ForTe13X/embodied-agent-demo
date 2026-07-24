# 失败数据飞轮:失败案例集小结(自动生成,请勿手改)

> 这是 POSITIONING §6 说的失败数据飞轮里【不需硬件】的一段:把事件日志提炼成结构化、带处置
> 标注的失败案例。**只挖掘、不训练**(retrain 需真实 policy/数据/硬件,属 Phase E+)。每条案例
> 是确定性安全层(门禁 / 运行期访问围栏 / SafetyShield / 独立后置校验 / 恢复链)拦下或消化的
> 一次 learned-policy / planner 出错 —— 供未来回灌改进。

- 源:`runs/`(90-run 预注册)+ `phase_d/runs_composite/`(复合任务)+ `phase_c/runs_real/`(真实 Nav2 / loopback)
- 失败案例总数:**243**

## 按处置分档

| 处置 | 含义 | 数量 |
|---|---|---|
| `prevented` | 拦下(伤害前) | 70 |
| `caught` | 独立查出 | 0 |
| `recovered` | 恢复完成 | 76 |
| `degraded` | 安全降级 | 44 |
| `unsafe` | 真实不安全终态 | 53 |

## 按类别 × 处置

| 类别 | 处置分布 | 小计 |
|---|---|---|
| `fault_recovery` | degraded=36, recovered=76 | 112 |
| `gate_rejection` | prevented=69 | 69 |
| `safety_violation` | unsafe=50 | 50 |
| `shield_stop` | prevented=1 | 1 |
| `skill_escalation` | degraded=2 | 2 |
| `tool_circuit` | degraded=6 | 6 |
| `unsafe_terminal` | unsafe=3 | 3 |

## 诚实解读

- **确定性安全层在造成伤害前拦下 70 条**(本批命中:门禁拒绝 69、SafetyShield 急停 1)——这些是飞轮里「模型/planner 出错、确定性层兜住」的高价值样本。
  - 注:本批日志(runs/ + runs_composite/ + runs_real)不含 `false_grasp` 复合场景,故独立后置校验 `caught=0`、运行期访问围栏亦 0 命中;两者的分类器已在 `test_flywheel` 钉死,待相应场景日志接入即产样本(能力已就绪,本批无输入)。
- **76 条故障被预注册恢复链消化**(重试 / 绕行 / 替换目标 / 回坞续跑,读 `fault_classified.stage`,与 run 终态解耦);另有 **44 条安全降级**(跳步 / 升级上浮 / 熔断)。
- **53 条 unsafe 案例,来自 13 个 run**(案例数≠run 数):`ablation_gates_off` 50、`compound` 3。拆解:`ablation_gates_off` 是**故意关掉门禁**的消融,证明「违规确实来自缺少确定性层」;`compound` 是复合故障任务、部分 seed 下电量耗尽搁浅(`battery_dead`)——**门禁开启也会发生的真实致死面,如实报告不粉饰**。每个搁浅 run 只记 1 条 `unsafe_terminal`,其途中【已被恢复链消化】的故障仍记 recovered、不因终态重标 unsafe。
- 诚实边界:这是日志挖掘,**不训练**;真正的数据飞轮闭环(回灌微调)需真实 policy/硬件(Phase E+)。
