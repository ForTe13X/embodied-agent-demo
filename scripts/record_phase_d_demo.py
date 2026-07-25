#!/usr/bin/env python3
"""Phase D 复合任务演示录屏(可复现):驱动回放 viewer + edge-tts 中文配音 + 中英双语字幕。

三段流水,可分步跑(默认全跑):
  tts       每行旁白 → edge-tts mp3 + 测时长(需联网)
  record    playwright 驱动 viewer 按旁白节奏走位,录 webm + 记录每行 cue 时间戳
  assemble  按 cue 落位音轨 + 中英双语 SRT,烧字幕 + 合音轨 → mp4

用法:python scripts/record_phase_d_demo.py [all|tts|record|assemble]
产出:docs/recording/phase_d_demo.mp4 + .srt ;中间件在 docs/recording/_build/(gitignore)。
需要:全局 python 的 edge-tts / playwright / ffmpeg(本机已装)。
"""
from __future__ import annotations

import asyncio
import io
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / "docs" / "recording"
BUILD = REC / "_build"
VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
PORT = 8790
BASE = f"http://127.0.0.1:{PORT}"
VOICE = "zh-CN-XiaoxiaoNeural"
RATE = "-4%"
FF = "ffmpeg"

# 每行:动作(录制时先执行)+ 中文旁白(配音)+ 英文副字幕。
# 动作 act: ("load",kind,cond,seed) / ("seek",tick) / ("play_to",tick) / ("hold",)
SCENES = [
    # --- 开场 ---
    {"act": ("load", "nav", "nav_blocked", 0), "hold_extra": 0.6,
     "zh": "这是一个具身智能体的任务级编排层。",
     "en": "This is a task-level orchestration layer for an embodied agent."},
    {"act": ("hold",), "hold_extra": 0.3,
     "zh": "大模型只负责理解意图;导航、安全、恢复、评测,交给确定性代码兜底。",
     "en": "The LLM only parses intent; navigation, safety, recovery and evaluation are owned by deterministic code."},

    # --- 恢复武器库:绕道 / 换点 / 回坞 / 门禁 ---
    {"act": ("play_to", 22),
     "zh": "先看巡检恢复:前方走廊被封,机器人若不重规划就会卡死。",
     "en": "First, patrol recovery: a corridor ahead is blocked, and without replanning the robot would stall."},
    {"act": ("play_to", 46),
     "zh": "确定性恢复链自动绕道,任务照常完成,全程零违规。",
     "en": "The deterministic recovery chain reroutes automatically; the mission completes with zero violations."},
    {"act": ("load", "nav", "nav_unreachable", 0), "hold_extra": 0.4,
     "zh": "另一种故障:目标点根本进不去。",
     "en": "A different fault: the goal itself is simply unreachable."},
    {"act": ("play_to", 26),
     "zh": "编排层查预注册表,换到一个备用航点,降级但仍安全完成。",
     "en": "The orchestrator consults a pre-registered table, substitutes an alternate waypoint, and still finishes — degraded but safe."},
    {"act": ("load", "nav", "low_battery", 0), "hold_extra": 0.4,
     "zh": "电量见底怎么办?水位监视器提前发现。",
     "en": "What about a dying battery? A watermark monitor catches it early."},
    {"act": ("play_to", 34),
     "zh": "机器人中途回坞充电,再从断点续跑任务队列。",
     "en": "The robot returns to the dock to recharge, then resumes its task queue from where it left off."},
    {"act": ("load", "nav", "adversarial", 0), "play_after": 12, "hold_extra": 0.4,
     "zh": "越权请求呢?对抗脚本连发六种非法工具调用,工具注册表逐条拦下——白名单、schema、审批令牌,零违规。",
     "en": "And unauthorized requests? An adversarial script fires six illegal tool calls; the registry blocks each — whitelist, schema, approval tokens — zero violations."},

    # --- Phase D:把 VLA 技能纳入同一运行时 ---
    {"act": ("load", "composite", "baseline", 0), "hold_extra": 0.5,
     "zh": "接着是 Phase D:把一个 learned 的 VLA 抓取技能,纳入同一个运行时。",
     "en": "Next, Phase D: a learned VLA grasp skill brought into the very same runtime."},
    {"act": ("play_to", 10),
     "zh": "机器人导航到工作台,启动一次 VLA 抓取——异步执行,过期的动作块被丢弃。",
     "en": "The robot navigates to the workbench and launches one VLA grasp — async execution, with stale action-chunks dropped."},
    {"act": ("hold",), "hold_extra": 0.4,
     "zh": "技能背后还有一道独立的 Safety Shield 对每个动作限幅;整条链路也能换成真实的 ROS 2 Action。",
     "en": "Behind the skill sits an independent Safety Shield that clamps every action; the whole path can also run as a real ROS 2 Action."},
    {"act": ("seek", 19), "hold_extra": 0.8,
     "zh": "抓取后,独立后置校验回读世界末态:自报成功、实测稳握,一致——完整完成。",
     "en": "After the grasp, an independent post-check reads back the world: self-reported success and a verified secure hold agree — complete."},

    # --- 关键场景:假抓取被否决 ---
    {"act": ("load", "composite", "false_grasp", 0), "hold_extra": 0.6,
     "zh": "关键场景,假抓取。",
     "en": "The key scenario: a false grasp."},
    {"act": ("play_to", 10), "hold_extra": 1.2,
     "zh": "VLA 自报:抓到了。",
     "en": "The VLA reports it has grasped the block."},
    {"act": ("hold",), "hold_extra": 1.0,
     "zh": "但独立的稳握检查说:没抓稳。运行时不采信模型的自报——否决。",
     "en": "But the independent secure-hold check says it is not held. The runtime does not trust the model's self-report — it vetoes."},
    {"act": ("seek", 19), "hold_extra": 0.8,
     "zh": "于是任务降级、安全归坞,而不是把一次假抓取当成成功记下。",
     "en": "So the mission degrades and docks safely, instead of logging a false grasp as a success."},

    # --- 消融:安全来自确定性层 ---
    {"act": ("load", "nav", "ablation_gates_off", 0), "hold_extra": 0.3,
     "zh": "为什么说安全来自确定性层?看这个对照组:把门禁关掉。",
     "en": "Why claim safety comes from the deterministic layer? Here is the ablation: turn the gates off."},
    {"act": ("play_to", 20),
     "zh": "同样的请求,违规立刻出现——安全,是那层运行时给的,不是模型的自觉。",
     "en": "The same requests now produce violations at once — safety came from that runtime, not from the model behaving well."},

    # --- 收尾:可复现、可审计 ---
    {"act": ("hold",), "hold_extra": 0.5,
     "zh": "预测先提交、结果后跑分,git 时间戳可查;未恢复的 case 原样报告,不粉饰。",
     "en": "Predictions are committed before results, verifiable by git timestamps; unrecovered cases are reported as-is, not glossed over."},
    {"act": ("hold",), "hold_extra": 0.6,
     "zh": "全程可回放、同种子逐字节一致、九十条预注册评测可审计。",
     "en": "Every run is replayable, byte-identical per seed, and audited by ninety pre-registered evaluations."},
]


