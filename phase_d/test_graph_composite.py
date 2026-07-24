"""D2:复合任务跑在【正式 LangGraph graph】里(不再是独立壳子)。

codex 评审:"composite 仍未进入正式 LangGraph graph"。这里断言 nav 与 VLA skill 在同一张图、
同一 registry、同一事件日志下混编执行,且 skill 失败按恢复归属矩阵路由(安全停绝不重试)。
"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from embodied_agent.graph import run_graph  # noqa: E402
from embodied_agent.runtime import RunConfig, build_runtime  # noqa: E402

from vla_skill_tool import make_sim_factory, register_vla_skill  # noqa: E402

MISSION = [
    {"kind": "navigate", "target": "a1"},
    {"kind": "vla_skill", "instruction": "pick up the red block", "timeout_s": 5.0},
    {"kind": "navigate", "target": "dock"},
]


def _run(scenario):
    rt = build_runtime(RunConfig(condition=f"d2_{scenario}", seed=0, fault_specs=[]))
    register_vla_skill(rt.registry, make_sim_factory(scenario))
    final = asyncio.run(run_graph(rt, mission_queue=list(MISSION)))
    return rt, final, rt.event_log.events


def _tools(events, name):
    return [e for e in events if e["event_type"] == "tool_call"
            and e["payload"].get("tool") == name]


def _ev(events, etype):
    return [e for e in events if e["event_type"] == etype]


def test_composite_runs_inside_formal_graph(tmp_path):
    """nav → vla_skill → nav 全程走正式图:同一 registry 的 tool_call,同一份事件日志。"""
    rt, final, events = _run("baseline")
    # skill 与 nav 都经同一 registry(同一门禁/熔断/日志路径)
    assert _tools(events, "navigate_to"), "nav 应走 registry"
    assert _tools(events, "execute_vla_skill"), "skill 应走同一 registry"
    assert _tools(events, "get_skill_feedback"), "observer 应轮询 skill(与 nav 同构)"
    # 图的节点确实参与了:planner 出计划、observer 记 step_completed
    assert _ev(events, "plan_built")
    assert any(e["payload"].get("step", {}).get("kind") == "vla_skill"
               for e in _ev(events, "step_completed"))
    # VLA runtime 事件折进同一份日志(可回放、可审计)
    assert any(e["actor"] == "vla_skill" for e in events)
    assert rt.world.robot_node == "dock"          # 安全归坞


def test_postcheck_is_independent_tool_call_in_graph(tmp_path):
    """后置校验是 registry 里的独立工具调用,依据回读末态而非 skill 自报。"""
    _, _, events = _run("baseline")
    assert _tools(events, "verify_skill_postcondition"), "postcheck 应是独立工具调用"
    pc = _ev(events, "verify_manipulation")
    assert pc, "应发 verify_manipulation"
    p = pc[-1]["payload"]
    assert p["method"] == "independent_sim_readback"
    assert p["block_grasped"] is True
    assert p["verified"] is True
    assert p["agrees_with_skill"] is True


def test_unsafe_skill_routes_to_skill_unsafe_and_never_retries(tmp_path):
    """安全停 → SKILL_UNSAFE(与低电量同级的安全类)→ 不重试、降级继续 → 仍安全归坞。"""
    rt, final, events = _run("unsafe")
    faults = _ev(events, "fault_classified")
    assert faults, "安全停应上浮为编排层故障"
    assert any(f["payload"]["fclass"] == "skill_unsafe" for f in faults), \
        f"应归类 skill_unsafe,实得 {[f['payload']['fclass'] for f in faults]}"
    # 绝不重试:execute_vla_skill 只被调用一次
    assert len(_tools(events, "execute_vla_skill")) == 1, "安全停不得重试"
    # 独立校验如实报未抓住
    p = _ev(events, "verify_manipulation")[-1]["payload"]
    assert p["verified"] is False and p["block_grasped"] is False
    # 降级后仍安全归坞
    assert rt.world.robot_node == "dock"


def test_unreachable_skill_degrades_and_still_docks(tmp_path):
    """够不到 → no_progress → SKILL_FAILED → 降级跳过 → 安全归坞(不搁浅)。"""
    rt, _, events = _run("unreachable")
    faults = _ev(events, "fault_classified")
    assert any(f["payload"]["fclass"] == "skill_failed" for f in faults), \
        f"应归类 skill_failed,实得 {[f['payload']['fclass'] for f in faults]}"
    assert rt.world.robot_node == "dock"


# ---- D3:graph observer 嵌入 skill 重试(可重试失败先重试再降级) ----

def test_retriable_skill_failure_retries_before_degrading(tmp_path):
    """unreachable(no_progress,retriable)→ graph observer 先重试 MAX_SKILL_RETRIES 次,
    再上浮 SKILL_FAILED 降级 → execute_vla_skill 应被调用 1+2=3 次(复审:此前只 1 次、不重试)。"""
    rt, final, events = _run("unreachable")
    execs = _tools(events, "execute_vla_skill")
    assert len(execs) == 3, f"应重试 2 次(共 3 次派发),实得 {len(execs)}"
    retries = [e for e in events if e["event_type"] == "retry"
               and e["payload"].get("owner") == "graph_embedded"]
    assert len(retries) == 2, f"应有 2 条 graph 内嵌重试事件,实得 {len(retries)}"
    faults = _ev(events, "fault_classified")
    assert any(f["payload"]["fclass"] == "skill_failed" for f in faults)
    assert rt.world.robot_node == "dock"          # 重试耗尽后仍安全归坞


def test_unsafe_skill_never_retries_even_though_retriable_path_exists(tmp_path):
    """安全停 retriable=False → 即便重试机制存在也一次都不重试(execute_vla_skill 只调 1 次)。"""
    _, _, events = _run("unsafe")
    assert len(_tools(events, "execute_vla_skill")) == 1
    assert not [e for e in events if e["event_type"] == "retry"]


# ---- D3 复审:低电量续跑不得污染后续 skill 的重试预算 ----

def test_dock_resume_does_not_starve_later_skill_retry_budget(tmp_path):
    """复审 medium:skill_retries 按绝对 queue_idx 记键,dock_resume 重编号队列后残留计数会撞键、
    静默剥夺后续 skill 的重试预算。修复:resume 时清空 skill_retries。断言 skillB 仍得完整重试。"""
    import asyncio as _a
    from embodied_agent.graph import run_graph as _rg
    from embodied_agent.runtime import RunConfig as _RC, build_runtime as _bld
    from vla_skill_tool import make_sim_factory, register_vla_skill

    mission = [{"kind": "navigate", "target": "a1"},
               {"kind": "vla_skill", "instruction": "pick", "timeout_s": 5.0},   # skillA (idx1)
               {"kind": "navigate", "target": "a2"},
               {"kind": "vla_skill", "instruction": "pick", "timeout_s": 5.0},   # skillB (idx3)
               {"kind": "navigate", "target": "dock"}]
    rt = _bld(_RC(condition="d3_resume", seed=0, fault_specs=[], initial_battery_pct=24.0))
    register_vla_skill(rt.registry, make_sim_factory("unreachable"))
    _a.run(_rg(rt, mission_queue=list(mission)))
    ev = rt.event_log.events
    # 每个 unreachable skill 应得 1+2=3 次派发;两个 skill 共 6 次(修复前 skillB 因残留计数只得 1 次 → 共 4)
    execs = [e for e in ev if e["event_type"] == "tool_call"
             and e["payload"].get("tool") == "execute_vla_skill"]
    assert len(execs) == 6, f"两个 skill 各应重试 2 次(共 6 次派发),实得 {len(execs)}"
    assert any(e["event_type"] == "queue_resumed" for e in ev), "本用例应触发过 dock_resume 续跑"
    assert rt.world.robot_node == "dock"


# ---- D3 S6:独立后置校验名副其实 —— 弱握假成功被独立稳握校验否决 ----

def test_false_grasp_independent_postcheck_vetoes_self_reported_success(tmp_path):
    """弱握:runtime 以边缘力度(gripper 0.75)触发 success,但独立 verify_grasp(需稳握 0.85)判未握。
    此前 block_grasped 与 success 同源于 sim.block.grasped,背离分支是死代码;S6 让 block_grasped 走
    独立稳握判据后,'自报成功但没稳握'终于可被查出。graph 据独立校验否决自报成功 → SKILL_FAILED 降级。"""
    rt, final, events = _run("false_grasp")
    pc = _ev(events, "verify_manipulation")[-1]["payload"]
    assert pc["skill_reported_success"] is True, "runtime 应自报 succeeded(边缘力度触发)"
    assert pc["block_grasped"] is False and pc["verified"] is False, "独立稳握校验应判未握"
    assert pc["agrees_with_skill"] is False
    assert _ev(events, "verify_disagrees_with_skill"), "背离审计事件应触发(此前是死代码)"
    assert any(f["payload"]["fclass"] == "skill_failed" for f in _ev(events, "fault_classified"))
    assert rt.world.robot_node == "dock"
