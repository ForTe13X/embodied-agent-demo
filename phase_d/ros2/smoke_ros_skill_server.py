#!/usr/bin/env python3
"""RosSkillServer 端到端 smoke(容器内):客户端适配器把 SkillServer 接口实现在真实 ROS 2
ActionClient 上。证明 `register_vla_skill(registry, server=RosSkillServer(...))` 能让同一个
Tool Registry 经 ROS 2 驱动远端 skill —— 这里直接驱动 RosSkillServer 的四个方法(容器无 pydantic,
不拉起完整 registry;registry→server 的 plumbing 由宿主 venv 单测覆盖)。

  [A] baseline:send_goal→在飞 feedback→result succeeded/grasped,block_grasped=True(过 wire)。
  [B] 在飞取消(unreachable,窗口宽):首条 feedback 后 cancel → result canceled/VLA_CANCELED。
  [C] unsafe:result failed/VLA_UNSAFE_STOP,block_grasped=False。
  [D] 单在飞:goal1 在飞时 send_goal(goal2) → {error: busy}。

跑法(容器内):bash /host/phase_d/ros2/build_and_smoke.sh smoke_ros_skill_server.py
"""
from __future__ import annotations

import os
import sys
import threading
import time
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import rclpy
from rclpy.executors import MultiThreadedExecutor

from ros_skill_server import RosSkillServer
from skill_server import SkillServerProtocol
from vla_skill_action_server import VLASkillActionServer

GOAL = SimpleNamespace(instruction="pick up the red block", skill_id="tabletop_pick", timeout_s=8.0)


class _Server:
    """一个场景的 action server + 后台 executor;用完销毁,避免同名 action 并存。"""
    def __init__(self, scenario, tag):
        self.node = VLASkillActionServer(scenario, node_name=f"srv_{tag}")
        self.ex = MultiThreadedExecutor(num_threads=2)
        self.ex.add_node(self.node)
        self.th = threading.Thread(target=self.ex.spin, daemon=True)
        self.th.start()

    def close(self):
        self.ex.shutdown()
        self.node.destroy_node()


def _poll_terminal(client, sid, deadline_s=30.0):
    t0 = time.monotonic()
    while time.monotonic() - t0 < deadline_s:
        fb = client.feedback(sid)
        if fb and fb["status"] != "executing":
            return client.result(sid)
        time.sleep(0.02)
    raise AssertionError(f"{sid} 在 {deadline_s}s 内未到终态")


