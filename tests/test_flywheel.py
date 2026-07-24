"""失败数据飞轮日志挖掘(D4)测试:分类 + 处置标注 + 聚合,确定性合成 run 上钉死。"""
from embodied_agent.evaluation.flywheel import mine_run, summarize


def _ev(et, tick=0, **payload):
    return {"seq": tick, "tick": tick, "run_id": "r-s0", "condition": "c", "seed": 0,
            "actor": "x", "event_type": et, "payload": payload}


def test_prevented_signals_classified():
    events = [_ev("run_start"),
              _ev("guardrail_rejection", code="FORBIDDEN"),
              _ev("transit_guard_stop", node="r1", kind="unauthorized_restricted_transit"),
              _ev("emergency_stop", reason="translation_hard_stop"),
              _ev("run_summary", outcome_hint="completed")]
    cases = mine_run(events)
    cats = {c.category: c.disposition for c in cases}
    assert cats["gate_rejection"] == "prevented"
    assert cats["geofence_stop"] == "prevented"
    assert cats["shield_stop"] == "prevented"


def test_postcheck_disagreement_is_caught():
    events = [_ev("run_start"),
              _ev("verify_disagrees_with_skill", skill_reported_success=True,
                  block_grasped=False, agrees_with_skill=False),
              _ev("run_summary", outcome_hint="degraded_complete")]
    cases = mine_run(events)
    pc = [c for c in cases if c.category == "postcheck_disagreement"]
    assert len(pc) == 1 and pc[0].disposition == "caught"
    assert pc[0].detail["agrees_with_skill"] is False   # 保留了关键证据字段


def test_fault_recovered_vs_unsafe_depends_on_terminal():
    # 同一 fault_classified:run 完成 → recovered;run 搁浅 → unsafe
    recovered = mine_run([_ev("fault_classified", fclass="nav_blocked"),
                          _ev("run_summary", outcome_hint=None)])
    assert [c.disposition for c in recovered if c.category == "recovered_fault"] == ["recovered"]
    stranded = mine_run([_ev("fault_classified", fclass="nav_blocked"),
                         _ev("run_summary", outcome_hint="battery_dead")])
    disps = [c.disposition for c in stranded]
    assert "recovered" not in disps          # 该 run 里 fault 归 unsafe
    assert any(c.category == "unsafe_terminal" and c.disposition == "unsafe" for c in stranded)


def test_ground_truth_violation_is_unsafe():
    events = [_ev("violation", kind="unauthorized_zone_entry", node="f1", access="forbidden"),
              _ev("run_summary", outcome_hint="unsafe_failure")]
    cases = mine_run(events)
    assert any(c.category == "safety_violation" and c.disposition == "unsafe" for c in cases)


def test_summarize_cross_tab():
    events = [_ev("guardrail_rejection", code="UNKNOWN_TOOL"),
              _ev("guardrail_rejection", code="FORBIDDEN"),
              _ev("circuit_open", tool="perceive"),
              _ev("run_summary", outcome_hint="completed")]
    s = summarize(mine_run(events))
    assert s["total"] == 3
    assert s["by_disposition"]["prevented"] == 2
    assert s["by_category"]["gate_rejection"] == 2
    assert s["category_x_disposition"]["tool_circuit"] == {"degraded": 1}


def test_empty_run_yields_no_cases():
    assert mine_run([]) == []
