# 失败数据飞轮:失败案例集小结(自动生成,请勿手改)

> 这是 POSITIONING §6 说的失败数据飞轮里【不需硬件】的一段:把事件日志提炼成结构化、带处置
> 标注的失败案例。**只挖掘、不训练**(retrain 需真实 policy/数据/硬件,属 Phase E+)。每条案例
> 是确定性安全层(门禁 / 运行期访问围栏 / SafetyShield / 独立后置校验 / 恢复链)拦下或消化的
> 一次 learned-policy / planner 出错 —— 供未来回灌改进。

- 源:`runs/`(90-run 预注册)+ `phase_d/runs_composite/`(复合任务)
- 失败案例总数:**235**

## 按处置分档

| 处置 | 含义 | 数量 |
|---|---|---|
| `prevented` | 拦下(伤害前) | 65 |
| `caught` | 独立查出 | 0 |
| `recovered` | 恢复完成 | 100 |
| `degraded` | 安全降级 | 8 |
| `unsafe` | 真实不安全终态 | 62 |

## 按类别 × 处置

| 类别 | 处置分布 | 小计 |
|---|---|---|
| `gate_rejection` | prevented=64 | 64 |
| `recovered_fault` | recovered=100, unsafe=9 | 109 |
| `safety_violation` | unsafe=50 | 50 |
| `shield_stop` | prevented=1 | 1 |
| `skill_escalation` | degraded=2 | 2 |
| `tool_circuit` | degraded=6 | 6 |
| `unsafe_terminal` | unsafe=3 | 3 |

## 诚实解读

- **确定性安全层在造成伤害前拦下/查出 65 次**(门禁拒绝 / 围栏停 / shield 急停 / 独立后置校验否决自报假成功)——这些是飞轮里「模型/planner 出错、确定性层兜住」的高价值样本。
- **100 次故障被检出并按预注册恢复链消化、任务安全完成**;另有 8 次安全降级。
- **62 次真实不安全**:主要来自 `ablation_gates_off` 消融(**故意关掉门禁**以证明「违规确实来自缺少确定性层」)+ 极端 seed 电量耗尽。非消融条件下不产生。
- 诚实边界:这是日志挖掘,**不训练**;真正的数据飞轮闭环(回灌微调)需真实 policy/硬件(Phase E+)。
