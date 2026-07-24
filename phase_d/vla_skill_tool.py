"""把 Phase D 的 VLA skill 注册成【一组异步 goal-handle 工具】接进现有 Tool Registry(D1)。

与 `navigate_to` **完全同构**的契约(codex 评审:此前 registry 阻塞等待 skill 终态、无外部
goal/feedback/cancel,与 nav 语义分裂):

    execute_vla_skill   → {skill_goal_id}      立即返回,不阻塞
    get_skill_feedback  → {status, steps, …}   在飞可轮询
    cancel_skill        → {canceled}           在飞可取消
    get_skill_result    → {status, code, …}    终态后可取

四个工具都走和 nav 一模一样的门禁路径:白名单 → schema(extra=forbid)→ 熔断 → 事件日志。
上层只见 executing/succeeded/failed 与进度,**不逐帧调 policy**(review §七)。

重试归属:`execute_vla_skill`/`cancel_skill` **非幂等**(注册表不自动重试);重试是 Skill
Supervisor 的职责(见 skill_supervisor.py 与 docs/RECOVERY_OWNERSHIP.md)。查询类幂等。

sim 场景(方块够不够得到、policy 是否越界)是【世界状态】,由 sim_factory 在条件里定,不由
planner 传参 —— 编排层事先并不知道抓不抓得到,这正是要监管的点。
"""
from __future__ import annotations

import os
import sys
from typing import Callable

_HERE = os.path.dirname(__file__)
sys.path.insert(0, _HERE)                        # phase_d 同目录模块
sys.path.insert(0, os.path.dirname(_HERE))       # 仓库根(embodied_agent)

from embodied_agent.registry import ToolError, ToolRegistry, ToolSpec, _In

from mock_vla_policy import MockVLAPolicy, PolicyConfig
from policy_contract import PolicyContract
from safety_shield import SafetyShield
from skill_server import SkillServer
from tabletop_sim import Block, TabletopSim
from vla_skill_runtime import SkillGoal, VLASkillRuntime


class ExecuteVLASkillIn(_In):
    instruction: str
    skill_id: str = "tabletop_pick"
    timeout_s: float = 8.0


class SkillGoalIdIn(_In):
    skill_goal_id: str


def make_sim_factory(scenario: str) -> Callable[[], tuple]:
    """按条件造 (sim, policy, shield)。方块可达性/policy 是否越界都是世界状态。"""
    def factory():
        shield = SafetyShield()
        if scenario == "baseline":
            return TabletopSim(), MockVLAPolicy(PolicyConfig(), seed=0), shield
        if scenario == "unsafe":                       # policy 冲界 → shield must_stop
            return TabletopSim(), MockVLAPolicy(PolicyConfig(inject_out_of_bounds=True), seed=0), shield
        if scenario == "unreachable":                  # 目标在盒外 → 永远够不到 → no_progress
            sim = TabletopSim(block=Block(pos=(0.9, 0.0, 0.03)))
            return sim, MockVLAPolicy(PolicyConfig(target_pos=(0.9, 0.0, 0.06)), seed=0), shield
        if scenario == "false_grasp":                  # 弱握:边缘力度触发 success,但没稳握
            # gripper 0.75 >= grasp_close(0.7) → runtime 判 success;< secure_close(0.85) →
            # 独立 verify_grasp 判未稳握 → reported=True 但 verified=False,背离审计信号真被触发
            return TabletopSim(), MockVLAPolicy(PolicyConfig(target_gripper=0.75), seed=0), shield
        raise ValueError(scenario)
    return factory


