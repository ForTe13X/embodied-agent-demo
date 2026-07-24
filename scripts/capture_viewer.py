"""前后端联调 + 细粒度截图(用户测试原则:按钮/form/canvas 逐个截,带断言)。

用全局 python 跑(playwright 在全局):
  python scripts/capture_viewer.py
产出:docs/screenshots/*.png + 联调断言报告(stdout)。
"""
from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs" / "screenshots"
PORT = 8788
BASE = f"http://127.0.0.1:{PORT}"
VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"


def wait_ready(timeout=15):
    for _ in range(timeout * 10):
        try:
            with urllib.request.urlopen(f"{BASE}/api/runs", timeout=1) as r:
                if r.status == 200:
                    return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("viewer 后端未就绪")


def seek(page, tick: int):
    page.evaluate(
        "t => { const s = document.getElementById('tick-slider');"
        " s.value = t; s.dispatchEvent(new Event('input')); }", tick)
    page.wait_for_timeout(120)


def load_run(page, condition: str, seed: int, kind: str = "nav"):
    key = f"{kind}:{condition}:{seed}"
    page.select_option("#run-select", key)
    page.click("#load-btn")
    # 等待精确的加载完成信号,避免拿上一个 run 的旧状态断言(联调竞态)
    page.wait_for_function(
        "key => document.body.dataset.loaded === key", arg=key)


