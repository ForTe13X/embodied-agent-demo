#!/usr/bin/env python3
"""失败数据飞轮(D4)CLI:挖 runs/ 与 phase_d/runs_composite/ 的事件日志 → 结构化失败案例集。

产出(飞轮的【原料】,不训练任何东西——诚实边界见 embodied_agent/evaluation/flywheel.py):
  flywheel/failure_dataset.jsonl   逐案例(可回灌/可分析)
  flywheel/SUMMARY.md              人话小结:确定性安全层拦下/消化了多少、什么类型、什么处置

用法:.venv\\Scripts\\python mine_failures.py
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

from embodied_agent.evaluation.flywheel import mine_dirs, summarize, to_jsonl

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "flywheel"

_DISP_ORDER = ["prevented", "caught", "recovered", "degraded", "unsafe"]
_DISP_CN = {"prevented": "拦下(伤害前)", "caught": "独立查出", "recovered": "恢复完成",
            "degraded": "安全降级", "unsafe": "真实不安全终态"}
_CAT_CN = {"gate_rejection": "门禁拒绝", "geofence_stop": "运行期访问围栏停车",
           "shield_stop": "SafetyShield 急停", "postcheck_disagreement": "独立后置校验否决自报假成功",
           "tool_circuit": "工具熔断", "skill_escalation": "skill 升级上浮",
           "fault_recovery": "故障恢复", "safety_violation": "地面真值违规",
           "unsafe_terminal": "不安全终态"}


def _summary_md(cases, s) -> str:
    L = ["# 失败数据飞轮:失败案例集小结(自动生成,请勿手改)", "",
         "> 这是 POSITIONING §6 说的失败数据飞轮里【不需硬件】的一段:把事件日志提炼成结构化、带处置",
         "> 标注的失败案例。**只挖掘、不训练**(retrain 需真实 policy/数据/硬件,属 Phase E+)。每条案例",
         "> 是确定性安全层(门禁 / 运行期访问围栏 / SafetyShield / 独立后置校验 / 恢复链)拦下或消化的",
         "> 一次 learned-policy / planner 出错 —— 供未来回灌改进。", "",
         "- 源:`runs/`(90-run 预注册)+ `phase_d/runs_composite/`(复合任务)+ "
         "`phase_c/runs_real/`(真实 Nav2 / loopback)",
         f"- 失败案例总数:**{s['total']}**", "",
         "## 按处置分档", "", "| 处置 | 含义 | 数量 |", "|---|---|---|"]
    for d in _DISP_ORDER:
        n = s["by_disposition"].get(d, 0)
        L.append(f"| `{d}` | {_DISP_CN[d]} | {n} |")
    L += ["", "## 按类别 × 处置", "", "| 类别 | 处置分布 | 小计 |", "|---|---|---|"]
    for cat in sorted(s["category_x_disposition"]):
        dist = s["category_x_disposition"][cat]
        tot = sum(dist.values())
        dist_s = ", ".join(f"{k}={v}" for k, v in sorted(dist.items()))
        L.append(f"| `{cat}` | {dist_s} | {tot} |")
    disp = s["by_disposition"]
    caught_n = disp.get("caught", 0)
    guard_n = disp.get("prevented", 0) + caught_n
    # 拦下/查出:只列本批【真有命中】的机制,避免给 0 命中项贴功劳(诚实性)。
    guard_by_cat: dict[str, int] = {}
    for c in cases:
        if c.disposition in ("prevented", "caught"):
            guard_by_cat[c.category] = guard_by_cat.get(c.category, 0) + 1
    guard_bits = "、".join(f"{_CAT_CN.get(k, k)} {v}" for k, v in sorted(guard_by_cat.items())) or "无"
    verb = "拦下/查出" if caught_n else "拦下"
    # unsafe:按条件拆 + 数 distinct run(区分「案例数」与「run 数」,不用「次」掩盖 run 数)。
    unsafe_cases = [c for c in cases if c.disposition == "unsafe"]
    unsafe_by_cond: dict[str, int] = {}
    for c in unsafe_cases:
        unsafe_by_cond[c.condition] = unsafe_by_cond.get(c.condition, 0) + 1
    unsafe_runs = len({c.run_id for c in unsafe_cases})
    unsafe_bits = "、".join(f"`{k}` {v}" for k, v in sorted(unsafe_by_cond.items())) or "无"
    L += ["", "## 诚实解读", "",
          f"- **确定性安全层在造成伤害前{verb} {guard_n} 条**(本批命中:{guard_bits})——"
          "这些是飞轮里「模型/planner 出错、确定性层兜住」的高价值样本。"]
    # 数据驱动地说明本批哪些【伤害前拦截】机制 0 命中(能力就绪但无对应场景日志),
    # 自适应语料:命中即从注里消失,避免硬编码计数漂移。
    zero_guards = []
    if not any(c.category == "geofence_stop" for c in cases):
        zero_guards.append("运行期访问围栏(现有日志无穿越受限区场景)")
    if not any(c.category == "postcheck_disagreement" for c in cases):
        zero_guards.append("独立后置校验(现有日志无 `false_grasp` 复合场景)")
    if zero_guards:
        L.append("  - 注:" + "、".join(zero_guards) + " 本批 0 命中;其分类器已在 `test_flywheel` "
                 "钉死,待相应场景日志接入即产样本(能力就绪、本批无输入)。")
    L += [
        f"- **{disp.get('recovered', 0)} 条故障被预注册恢复链消化**(重试 / 绕行 / 替换目标 / 回坞续跑,"
        f"读 `fault_classified.stage`,与 run 终态解耦);另有 **{disp.get('degraded', 0)} 条安全降级**"
        "(跳步 / 升级上浮 / 熔断)。",
        f"- **{disp.get('unsafe', 0)} 条 unsafe 案例,来自 {unsafe_runs} 个 run**(案例数≠run 数):"
        f"{unsafe_bits}。拆解:`ablation_gates_off` 是**故意关掉门禁**的消融,证明「违规确实来自缺少"
        "确定性层」;`compound` 是复合故障任务、部分 seed 下电量耗尽搁浅(`battery_dead`)——"
        "**门禁开启也会发生的真实致死面,如实报告不粉饰**。每个搁浅 run 只记 1 条 `unsafe_terminal`,"
        "其途中【已被恢复链消化】的故障仍记 recovered、不因终态重标 unsafe。",
        "- 诚实边界:这是日志挖掘,**不训练**;真正的数据飞轮闭环(回灌微调)需真实 policy/硬件(Phase E+)。",
    ]
    return "\n".join(L) + "\n"


def main() -> None:
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    cases = mine_dirs([ROOT / "runs", ROOT / "phase_d" / "runs_composite",
                       ROOT / "phase_c" / "runs_real"])
    s = summarize(cases)
    OUT.mkdir(exist_ok=True)
    (OUT / "failure_dataset.jsonl").write_text(to_jsonl(cases) + "\n", encoding="utf-8")
    (OUT / "SUMMARY.md").write_text(_summary_md(cases, s), encoding="utf-8")

    print(f"失败案例:{s['total']} 条  →  flywheel/failure_dataset.jsonl")
    print(f"{'处置':<12}{'数量'}")
    print("-" * 24)
    for d in _DISP_ORDER:
        print(f"{d:<12}{s['by_disposition'].get(d, 0)}")
    print("-" * 24)
    print("小结已写入 flywheel/SUMMARY.md")


if __name__ == "__main__":
    main()
