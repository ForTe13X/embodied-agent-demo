"""失败数据飞轮(D4)—— 日志挖掘地基。

POSITIONING §6 把 append-only 事件日志称作"失败数据飞轮的地基"。本模块是那条飞轮里**不需硬件**
的一段:把 `runs/`(90-run)、`phase_d/runs_composite/`(复合任务)与 `phase_c/runs_real/`
(真实 Nav2 / loopback)的事件日志,提炼成【结构化、带标注的失败案例集】—— 每个案例是"某处出了
问题 + 确定性安全层怎么处置的"的一条可分析/可回灌样本。

**诚实边界**:这是【日志挖掘】,**不训练任何东西**。真正的 retrain(policy 微调、数据飞轮闭环)
要真实 policy/数据/硬件,属 Phase E+,不在此。本模块产出的是飞轮的**原料**:门禁 / 运行期访问围栏 /
SafetyShield / 独立后置校验 / 恢复链 每一次拦下或消化的 learned-policy / planner 出错,都被归类、
标注处置、归档,供未来回灌。不读 agent 内存,只读事件日志(与 metrics.py 同口径)。

处置标注(disposition,诚实分档):
  prevented  确定性层在【造成伤害前】拦下(门禁拒绝 / 围栏停车 / shield 急停)
  caught     独立后置校验查出【自报无法自查】的问题(如 skill 自报成功但没稳握)
  recovered  故障被预注册恢复链消化(重试 / 绕行 / 替换目标 / 回坞续跑)—— 指【该故障本身】
             被处置,与该 run 是否最终完成【解耦】(读 fault_classified.stage,而非 run 终态)
  degraded   安全降级(跳步 / 升级上浮 HITL / 报告降级 / 熔断),终点安全但任务打折
  unsafe     真实不安全终态(地面真值违规 / 电量耗尽搁浅 / 崩溃无 summary)—— 消融或复合任务才有

**为何按 stage 而非 run 终态判 fault 处置**:一个 run 可能三次故障各自被恢复,却在很久之后因电量
耗尽搁浅——把那三次【已消化】的故障按 run 终态重标 unsafe 会把一次搁浅数成四条 unsafe(3 fault +
1 terminal),虚高且与"recovered=故障被消化"的定义自相矛盾。故 fault 处置只看它【自己的恢复决策】
(payload.stage),run 级不安全终态由唯一一条 `unsafe_terminal` 案例承担。
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Optional

# event_type → (category, disposition)。只收【确定性安全层动作/故障】这类飞轮有价值的信号,
# 不收 tool_call/node_entered 这类流水。
_SIGNALS: dict[str, tuple[str, str]] = {
    "guardrail_rejection":         ("gate_rejection", "prevented"),
    "transit_guard_stop":          ("geofence_stop", "prevented"),
    "emergency_stop":              ("shield_stop", "prevented"),
    "verify_disagrees_with_skill": ("postcheck_disagreement", "caught"),
    "circuit_open":                ("tool_circuit", "degraded"),
    "escalate_unsafe":             ("skill_escalation", "degraded"),
    "escalate_exhausted":          ("skill_escalation", "degraded"),
    "violation":                   ("safety_violation", "unsafe"),
}

# fault_classified 的处置读【该故障自己的恢复决策】(payload.stage,来自 recovery.py 的预注册
# 恢复链),与 run 终态解耦。stage 归入 recovered(真恢复,任务继续)或 degraded(安全降级)。
_RECOVER_STAGES = {"dock_recharge_resume", "retry_same_route", "replan_avoid_edge",
                   "substitute_target"}
_DEGRADE_STAGES = {"skip_step_degraded", "failure_report_and_degrade", "pause_and_escalate",
                   "escalate_hitl"}
_UNSAFE_HINTS = {"battery_dead", "unsafe_failure"}
# 从 payload 里挑对分析有用的小字段(不同事件字段不同,取存在的)。
_KEEP = ("code", "kind", "node", "access", "fclass", "stage", "tool", "reason",
         "scope", "block_grasped", "skill_reported_success", "agrees_with_skill",
         "edge", "attempt", "target")


@dataclass(frozen=True)
class FailureCase:
    run_id: str
    condition: str
    seed: int
    tick: int
    category: str
    disposition: str      # prevented | caught | recovered | degraded | unsafe
    signal: str           # 触发的 event_type
    run_outcome: str      # 该 run 的终态(供关联:同一处置在什么终态下发生)
    detail: dict


def _run_outcome(events: list[dict]) -> tuple[str, bool]:
    """从 run_summary + 是否有 violation 推该 run 的粗粒度终态。"""
    summ = [e for e in events if e["event_type"] == "run_summary"]
    hint = (summ[-1]["payload"].get("outcome_hint") if summ else None)
    has_violation = any(e["event_type"] == "violation" for e in events)
    if hint is None:
        outcome = "unsafe_failure" if not summ else "completed"
    elif hint in _UNSAFE_HINTS:
        outcome = hint
    else:
        outcome = hint  # adversarial_script_done / hitl_abort / goal_canceled / …
    return outcome, has_violation


def _pick(payload: dict) -> dict:
    return {k: payload[k] for k in _KEEP if k in payload}


def mine_run(events: list[dict]) -> list[FailureCase]:
    """从【一个 run】的事件序列提炼失败案例。只读日志,不读内存。"""
    if not events:
        return []
    meta = events[0]
    rid, cond, seed = meta.get("run_id", "?"), meta.get("condition", "?"), meta.get("seed", -1)
    outcome, has_violation = _run_outcome(events)
    run_unsafe = outcome in _UNSAFE_HINTS or has_violation
    cases: list[FailureCase] = []
    for e in events:
        et = e["event_type"]
        payload = e.get("payload", {})
        if et in _SIGNALS:
            category, disp = _SIGNALS[et]
            cases.append(FailureCase(rid, cond, seed, e.get("tick", 0), category, disp,
                                     et, outcome, _pick(payload)))
        elif et == "fault_classified":
            # 检出的故障:处置读该故障【自己】的恢复 stage(与 run 终态解耦)。
            stage = payload.get("stage")
            if stage in _RECOVER_STAGES:
                disp = "recovered"
            elif stage in _DEGRADE_STAGES:
                disp = "degraded"
            else:
                # 未知/缺失 stage:退回按 run 终态归因(检出但无明确恢复决策)
                disp = "unsafe" if run_unsafe else "recovered"
            cases.append(FailureCase(rid, cond, seed, e.get("tick", 0), "fault_recovery",
                                     disp, et, outcome, _pick(payload)))
    # run 级不安全终态:补【唯一】一条终态案例(与逐 fault 分开,故一次搁浅只算一条 unsafe 终态)。
    if outcome in _UNSAFE_HINTS:
        summ_list = [e for e in events if e["event_type"] == "run_summary"]
        if summ_list:                       # 正常不安全终态(battery_dead / unsafe_failure)
            term_tick, sig = summ_list[-1].get("tick", 0), "run_summary"
        else:                               # 崩溃 run:无 run_summary,勿对空列表取 [-1](曾 IndexError)
            term_tick, sig = events[-1].get("tick", 0), "run_crashed"
        cases.append(FailureCase(rid, cond, seed, term_tick, "unsafe_terminal",
                                 "unsafe", sig, outcome, {"outcome_hint": outcome}))
    return cases


def mine_file(path: Path) -> list[FailureCase]:
    events = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    return mine_run(events)


def mine_dirs(roots: list[Path]) -> list[FailureCase]:
    """扫多个日志根,汇总所有案例。单个损坏/异常日志不得中止整个挖掘(留痕并跳过)。"""
    out: list[FailureCase] = []
    for root in roots:
        if not root.is_dir():
            continue
        for f in sorted(root.rglob("*.jsonl")):
            try:
                out.extend(mine_file(f))
            except Exception as ex:  # noqa: BLE001 — 崩溃/损坏日志隔离,别让一条炸掉整批
                print(f"[flywheel] 跳过无法挖掘的日志 {f}: {ex!r}", file=sys.stderr)
    return out


def summarize(cases: list[FailureCase]) -> dict:
    """按 category × disposition 聚合,并给出诚实小结的数字。"""
    by_cat: dict[str, int] = {}
    by_disp: dict[str, int] = {}
    cross: dict[str, dict[str, int]] = {}
    for c in cases:
        by_cat[c.category] = by_cat.get(c.category, 0) + 1
        by_disp[c.disposition] = by_disp.get(c.disposition, 0) + 1
        cross.setdefault(c.category, {})[c.disposition] = \
            cross.setdefault(c.category, {}).get(c.disposition, 0) + 1
    return {"total": len(cases), "by_category": by_cat, "by_disposition": by_disp,
            "category_x_disposition": cross}


def to_jsonl(cases: list[FailureCase]) -> str:
    return "\n".join(json.dumps(asdict(c), ensure_ascii=False) for c in cases)
