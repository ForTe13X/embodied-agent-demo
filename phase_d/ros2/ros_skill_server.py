#!/usr/bin/env python3
"""RosSkillServer —— 客户端侧的 skill goal-handle 适配器(D3):把 in-process `SkillServer` 的接口
(send_goal/feedback/cancel/result)实现在**真实 ROS 2 ActionClient** 之上。

意义(codex 评审:宿主 registry 接的仍是 in-process SkillServer):
`register_vla_skill(registry, server=RosSkillServer(...))` 就能让**同一个 Tool Registry**(同一门禁/
熔断/事件日志路径)经 ROS 2 驱动远端 skill —— 传输从"同进程"换到"跨进程 action",registry 一行不改。
这与 Phase B 的 mock⇄rclpy adapter 是同一思路:契约不变,底层可换。

线程模型:ActionClient 挂在专用线程的 MultiThreadedExecutor 上持续 spin;send_goal/feedback/cancel/
result 是**同步**方法,从调用线程(registry 的 asyncio 环)读写 rclpy future 的 done/result。
单在飞(与 SkillServer 一致):一次只放一个 goal。

独立后置校验:世界末态回读 block_grasped 随 Result 过 wire(D3),result() 原样带出,
verify_skill_postcondition 据此判定 —— 与远端 skill 自报的 status 分开来源。

只在容器内(rclpy + 已 source vla_skill_interfaces)运行。
"""
from __future__ import annotations

import threading
import time
from typing import Optional

import rclpy
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

from vla_skill_interfaces.action import ExecuteVLASkill

# 与 in-process skill_server.classify 同表(容器里不导入 embodied_agent,避免 pydantic 依赖)
_FAIL_CODE = {"no_progress": ("VLA_NO_PROGRESS", True), "timeout": ("VLA_TIMEOUT", True),
              "canceled": ("VLA_CANCELED", False)}


