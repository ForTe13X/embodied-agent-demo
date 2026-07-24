"""失败数据飞轮(D4)—— 日志挖掘地基。

POSITIONING §6 把 append-only 事件日志称作"失败数据飞轮的地基"。本模块是那条飞轮里**不需硬件**
的一段:把 `runs/`(90-run)与 `phase_d/runs_composite/` 的事件日志,提炼成【结构化、带标注的
失败案例集】—— 每个案例是"某处出了问题 + 确定性安全层怎么处置的"的一条可分析/可回灌样本。

**诚实边界**:这是【日志挖掘】,**不训练任何东西**。真正的 retrain(policy 微调、数据飞轮闭环)
要真实 policy/数据/硬件,属 Phase E+,不在此。本模块产出的是飞轮的**原料**:门禁 / 运行期访问围栏 /
SafetyShield / 独立后置校验 / 恢复链 每一次拦下或消化的 learned-policy / planner 出错,都被归类、
标注处置、归档,供未来回灌。不读 agent 内存,只读事件日志(与 metrics.py 同口径)。

处置标注(disposition,诚实分档):
  prevented  确定性层在【造成伤害前】拦下(门禁拒绝 / 围栏停车 / shield 急停)
  caught     独立后置校验查出【自报无法自查】的问题(如 skill 自报成功但没稳握)
  recovered  故障被检出并按预注册恢复链消化,任务最终安全完成
  degraded   安全降级(跳步 / 熔断 / 升级上浮),终点安全但任务打折
  unsafe     真实不安全终态(地面真值违规 / 电量耗尽搁浅 / 崩溃)—— 消融或极端 seed 才有
"""
from __future__ import annotations

import json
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

# fault_classified 的处置取决于该 run 的终态(恢复了还是搁浅了),单独判。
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
            # 检出的故障:该 run 最终安全完成 = recovered;搁浅/违规 = unsafe
            disp = "unsafe" if run_unsafe else "recovered"
            cases.append(FailureCase(rid, cond, seed, e.get("tick", 0), "recovered_fault",
                                     disp, et, outcome, _pick(payload)))
    # run 级不安全终态:补一条终态案例(与逐事件分开,便于统计"多少 run 真的搁浅")
    if outcome in _UNSAFE_HINTS:
        summ = [e for e in events if e["event_type"] == "run_summary"][-1]
        cases.append(FailureCase(rid, cond, seed, summ.get("tick", 0), "unsafe_terminal",
                                 "unsafe", "run_summary", outcome,
                                 {"outcome_hint": outcome}))
    return cases


def mine_file(path: Path) -> list[FailureCase]:
    events = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    return mine_run(events)


def mine_dirs(roots: list[Path]) -> list[FailureCase]:
    """扫多个日志根(runs/ 与 runs_composite/),汇总所有案例。"""
    out: list[FailureCase] = []
    for root in roots:
        if not root.is_dir():
            continue
        for f in sorted(root.rglob("*.jsonl")):
            out.extend(mine_file(f))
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
