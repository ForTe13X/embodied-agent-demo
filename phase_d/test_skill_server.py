"""异步 skill goal-handle 契约(D1)测试。

证明 codex 评审指出的缺口已闭合:此前 `execute_vla_skill` 阻塞到终态、**上层根本没有句柄**,
所以既不能在飞取消、也拿不到进度。这里逐条断言新契约与 `navigate_to` 同构:
send_goal 立即返回 → feedback 在飞可轮询 → cancel 在飞可取消 → result 终态后可取。
"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from embodied_agent.runtime import RunConfig, build_runtime  # noqa: E402

from vla_skill_tool import make_sim_factory, register_vla_skill  # noqa: E402

ARGS = {"instruction": "pick up the red block", "skill_id": "tabletop_pick", "timeout_s": 5.0}


def _rt(scenario="baseline"):
    rt = build_runtime(RunConfig(condition="test", seed=0, fault_specs=[]))
    server = register_vla_skill(rt.registry, make_sim_factory(scenario))
    return rt, server


async def _poll_terminal(rt, sid, deadline_s=20.0):
    """轮询到终态。用【墙钟上限】而不是固定迭代数 —— 迭代计数在机器负载下会假失败(flaky)。"""
    loop = asyncio.get_event_loop()
    t0 = loop.time()
    while loop.time() - t0 < deadline_s:
        fb = await rt.registry.call("get_skill_feedback", {"skill_goal_id": sid}, poll=True)
        assert fb.ok, fb.error
        if fb.data["status"] != "executing":
            return fb.data
        await asyncio.sleep(0.002)
    raise AssertionError(f"skill {sid} 在 {deadline_s}s 内未到终态")


def test_execute_returns_handle_immediately_without_blocking():
    """核心:execute 立即拿到 skill_goal_id,此时 skill 还没跑完(旧实现这里已经阻塞到终态)。"""
    rt, _ = _rt()

    async def go():
        res = await rt.registry.call("execute_vla_skill", ARGS)
        assert res.ok, res.error
        sid = res.data["skill_goal_id"]
        # 立即查一次:应仍在飞(证明 execute 没有阻塞到终态)
        fb = await rt.registry.call("get_skill_feedback", {"skill_goal_id": sid})
        assert fb.ok and fb.data["status"] == "executing"
        # 终态前取 result → 明确拒绝,而不是阻塞或返回半成品
        r = await rt.registry.call("get_skill_result", {"skill_goal_id": sid})
        assert not r.ok and r.error["code"] == "SKILL_NOT_FINISHED"
        # 收尾:轮询到终态
        term = await _poll_terminal(rt, sid)
        assert term["status"] == "succeeded"

    asyncio.run(go())


def test_cancel_in_flight_terminates_as_canceled():
    """在飞取消 —— 旧的阻塞实现里上层完全没有这个能力。"""
    rt, _ = _rt()

    async def go():
        sid = (await rt.registry.call("execute_vla_skill", ARGS)).data["skill_goal_id"]
        await asyncio.sleep(0.01)                     # 让它跑几步
        c = await rt.registry.call("cancel_skill", {"skill_goal_id": sid})
        assert c.ok and c.data["canceled"] is True
        await _poll_terminal(rt, sid)                  # 等 runtime 收敛
        r = await rt.registry.call("get_skill_result", {"skill_goal_id": sid})
        assert r.ok and r.data["status"] == "failed"
        assert r.data["terminal_reason"] == "canceled"
        assert r.data["code"] == "VLA_CANCELED"
        assert r.data["retriable"] is False            # 取消不是"重试就能好"的失败

    asyncio.run(go())


def test_cancel_after_terminal_returns_false():
    rt, _ = _rt()

    async def go():
        sid = (await rt.registry.call("execute_vla_skill", ARGS)).data["skill_goal_id"]
        await _poll_terminal(rt, sid)
        c = await rt.registry.call("cancel_skill", {"skill_goal_id": sid})
        assert c.ok and c.data["canceled"] is False    # 已终态 → 取消无效(与 nav 语义一致)

    asyncio.run(go())


def test_unknown_skill_goal_is_rejected():
    rt, _ = _rt()

    async def go():
        fb = await rt.registry.call("get_skill_feedback", {"skill_goal_id": "nope"})
        assert not fb.ok and fb.error["code"] == "UNKNOWN_SKILL_GOAL"

    asyncio.run(go())


def test_second_goal_while_active_is_busy():
    rt, _ = _rt()

    async def go():
        await rt.registry.call("execute_vla_skill", ARGS)
        second = await rt.registry.call("execute_vla_skill", ARGS)
        assert not second.ok and second.error["code"] == "SKILL_BUSY"

    asyncio.run(go())


def test_unsafe_scenario_surfaces_unsafe_stop_code():
    """安全停必须以 VLA_UNSAFE_STOP + 不可重试 上浮(Skill Supervisor 据此绝不重试)。"""
    rt, _ = _rt("unsafe")

    async def go():
        sid = (await rt.registry.call("execute_vla_skill", ARGS)).data["skill_goal_id"]
        await _poll_terminal(rt, sid)
        r = await rt.registry.call("get_skill_result", {"skill_goal_id": sid})
        assert r.ok and r.data["status"] == "failed"
        assert r.data["code"] == "VLA_UNSAFE_STOP"
        assert r.data["retriable"] is False
        assert r.data["terminal_reason"].startswith("must_stop")

    asyncio.run(go())


def test_schema_forbids_unknown_param():
    """与 nav 同一门禁路径:未知超参一样被 schema 拒。"""
    rt, _ = _rt()

    async def go():
        res = await rt.registry.call("execute_vla_skill", {**ARGS, "torque": 99})
        assert not res.ok and res.error["code"] == "SCHEMA_VIOLATION"

    asyncio.run(go())


# ---- 复审(D1/D2 post-merge review)回归:实测复现过的缺陷 ----

def test_active_lock_released_even_if_caller_never_polls_again():
    """在飞锁必须由任务自身释放。复审实测:watchdog/poll 失败后 cancel 就不再轮询 →
    _reap 永不触发 → _active 永久占用 → 后续所有 skill goal 恒 SKILL_BUSY(被静默跳过)。"""
    rt, server = _rt()

    async def go():
        sid = (await rt.registry.call("execute_vla_skill", ARGS)).data["skill_goal_id"]
        await rt.registry.call("cancel_skill", {"skill_goal_id": sid})
        # 模拟调用方就此撒手:不再 feedback/result
        for _ in range(200):
            await asyncio.sleep(0.005)
            if server._active is None:
                break
        assert server._active is None, "任务完成后在飞锁必须自动释放(不依赖调用方再轮询)"
        second = await rt.registry.call("execute_vla_skill", ARGS)
        assert second.ok, f"锁泄漏导致后续 skill 被拒:{second.error}"

    asyncio.run(go())


def test_inflight_result_polls_do_not_trip_circuit_breaker():
    """在飞取 result 是调用方【时序】问题,不是工具故障 —— 不得把熔断计数打开,
    否则后续连真正的终态都取不到(复审实测:2 次在飞轮询即熔断)。"""
    rt, _ = _rt()

    async def go():
        sid = (await rt.registry.call("execute_vla_skill", ARGS)).data["skill_goal_id"]
        for _ in range(4):
            r = await rt.registry.call("get_skill_result", {"skill_goal_id": sid})
            assert r.error["code"] == "SKILL_NOT_FINISHED", r.error
        await _poll_terminal(rt, sid)
        final = await rt.registry.call("get_skill_result", {"skill_goal_id": sid})
        assert final.ok, f"在飞轮询后仍必须能取到终态,实得 {final.error}"
        assert final.data["status"] == "succeeded"

    asyncio.run(go())


def test_register_vla_skill_accepts_explicit_server():
    """register_vla_skill(server=X) 用传入的 server 驱动 registry 调用 —— 证明 registry→server 的
    plumbing(RosSkillServer 是同接口的另一实现,其 ROS 行为由容器 smoke 覆盖;两半合起来即
    registry 经 ROS 驱动远端 skill)。"""
    from skill_server import SkillServer  # noqa: E402
    from vla_skill_runtime import VLASkillRuntime  # noqa: E402
    from mock_vla_policy import MockVLAPolicy, PolicyConfig  # noqa: E402
    from safety_shield import SafetyShield  # noqa: E402
    from tabletop_sim import TabletopSim  # noqa: E402

    rt = build_runtime(RunConfig(condition="test", seed=0, fault_specs=[]))

    def factory():
        return VLASkillRuntime(MockVLAPolicy(PolicyConfig(), seed=0),
                               SafetyShield(), TabletopSim())

    my_server = SkillServer(factory)
    returned = register_vla_skill(rt.registry, server=my_server)
    assert returned is my_server, "应返回传入的 server"

    async def go():
        res = await rt.registry.call("execute_vla_skill", ARGS)
        assert res.ok, res.error
        sid = res.data["skill_goal_id"]
        assert my_server._active == sid, "registry 应驱动传入的 server(而非另建 in-process)"
        term = await _poll_terminal(rt, sid)
        assert term["status"] == "succeeded"
        # 独立 postcheck 也走同一 server 的 result.block_grasped
        pc = await rt.registry.call("verify_skill_postcondition", {"skill_goal_id": sid})
        assert pc.ok and pc.data["block_grasped"] is True

    asyncio.run(go())


def test_skillserver_satisfies_protocol():
    """in-process SkillServer 满足 SkillServerProtocol 接口契约(RosSkillServer 的同款断言在容器 smoke)。
    把 register_vla_skill(server=) 依赖的'同接口'从注释升为断言(复审建议)。"""
    from skill_server import SkillServer, SkillServerProtocol

    def _factory():
        from vla_skill_runtime import VLASkillRuntime
        from mock_vla_policy import MockVLAPolicy, PolicyConfig
        from safety_shield import SafetyShield
        from tabletop_sim import TabletopSim
        return VLASkillRuntime(MockVLAPolicy(PolicyConfig(), seed=0), SafetyShield(), TabletopSim())

    assert isinstance(SkillServer(_factory), SkillServerProtocol)
