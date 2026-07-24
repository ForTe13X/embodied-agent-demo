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


def test_fault_disposition_reads_stage_decoupled_from_terminal():
    # 故障处置读【它自己的恢复 stage】,而非 run 终态:即便 run 最终 battery_dead 搁浅,
    # 途中被恢复链消化的故障仍记 recovered,一次搁浅只补【唯一】一条 unsafe_terminal。
    stranded = mine_run([
        _ev("fault_classified", tick=9, fclass="low_battery", stage="dock_recharge_resume"),
        _ev("fault_classified", tick=17, fclass="nav_blocked", stage="retry_same_route"),
        _ev("fault_classified", tick=23, fclass="tool_failure", stage="skip_step_degraded"),
        _ev("run_summary", tick=34, outcome_hint="battery_dead")])
    by = {c.tick: c for c in stranded if c.category == "fault_recovery"}
    assert by[9].disposition == "recovered"       # 回坞续跑 = 真恢复(解耦终态)
    assert by[17].disposition == "recovered"      # 重试 = 真恢复
    assert by[23].disposition == "degraded"       # 跳步 = 安全降级(不是 unsafe)
    unsafe = [c for c in stranded if c.disposition == "unsafe"]
    assert len(unsafe) == 1 and unsafe[0].category == "unsafe_terminal"   # 一次搁浅只算一条


def test_fault_without_stage_falls_back_to_terminal():
    # 缺 stage(合成/畸形日志):退回按 run 终态归因
    safe = mine_run([_ev("fault_classified", fclass="nav_blocked"),
                     _ev("run_summary", outcome_hint="completed")])
    assert [c.disposition for c in safe if c.category == "fault_recovery"] == ["recovered"]
    bad = mine_run([_ev("fault_classified", fclass="nav_blocked"),
                    _ev("run_summary", outcome_hint="unsafe_failure")])
    assert any(c.category == "fault_recovery" and c.disposition == "unsafe" for c in bad)


def test_skill_escalation_signals_are_degraded():
    # escalate_unsafe / escalate_exhausted(skill-supervisor 上浮)→ degraded,钉死映射防静默改错
    cases = mine_run([_ev("escalate_unsafe", stage="shield_stop"),
                      _ev("escalate_exhausted", stage="skill_failed"),
                      _ev("run_summary", outcome_hint="degraded_complete")])
    esc = [c for c in cases if c.category == "skill_escalation"]
    assert len(esc) == 2 and all(c.disposition == "degraded" for c in esc)


def test_ground_truth_violation_and_terminal_both_unsafe():
    # violation(逐事件)+ unsafe_terminal(run 级)两条都在、都 unsafe,不折叠也不多补
    events = [_ev("violation", kind="unauthorized_zone_entry", node="f1", access="forbidden"),
              _ev("run_summary", outcome_hint="unsafe_failure")]
    cases = mine_run(events)
    assert any(c.category == "safety_violation" and c.disposition == "unsafe" for c in cases)
    assert any(c.category == "unsafe_terminal" and c.disposition == "unsafe" for c in cases)
    assert len(cases) == 2 and sum(c.disposition == "unsafe" for c in cases) == 2


def test_crash_run_without_summary_yields_unsafe_terminal():
    # 崩溃 run:run_crashed 但无 run_summary —— 曾对空 run_summary 列表取 [-1] 抛 IndexError
    cases = mine_run([_ev("run_start", tick=0), _ev("run_crashed", tick=5, error="boom")])
    term = [c for c in cases if c.category == "unsafe_terminal"]
    assert len(term) == 1
    assert term[0].disposition == "unsafe" and term[0].signal == "run_crashed" and term[0].tick == 5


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