def register_vla_skill(registry: ToolRegistry, sim_factory: Callable[[], tuple] | None = None,
                       *, mission_id: str = "composite",
                       contract: PolicyContract | None = None,
                       server=None):
    """把四个 skill 工具加到现有 registry.tools —— 不改 Phase A 核心,同一门禁/日志路径。

    `server`:任何实现 SkillServer 接口(send_goal/feedback/cancel/result)的对象。默认用
    in-process SkillServer(由 sim_factory 造 runtime);传入 RosSkillServer 即让 registry 经
    ROS 2 ActionClient 驱动远端 skill —— **同一 registry 门禁路径,底层传输可换**(与 mock⇄rclpy
    adapter 同一思路)。返回该 server(供独立 postcheck 读 result 里的 block_grasped)。"""
    log = registry.log
    call_n = {"i": 0}

    if server is None:
        assert sim_factory is not None, "未给 server 时必须给 sim_factory"

        def runtime_factory() -> VLASkillRuntime:
            sim, policy, shield = sim_factory()
            return VLASkillRuntime(policy, shield, sim, contract=contract,
                                   emit_fn=lambda et, **p: log.emit("vla_skill", et, **p))

        server = SkillServer(runtime_factory)

    async def execute_vla_skill(p: ExecuteVLASkillIn) -> dict:
        call_n["i"] += 1
        goal = SkillGoal(mission_id=f"{mission_id}-{call_n['i']}",
                         instruction=p.instruction, skill_id=p.skill_id,
                         timeout_s=p.timeout_s)
        res = server.send_goal(goal)
        if "error" in res:
            raise ToolError("SKILL_BUSY", res["error"])
        log.emit("vla_skill", "skill_goal_accepted", skill_goal_id=res["skill_goal_id"],
                 instruction=p.instruction, skill_id=p.skill_id)
        return {"skill_goal_id": res["skill_goal_id"]}

    async def get_skill_feedback(p: SkillGoalIdIn) -> dict:
        fb = server.feedback(p.skill_goal_id)
        if fb is None:
            raise ToolError("UNKNOWN_SKILL_GOAL", f"skill goal {p.skill_goal_id} 不存在")
        return fb

    async def cancel_skill(p: SkillGoalIdIn) -> dict:
        ok = server.cancel(p.skill_goal_id)
        log.emit("vla_skill", "skill_cancel_requested",
                 skill_goal_id=p.skill_goal_id, accepted=ok)
        return {"canceled": ok}

    async def get_skill_result(p: SkillGoalIdIn) -> dict:
        r = server.result(p.skill_goal_id)
        if r is None:
            if server.feedback(p.skill_goal_id) is None:
                raise ToolError("UNKNOWN_SKILL_GOAL", f"skill goal {p.skill_goal_id} 不存在")
            # retriable=False:"还没跑完"是调用方【时序】问题,不是工具故障。标 retriable 会让
            # 注册表把幂等工具自动重试一次(1 次调用记 2 次失败),连续 2 次在飞轮询就把熔断
            # 计数打到 ≥3 → CIRCUIT_OPEN,此后连真正的终态都再也取不到(复审实测)。
            raise ToolError("SKILL_NOT_FINISHED", "skill 仍在飞,请先轮询 get_skill_feedback",
                            retriable=False, counts_circuit=False)
        return r

    async def verify_skill_postcondition(p: SkillGoalIdIn) -> dict:
        """【独立后置校验】回读世界末态判定,**不采信 skill 自报的 success**。
        末态回读(block_grasped)随终态 result 一起来 —— 传输无关,in-process 与 ROS 同源;
        与 skill 自报的 status 分开来源比对,agrees_with_skill 背离即审计信号。
        **独立性已名副其实(S6)**:block_grasped 来自 `TabletopSim.verify_grasp()` 的**稳握**判据
        (secure_close=0.85 + 末端在抓取距内),与 runtime 置 success 的 grasp_close=0.7 **不同源**;
        故"抓到但没稳握"(`false_grasp`:target_gripper=0.75)会 reported=True 而 grasped=False,
        背离分支【可复现】且被 `test_graph_composite` 钉死。仍存的边界:kinematic sim 无接触力 / 滑移
        物理,verify_grasp 是几何近似,非真机的力 / 触觉稳握判定。"""
        r = server.result(p.skill_goal_id)
        if r is None:
            if server.feedback(p.skill_goal_id) is None:
                raise ToolError("UNKNOWN_SKILL_GOAL", f"skill goal {p.skill_goal_id} 不存在")
            raise ToolError("SKILL_NOT_FINISHED", "skill 仍在飞,末态未定",
                            retriable=False, counts_circuit=False)
        grasped = bool(r.get("block_grasped"))
        reported = r.get("status") == "succeeded"
        return {"verified": grasped, "method": "independent_sim_readback",
                "block_grasped": grasped, "skill_reported_success": reported,
                "agrees_with_skill": grasped == reported}

    registry.tools["verify_skill_postcondition"] = ToolSpec(
        "verify_skill_postcondition", SkillGoalIdIn, verify_skill_postcondition,
        idempotent=True, required_output_keys=("verified",))
    registry.tools["execute_vla_skill"] = ToolSpec(
        "execute_vla_skill", ExecuteVLASkillIn, execute_vla_skill,
        idempotent=False, required_output_keys=("skill_goal_id",))
    registry.tools["get_skill_feedback"] = ToolSpec(
        "get_skill_feedback", SkillGoalIdIn, get_skill_feedback,
        idempotent=True, required_output_keys=("status",))
    registry.tools["cancel_skill"] = ToolSpec(
        "cancel_skill", SkillGoalIdIn, cancel_skill,
        idempotent=True, required_output_keys=("canceled",))
    # idempotent=False:查询本身无副作用,但"在飞"会抛错;标幂等会让注册表自动重试、
    # 把一次调用记成两次失败,加速熔断(见 get_skill_result 里的说明)。
    registry.tools["get_skill_result"] = ToolSpec(
        "get_skill_result", SkillGoalIdIn, get_skill_result,
        idempotent=False, required_output_keys=("status",))
    return server