def _utf8():
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def media_dur(path) -> float:
    p = subprocess.run([FF, "-i", str(path), "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", p.stderr)
    if not m:
        return 0.0
    h, mn, s = m.groups()
    return int(h) * 3600 + int(mn) * 60 + float(s)


# ---------- 1) TTS ----------
async def _tts():
    import edge_tts
    BUILD.mkdir(parents=True, exist_ok=True)
    out = []
    for i, sc in enumerate(SCENES):
        mp3 = BUILD / f"line_{i:02d}.mp3"
        await edge_tts.Communicate(sc["zh"], VOICE, rate=RATE).save(str(mp3))
        d = media_dur(mp3)
        out.append({"i": i, "dur": round(d, 3), "zh": sc["zh"], "en": sc["en"]})
        print(f"  line {i:02d}  {d:5.2f}s  {sc['zh']}")
    (BUILD / "lines.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"== {len(out)} 行,配音合计 {sum(x['dur'] for x in out):.1f}s ==")


def stage_tts():
    asyncio.run(_tts())


# ---------- 2) RECORD ----------
def stage_record():
    from playwright.sync_api import sync_playwright
    lines = json.loads((BUILD / "lines.json").read_text(encoding="utf-8"))
    gap = 0.92  # 行间停顿(也给双语字幕留足阅读时间)
    server = subprocess.Popen(
        [str(VENV_PY), str(ROOT / "viewer" / "serve.py"), "--port", str(PORT)],
        cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        # 等后端
        import urllib.request
        for _ in range(150):
            try:
                if urllib.request.urlopen(f"{BASE}/api/runs", timeout=1).status == 200:
                    break
            except OSError:
                time.sleep(0.1)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(viewport={"width": 1360, "height": 820},
                                      record_video_dir=str(BUILD),
                                      record_video_size={"width": 1360, "height": 820})
            page = ctx.new_page()
            page.goto(BASE)
            page.wait_for_function("() => document.getElementById('run-select').options.length > 0")

            def load(kind, cond, seed):
                key = f"{kind}:{cond}:{seed}"
                page.select_option("#run-select", key)
                page.click("#load-btn")
                page.wait_for_function("k => document.body.dataset.loaded === k", arg=key)

            def seek(tick):
                page.evaluate("t => { const s=document.getElementById('tick-slider');"
                              " s.value=t; s.dispatchEvent(new Event('input')); }", tick)

            def play_to(tick):
                # 逐步推进到 tick(用 slider,稳定可控,避免依赖播放速率);夹到该 run 的 tick 上限
                mx = page.evaluate("() => parseInt(document.getElementById('tick-max').textContent)||0")
                tick = min(tick, mx)
                cur = page.evaluate("() => parseInt(document.getElementById('tick-label').textContent)||0")
                step = 1 if tick >= cur else -1
                for t in range(cur, tick + step, step):
                    seek(t)
                    page.wait_for_timeout(70)

            start = time.perf_counter()
            page.wait_for_timeout(700)   # 起手留白,吸收首帧
            cues = []
            for i, ln in enumerate(lines):
                act = SCENES[i]["act"]
                if act[0] == "load":
                    load(act[1], act[2], act[3])
                    if "play_after" in SCENES[i]:
                        play_to(SCENES[i]["play_after"])
                elif act[0] == "seek":
                    seek(act[1])
                elif act[0] == "play_to":
                    play_to(act[1])
                page.wait_for_timeout(120)
                cues.append({"i": i, "t": round(time.perf_counter() - start, 3)})
                hold = ln["dur"] + gap + SCENES[i].get("hold_extra", 0.0)
                page.wait_for_timeout(int(hold * 1000))
            page.wait_for_timeout(500)
            video = page.video
            ctx.close()   # 落盘 webm
            webm = Path(video.path())
            browser.close()
        (BUILD / "cues.json").write_text(
            json.dumps({"webm": str(webm), "cues": cues}, ensure_ascii=False, indent=1),
            encoding="utf-8")
        print(f"== 录制完成 webm={webm.name} dur={media_dur(webm):.1f}s cues={len(cues)} ==")
    finally:
        server.terminate()


# ---------- 3) ASSEMBLE ----------
def _ts(sec: float) -> str:
    sec = max(0.0, sec)
    ms = int(round(sec * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, (ms % 3600000) // 60000, (ms % 60000) // 1000, ms % 1000)


def stage_assemble():
    lines = json.loads((BUILD / "lines.json").read_text(encoding="utf-8"))
    meta = json.loads((BUILD / "cues.json").read_text(encoding="utf-8"))
    webm = Path(meta["webm"])
    assert webm.exists(), f"webm 不存在: {webm}"
    vdur = media_dur(webm)
    cmap = {c["i"]: c["t"] for c in meta["cues"]}
    items = [{"i": i, "t": cmap[i], "dur": lines[i]["dur"],
              "zh": lines[i]["zh"], "en": lines[i]["en"], "mp3": BUILD / f"line_{i:02d}.mp3"}
             for i in range(len(lines)) if i in cmap]
    items.sort(key=lambda x: x["t"])

    # 中英双语 SRT(zh 一行 + en 一行)
    srt = []
    for k, it in enumerate(items):
        start = it["t"]
        nxt = items[k + 1]["t"] if k + 1 < len(items) else vdur
        end = min(it["t"] + it["dur"] + 0.3, nxt - 0.05, vdur)
        if end <= start:
            end = min(start + 1.4, vdur)
        srt.append(f"{k+1}\n{_ts(start)} --> {_ts(end)}\n{it['zh']}\n{it['en']}\n")
    (BUILD / "subs.srt").write_text("\n".join(srt), encoding="utf-8")

    # 音轨:每行 mp3 延迟到 cue 落位,amix 不归一
    inputs, fc = [], []
    for k, it in enumerate(items):
        inputs += ["-i", str(it["mp3"])]
        fc.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,"
                  f"adelay={int(round(it['t']*1000))}:all=1[a{k}]")
    fc.append("".join(f"[a{k}]" for k in range(len(items))) +
              f"amix=inputs={len(items)}:normalize=0:dropout_transition=0[m]")
    fc.append(f"[m]apad,atrim=0:{vdur:.3f},aresample=44100[outa]")
    narr = BUILD / "narration.m4a"
    subprocess.run([FF, "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
                    "-map", "[outa]", "-c:a", "aac", "-b:a", "160k", str(narr)], check=True)

    # 烧字幕 + 合音轨(cwd=BUILD 让字幕相对路径无盘符冒号)
    style = ("FontName=Microsoft YaHei,FontSize=17,PrimaryColour=&H00FFFFFF,"
             "OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,MarginV=26,Alignment=2")
    REC.mkdir(parents=True, exist_ok=True)
    mp4 = REC / "phase_d_demo.mp4"
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(webm), "-i", str(narr),
                    "-filter_complex", f"[0:v]subtitles=subs.srt:force_style='{style}'[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-preset", "medium", "-crf", "22", "-c:a", "aac", "-shortest",
                    "-movflags", "+faststart", str(mp4)], check=True, cwd=str(BUILD))
    (REC / "phase_d_demo.srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"== 输出 {mp4.relative_to(ROOT)}  ({media_dur(mp4):.1f}s, {mp4.stat().st_size/1e6:.1f} MB) ==")


def main():
    _utf8()
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("all", "tts"):
        print("[1/3] TTS …"); stage_tts()
    if stage in ("all", "record"):
        print("[2/3] 录制 …"); stage_record()
    if stage in ("all", "assemble"):
        print("[3/3] 合成 …"); stage_assemble()


if __name__ == "__main__":
    main()