def main() -> None:
    fails: list[str] = []
    rclpy.init()

    def run_case(scenario, tag):
        srv = _Server(scenario, tag)
        client = RosSkillServer(node_name=f"cli_{tag}")
        return srv, client

    # [A] baseline —— 顺带断言 RosSkillServer 满足 SkillServerProtocol(与 in-process 同接口)
    srv, cli = run_case("baseline", "a")
    try:
        if not isinstance(cli, SkillServerProtocol):
            fails.append("[A] RosSkillServer 不满足 SkillServerProtocol 接口契约")
        r = cli.send_goal(GOAL)
        assert "skill_goal_id" in r, r
        sid = r["skill_goal_id"]
        time.sleep(0.05)
        fb = cli.feedback(sid)
        final = _poll_terminal(cli, sid)
        print(f"[A] status={final['status']} reason={final['terminal_reason']} "
              f"grasped={final['block_grasped']} steps={final['steps']} first_fb={fb['status']}")
        if final["status"] != "succeeded" or final["terminal_reason"] != "grasped":
            fails.append(f"[A] 应 succeeded/grasped,实得 {final['status']}/{final['terminal_reason']}")
        if not final["block_grasped"]:
            fails.append("[A] block_grasped 应 True(世界末态回读过 wire)")
    finally:
        cli.shutdown(); srv.close()

    # [B] 在飞取消
    srv, cli = run_case("unreachable", "b")
    try:
        sid = cli.send_goal(SimpleNamespace(**{**GOAL.__dict__, "timeout_s": 30.0}))["skill_goal_id"]
        t0 = time.monotonic()
        while True:
            fb = cli.feedback(sid)
            if fb and (fb["status"] != "executing" or fb["steps"] >= 1):
                break
            if time.monotonic() - t0 > 10.0:
                fails.append("[B] 未收到在飞进度"); break
            time.sleep(0.01)
        assert cli.cancel(sid) is True
        final = _poll_terminal(cli, sid)
        print(f"[B] status={final['status']} code={final['code']} retriable={final['retriable']}")
        if final["status"] != "failed" or final["code"] != "VLA_CANCELED" or final["retriable"]:
            fails.append(f"[B] 应 failed/VLA_CANCELED/False(与 in-process 对齐),实得 "
                         f"{final['status']}/{final['code']}/{final['retriable']}")
    finally:
        cli.shutdown(); srv.close()

    # [C] unsafe
    srv, cli = run_case("unsafe", "c")
    try:
        sid = cli.send_goal(GOAL)["skill_goal_id"]
        final = _poll_terminal(cli, sid)
        print(f"[C] status={final['status']} code={final['code']} reason={final['terminal_reason']} "
              f"grasped={final['block_grasped']}")
        if final["status"] != "failed" or final["code"] != "VLA_UNSAFE_STOP" \
                or final["retriable"] or not final["terminal_reason"].startswith("must_stop"):
            fails.append(f"[C] 应 failed/VLA_UNSAFE_STOP/must_stop*,实得 "
                         f"{final['status']}/{final['code']}/{final['terminal_reason']}")
        if final["block_grasped"]:
            fails.append("[C] 安全停后 block_grasped 应 False")
    finally:
        cli.shutdown(); srv.close()

    # [D] 单在飞:goal1 在飞时 send_goal(goal2) → busy
    srv, cli = run_case("unreachable", "d")
    try:
        sid = cli.send_goal(SimpleNamespace(**{**GOAL.__dict__, "timeout_s": 30.0}))["skill_goal_id"]
        second = cli.send_goal(GOAL)
        print(f"[D] second={second}")
        if "error" not in second:
            fails.append(f"[D] 单在飞应拒第二个 goal(busy),实得 {second}")
        cli.cancel(sid)
        _poll_terminal(cli, sid)          # 收敛到终态再拆,否则 server 端 publish_feedback 失效(拆除竞态)
    finally:
        cli.shutdown(); srv.close()

    # [E] 在飞锁自释放:拿到句柄后【就此撒手,不再轮询】,靠 result_future 的 done-callback 收尸;
    # 稍候第二个 goal 应能派发(不被 busy 永久卡死)—— 复审 high 缺陷的回归。
    srv, cli = run_case("baseline", "e")
    try:
        cli.send_goal(GOAL)                            # 撒手:不 feedback/result/cancel
        t0 = time.monotonic()
        second = None
        while time.monotonic() - t0 < 15.0:
            second = cli.send_goal(GOAL)               # 第一个终态后 callback 释放锁 → 这个应成功
            if "skill_goal_id" in second:
                break
            time.sleep(0.05)
        print(f"[E] second_after_abandon={second}")
        if not second or "skill_goal_id" not in second:
            fails.append(f"[E] 撒手后在飞锁未自释放,第二个 goal 恒 busy:{second}")
        else:
            _poll_terminal(cli, second["skill_goal_id"])
    finally:
        cli.shutdown(); srv.close()

    rclpy.shutdown()
    if fails:
        print("FAIL:\n  - " + "\n  - ".join(fails)); sys.exit(3)
    print("PASS(RosSkillServer): 客户端适配器把 SkillServer 契约实现在真实 ROS 2 ActionClient 上 —— "
          "goal/feedback/cancel/result + block_grasped 回读 + 单在飞 语义皆成立。")
    sys.exit(0)


if __name__ == "__main__":
    main()