def main() -> None:
    # 报告含 ✓ 等非 ASCII;GBK 控制台会 UnicodeEncodeError,强制 UTF-8 stdout
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    SHOTS.mkdir(parents=True, exist_ok=True)
    server = subprocess.Popen(
        [str(VENV_PY), str(ROOT / "viewer" / "serve.py"), "--port", str(PORT)],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    passed = []
    try:
        wait_ready()
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1400, "height": 860})
            page.goto(BASE)

            # ---- 联调断言 1:前端启动即从后端拉到 run 列表(/api/runs) ----
            page.wait_for_function(
                "() => document.getElementById('run-select').options.length > 0")
            n_nav = page.evaluate(
                "() => [...document.querySelectorAll('#run-select option')]"
                ".filter(o => o.value.startsWith('nav:')).length")
            n_comp = page.evaluate(
                "() => [...document.querySelectorAll('#run-select option')]"
                ".filter(o => o.value.startsWith('composite:')).length")
            assert n_nav == 90, f"应有 90 个 nav run,实际 {n_nav}"
            assert n_comp == 4, f"应有 4 个 Phase D composite run,实际 {n_comp}"
            passed.append(f"GET /api/runs → 90 nav + {n_comp} composite ✓")

            # ---- 联调断言 2:加载 nav_blocked/seed0(/api/log)----
            load_run(page, "nav_blocked", 0)
            tick_max = page.evaluate(
                "() => parseInt(document.getElementById('tick-max').textContent)")
            assert tick_max > 30, f"nav_blocked seed0 总 tick 应 >30,实际 {tick_max}"
            passed.append(f"GET /api/log(nav_blocked,0) → tick_max={tick_max} ✓")

            seek(page, 0)
            page.screenshot(path=str(SHOTS / "viewer_full.png"))
            page.locator("#controls").screenshot(
                path=str(SHOTS / "viewer_controls.png"))
            page.locator("#topo-canvas").screenshot(
                path=str(SHOTS / "canvas_t0.png"))

            # ---- 联调断言 3:拖动 slider 到受阻时刻,canvas 画出受阻边 ----
            seek(page, 30)
            blocked_drawn = page.evaluate(
                "() => blockedAt.some(x => x.tick <= 30)")
            assert blocked_drawn, "tick 30 时应已有受阻边"
            passed.append("slider 定位 tick30 → canvas 受阻边(红色虚线)✓")
            page.locator("#topo-canvas").screenshot(
                path=str(SHOTS / "canvas_blocked.png"))
            page.locator("#event-feed").screenshot(
                path=str(SHOTS / "viewer_feed.png"))

            # ---- 联调断言 4:播放按钮状态切换 ----
            page.click("#play-btn")
            label = page.text_content("#play-btn")
            assert "暂停" in label, f"播放后按钮应显示暂停,实际 {label!r}"
            page.click("#play-btn")
            passed.append("播放/暂停按钮状态切换 ✓")

            # ---- 消融 run:违规闪烁 ----
            load_run(page, "ablation_gates_off", 0)
            vt = page.evaluate("() => violationsAt.length && violationsAt[1].tick")
            seek(page, int(vt) + 1)
            vcount = page.text_content("#violation-label")
            assert int(vcount) >= 2, f"违规计数应 ≥2,实际 {vcount}"
            passed.append(f"消融 run 违规计数联动 ✓ (t={vt}, 违规={vcount})")
            page.locator("#topo-canvas").screenshot(
                path=str(SHOTS / "canvas_violation.png"))

            # ---- 低电量 run:电量条变色 ----
            load_run(page, "low_battery", 0)
            seek(page, 12)
            page.locator("#topo-canvas").screenshot(
                path=str(SHOTS / "canvas_battery.png"))
            bat = page.text_content("#battery-label")
            passed.append(f"low_battery seed0 t=12 电量条 ✓ (显示 {bat})")

            # ---- POV 同步面板:有渲染视频的 run 并入三视图并随 tick 同步 ----
            load_run(page, "nav_blocked", 0)
            page.wait_for_function(
                "() => !document.body.classList.contains('no-pov')",
                timeout=10_000)
            seek(page, 30)
            page.wait_for_timeout(400)
            tsync = page.evaluate(
                "() => document.getElementById('pov-video').currentTime")
            assert abs(tsync - (30 + 1) * 5 / 30) < 0.2, f"POV 同步偏差 {tsync}"
            passed.append(f"POV 三视图模式且随 tick 同步 ✓ (t=30 → video {tsync:.2f}s)")
            # 单屏指挥台:整页不出现滚动条
            no_scroll = page.evaluate(
                "() => document.documentElement.scrollHeight <= window.innerHeight + 2")
            assert no_scroll, "布局超出视口,出现页面滚动"
            passed.append("三视图单屏容纳(无页面滚动)✓")
            # 回归:连续播放时 POV 画面必须实际前进(seek 互相中止曾导致卡帧)
            seek(page, 0)
            page.click("#play-btn")
            page.wait_for_timeout(2500)
            page.click("#play-btn")
            adv = page.evaluate(
                "() => document.getElementById('pov-video').currentTime")
            assert adv > 1.0, f"播放 2.5s 后 POV 仍停在 {adv:.2f}s(卡帧回归)"
            passed.append(f"播放中 POV 持续前进 ✓ (2.5s → video {adv:.2f}s)")
            page.screenshot(path=str(SHOTS / "viewer_pov.png"))
            # 无 POV 视频的 run:自动退化为 拓扑 hero + 事件流 双栏
            load_run(page, "nav_unreachable", 0)
            page.wait_for_function(
                "() => document.body.classList.contains('no-pov')",
                timeout=10_000)
            passed.append("无 POV 视频的 run 自动退化双栏布局 ✓")
            page.screenshot(path=str(SHOTS / "viewer_full.png"))

            # ---- 断言 11:Phase D 复合任务 false_grasp —— 独立后置校验否决自报假成功 ----
            load_run(page, "false_grasp", 0, kind="composite")
            page.wait_for_function(
                "() => document.body.classList.contains('composite')",
                timeout=10_000)
            tmax = page.evaluate(
                "() => parseInt(document.getElementById('tick-max').textContent)")
            seek(page, tmax)
            verdict_veto = page.evaluate(
                "() => { const v = document.querySelector('.verdict');"
                " return !!v && v.classList.contains('veto'); }")
            reported = page.evaluate(
                "() => document.querySelector('.vrow .v.claim') !== null")   # 自报成功=claim
            not_held = page.evaluate(
                "() => [...document.querySelectorAll('.vrow .v.bad')]"
                ".some(e => e.textContent.includes('没抓住'))")
            outcome = page.text_content("#outcome-label")
            assert verdict_veto, "false_grasp 应显示『不一致(否决)』判定"
            assert reported and not_held, "应同屏对照:自报成功 vs 独立实测没抓住"
            assert "否决" in outcome, f"终态应体现独立校验否决,实际 {outcome!r}"
            passed.append("Phase D false_grasp:独立稳握校验否决自报『成功』→ 降级 ✓")
            page.locator("#skill-panel").screenshot(
                path=str(SHOTS / "viewer_composite_verify.png"))
            page.screenshot(path=str(SHOTS / "viewer_composite.png"))

            browser.close()
    finally:
        server.terminate()

    print("=== 前后端联调断言(全部通过) ===")
    for line in passed:
        print(" ", line)
    print(f"截图输出:{SHOTS}({len(list(SHOTS.glob('*.png')))} 张)")


if __name__ == "__main__":
    main()
