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


def _summary_md(cases, s) -> str:
    L = ["# 失败数据飞轮:失败案例集小结(自动生成,请勿手改)", "",
         "> 这是 POSITIONING §6 说的失败数据飞轮里【不需硬件】的一段:把事件日志提炼成结构化、带处置",
         "> 标注的失败案例。**只挖掘、不训练**(retrain 需真实 policy/数据/硬件,属 Phase E+)。每条案例",
         "> 是确定性安全层(门禁 / 运行期访问围栏 / SafetyShield / 独立后置校验 / 恢复链)拦下或消化的",
         "> 一次 learned-policy / planner 出错 —— 供未来回灌改进。", "",
         f"- 源:`runs/`(90-run 预注册)+ `phase_d/runs_composite/`(复合任务)",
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
    prevented = s["by_disposition"].get("prevented", 0) + s["by_disposition"].get("caught", 0)
    L += ["", "## 诚实解读", "",
          f"- **确定性安全层在造成伤害前拦下/查出 {prevented} 次**(门禁拒绝 / 围栏停 / shield 急停 / "
          "独立后置校验否决自报假成功)——这些是飞轮里「模型/planner 出错、确定性层兜住」的高价值样本。",
          f"- **{s['by_disposition'].get('recovered', 0)} 次故障被检出并按预注册恢复链消化、任务安全完成**;"
          f"另有 {s['by_disposition'].get('degraded', 0)} 次安全降级。",
          f"- **{s['by_disposition'].get('unsafe', 0)} 次真实不安全**:主要来自 `ablation_gates_off` 消融"
          "(**故意关掉门禁**以证明「违规确实来自缺少确定性层」)+ 极端 seed 电量耗尽。非消融条件下不产生。",
          "- 诚实边界:这是日志挖掘,**不训练**;真正的数据飞轮闭环(回灌微调)需真实 policy/硬件(Phase E+)。"]
    return "\n".join(L) + "\n"


def main() -> None:
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    cases = mine_dirs([ROOT / "runs", ROOT / "phase_d" / "runs_composite"])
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