class RosSkillServer:
    def __init__(self, *, action_name: str = "execute_vla_skill",
                 contract_version: str = "1.0", node_name: str = "ros_skill_client",
                 connect_timeout_s: float = 10.0):
        self._node = Node(node_name)
        self._client = ActionClient(self._node, ExecuteVLASkill, action_name)
        self._ex = MultiThreadedExecutor(num_threads=2)
        self._ex.add_node(self._node)
        self._spin = threading.Thread(target=self._ex.spin, daemon=True)
        self._spin.start()
        if not self._client.wait_for_server(timeout_sec=connect_timeout_s):
            raise RuntimeError(f"ExecuteVLASkill action server 未在 {connect_timeout_s}s 内上线")
        self._contract_version = contract_version
        self._seq = 0
        self._lock = threading.Lock()
        self._active: Optional[str] = None
        self._h: dict[str, dict] = {}     # sid -> {gh, result_future, feedback, terminal}

    # ---- SkillServer 接口 -------------------------------------------------

    def send_goal(self, goal) -> dict:
        with self._lock:
            if self._active is not None and self._h[self._active]["terminal"] is None:
                return {"error": "busy", "active_goal": self._active}
            self._seq += 1
            sid = f"ros-skill-{self._seq}"
        msg = ExecuteVLASkill.Goal()
        msg.instruction = goal.instruction
        msg.skill_id = getattr(goal, "skill_id", "tabletop_pick") or "tabletop_pick"
        msg.timeout_s = float(getattr(goal, "timeout_s", 8.0) or 8.0)
        msg.policy_contract_version = self._contract_version
        st = {"gh": None, "result_future": None, "feedback": None, "terminal": None}
        self._h[sid] = st
        gh_future = self._client.send_goal_async(
            msg, feedback_callback=lambda m, s=sid: self._on_fb(s, m))
        if not self._wait(gh_future, 15.0):
            st["terminal"] = self._terminal(sid, "failed", "send_timeout", "VLA_RUNTIME_ERROR", False)
            return {"skill_goal_id": sid}
        gh = gh_future.result()
        if not gh.accepted:                         # 如契约版本不符被 REJECT
            st["terminal"] = self._terminal(sid, "failed", "goal_rejected", "SKILL_REJECTED", False)
            return {"skill_goal_id": sid}
        st["gh"] = gh
        st["result_future"] = gh.get_result_async()
        with self._lock:
            self._active = sid
        # 在飞锁必须由【任务自身完成】释放,不能依赖调用方"记得再轮询一次"——否则 watchdog/poll 失败
        # 后取消就不再轮询 → _reap 永不触发 → _active 永久占用 → 后续 goal 恒 busy(复审:与 in-process
        # SkillServer 的 add_done_callback 修复对齐)。_reap 幂等 + 在 _lock 内清 _active,executor 线程调安全。
        st["result_future"].add_done_callback(lambda _f, s=sid: self._reap(s, self._h[s]))
        return {"skill_goal_id": sid}

    def feedback(self, sid: str) -> Optional[dict]:
        st = self._h.get(sid)
        if st is None:
            return None
        self._reap(sid, st)
        if st["terminal"] is not None:
            t = st["terminal"]
            return {"skill_goal_id": sid, "status": t["status"],
                    "terminal_reason": t["terminal_reason"], "steps": t["steps"],
                    "safety_interventions": t["safety_interventions"],
                    "stale_drops": t["stale_drops"]}
        fb = st["feedback"]
        return {"skill_goal_id": sid, "status": "executing", "terminal_reason": None,
                "steps": getattr(fb, "steps", 0), "safety_interventions": getattr(fb, "safety_interventions", 0),
                "stale_drops": getattr(fb, "stale_drops", 0)}

    def result(self, sid: str) -> Optional[dict]:
        st = self._h.get(sid)
        if st is None:
            return None
        self._reap(sid, st)
        return st["terminal"]

    def cancel(self, sid: str) -> bool:
        st = self._h.get(sid)
        if st is None:
            return False
        self._reap(sid, st)
        if st["terminal"] is not None or st["gh"] is None:
            return False
        cf = st["gh"].cancel_goal_async()
        self._wait(cf, 5.0)
        return True

    def shutdown(self):
        try:
            self._ex.shutdown()
            self._node.destroy_node()
        except Exception:
            pass

    # ---- 内部 -------------------------------------------------------------

    def _on_fb(self, sid: str, msg) -> None:
        st = self._h.get(sid)
        if st is not None:
            st["feedback"] = msg.feedback

    def _reap(self, sid: str, st: dict) -> None:
        if st["terminal"] is not None or st["result_future"] is None:
            return
        if not st["result_future"].done():
            return
        wrapped = st["result_future"].result()
        r, status = wrapped.result, wrapped.status
        # 用 action 终态 + Result.code 双证:cancel 走 CANCELED,其余按 Result 字段。
        # cancel 的 status 与 in-process SkillServer 对齐为 "failed"(terminal_reason/code 带取消语义),
        # 保证 register_vla_skill(server=) 契约下两个 server 的 result 字段等价(复审)。
        if status == GoalStatus.STATUS_CANCELED:
            st["terminal"] = self._terminal(sid, "failed", r.terminal_reason or "canceled",
                                            "VLA_CANCELED", False, r)
        else:
            st["terminal"] = self._terminal(sid, r.status, r.terminal_reason,
                                            r.code or None, bool(r.retriable), r)
        with self._lock:
            if self._active == sid:
                self._active = None

    def _terminal(self, sid, status, reason, code, retriable, r=None) -> dict:
        # 键集与 in-process SkillServer._reap 一致(skill_goal_id/inference_calls/elapsed_s 补齐)。
        # 注:inference_calls/elapsed_s 当前不过 wire(Result 消息未带),以 0 兜底 —— 如实,不假装。
        return {"skill_goal_id": sid, "status": status, "terminal_reason": reason,
                "code": code, "retriable": retriable,
                "block_grasped": bool(getattr(r, "block_grasped", False)),
                "steps": int(getattr(r, "steps", 0)),
                "safety_interventions": int(getattr(r, "safety_interventions", 0)),
                "stale_drops": int(getattr(r, "stale_drops", 0)),
                "inference_calls": int(getattr(r, "inference_calls", 0)),
                "elapsed_s": float(getattr(r, "elapsed_s", 0.0))}

    @staticmethod
    def _wait(future, deadline_s: float) -> bool:
        t0 = time.monotonic()
        while not future.done():
            if time.monotonic() - t0 > deadline_s:
                return False
            time.sleep(0.01)
        return True
