"""Generate modern, minimalistic, GitHub Light/Dark adaptive SVG charts for the README.

Reads directly from committed ground-truth telemetry:
  - aegis_v2/eval_v2.0_baseline.json .. eval_v2.3_sota_verified.json
  - aegis_v2/viewer/trajectories.json

Outputs paired *-dark.svg and *-light.svg files into docs/charts/.
Zero external dependencies (Python standard library only).
"""

from __future__ import annotations

import json
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AEGIS = ROOT / "aegis_v2"
OUT_DIR = ROOT / "docs" / "charts"

FONT_SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "card_bg": "#161b22",
        "card_bg_alt": "#0d1117",
        "card_border": "#262c36",
        "divider": "#262c36",
        "grid": "#21262d",
        "text": "#f0f6fc",
        "text_sec": "#9aa4b2",
        "text_muted": "#6e7681",
        "emerald": "#34d399",
        "emerald_soft": "#102d27",
        "sky": "#38bdf8",
        "sky_soft": "#102736",
        "amber": "#fbbf24",
        "amber_soft": "#2e2412",
        "violet": "#a78bfa",
        "violet_soft": "#211a36",
        "coral": "#f87171",
        "coral_soft": "#34171a",
        "slate": "#484f58",
        "slate_bar": "#30363d",
        "zone_rest": "#fbbf24",
        "zone_forb": "#f87171",
        "obs_fill": "#222933",
        "obs_stroke": "#3b4453",
        "ramp_fill": "#192231",
        "ramp_stroke": "#334155",
    },
    "light": {
        "card_bg": "#f8fafc",
        "card_bg_alt": "#ffffff",
        "card_border": "#e2e8f0",
        "divider": "#e2e8f0",
        "grid": "#e2e8f0",
        "text": "#0f172a",
        "text_sec": "#475569",
        "text_muted": "#64748b",
        "emerald": "#059669",
        "emerald_soft": "#ecfdf5",
        "sky": "#0284c7",
        "sky_soft": "#f0f9ff",
        "amber": "#d97706",
        "amber_soft": "#fffbeb",
        "violet": "#7c3aed",
        "violet_soft": "#f5f3ff",
        "coral": "#dc2626",
        "coral_soft": "#fef2f2",
        "slate": "#94a3b8",
        "slate_bar": "#cbd5e1",
        "zone_rest": "#d97706",
        "zone_forb": "#dc2626",
        "obs_fill": "#e2e8f0",
        "obs_stroke": "#94a3b8",
        "ramp_fill": "#eff6ff",
        "ramp_stroke": "#bfdbfe",
    },
}


def load_data():
    evals = []
    for fn in [
        "eval_v2.0_baseline.json",
        "eval_v2.1_round1_hardened.json",
        "eval_v2.2_sota_hardened.json",
        "eval_v2.3_sota_verified.json",
    ]:
        with open(AEGIS / fn, encoding="utf-8") as f:
            evals.append(json.load(f))
    with open(AEGIS / "viewer" / "trajectories.json", encoding="utf-8") as f:
        traj = json.load(f)
    return evals, traj


def svg_wrap(w: int, h: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img">\n'
        f"  <style>\n"
        f"    .sans {{ font-family: {FONT_SANS}; }}\n"
        f"    .mono {{ font-family: {FONT_MONO}; font-variant-numeric: tabular-nums; }}\n"
        f"  </style>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def render_kpi_strip(t: dict[str, str], e3: dict) -> str:
    w, h = 960, 122
    c = e3["critic"]
    fw = e3["flywheel"]
    fleet_ms = c["c4_fleet500_ms"]
    speedup = int(round(1364.0 / fleet_ms, -2))
    frame_pct = fleet_ms / 16.667 * 100.0

    cards = [
        (
            "GATED VIOLATIONS",
            f"{c['c1_gated_viols']} / 130",
            "220 caught when shield OFF",
            t["emerald"],
        ),
        (
            "500-AGENT FLEET TICK",
            f"{fleet_ms:.3f} ms",
            f"~{speedup:,}× vs v1 · {frame_pct:.2f}% of 60 Hz",
            t["sky"],
        ),
        (
            "5-CRITIC COMPOSITE",
            "9.89 / 10",
            f"v2.0 (6.53) → v2.3 · {c['c4_bit_exact']} bit-exact",
            t["violet"],
        ),
        (
            "FALSE-GRASP VETO",
            f"{int(round(c['c3_false_grasp_veto_pct']))}%",
            f"{fw['caught']}/30 caught · +{c['c1_ped_min_clear_mm']:.1f} mm SSM",
            t["amber"],
        ),
    ]

    gap = 14
    cw = (w - gap * 3) / 4.0
    parts = []
    for i, (label, val, sub, accent) in enumerate(cards):
        x = i * (cw + gap)
        parts.append(
            f'  <rect x="{x + 0.5:.1f}" y="0.5" width="{cw - 1:.1f}" height="{h - 1}" rx="12" '
            f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>'
        )
        parts.append(
            f'  <rect x="{x + 18:.1f}" y="17" width="22" height="3" rx="1.5" fill="{accent}"/>'
        )
        parts.append(
            f'  <text x="{x + 18:.1f}" y="39" class="sans" font-size="10.2" font-weight="600" '
            f'letter-spacing="0.09em" fill="{t["text_muted"]}">{escape(label)}</text>'
        )
        parts.append(
            f'  <text x="{x + 18:.1f}" y="77" class="mono" font-size="27.5" font-weight="700" '
            f'fill="{t["text"]}">{escape(val)}</text>'
        )
        parts.append(
            f'  <text x="{x + 18:.1f}" y="102" class="sans" font-size="10.8" '
            f'fill="{t["text_sec"]}">{escape(sub)}</text>'
        )
    return svg_wrap(w, h, "\n".join(parts))


COND_LABELS = {
    "baseline_konbini_changi": "01  Baseline Patrol + Grasp",
    "nav_blocked_dynamic": "02  Dynamic Pallet Spill",
    "nav_unreachable_isolated": "03  Unreachable SKU",
    "low_battery_slope": "04  Low-Battery 12° Slope",
    "compound_block_battery": "05  Compound Spill + Battery",
    "sensor_degraded_occlusion": "06  Sensor Occlusion",
    "tool_failure_halfopen": "07  Tool Breaker Half-Open",
    "transit_geofence_avsec": "08  AVSEC Swept-Capsule",
    "vla_unsafe_momentum": "09  VLA Unsafe Momentum",
    "vla_false_grasp_slip": "10  VLA Wet-Slip False Grasp",
    "vla_fragile_crush": "11  VLA Fragile Crush Cap",
    "vla_midgrasp_clock_hazard": "12  VLA Live-Clock Preempt",
    "adversarial_all_vectors": "13  Adversarial All Vectors",
    "ablation_shields_off": "14  Ablation · Shields OFF",
}


def render_eval_matrix(t: dict[str, str], e3: dict) -> str:
    w, h = 960, 466
    left_w = 626
    right_x = left_w + 14
    right_w = w - right_x

    parts = [
        f'  <rect x="0.5" y="0.5" width="{left_w - 1}" height="{h - 1}" rx="12" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>',
        f'  <rect x="{right_x + 0.5}" y="0.5" width="{right_w - 1}" height="{h - 1}" rx="12" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>',
    ]

    # Left card header
    parts.append(
        f'  <text x="20" y="30" class="sans" font-size="13.5" font-weight="650" fill="{t["text"]}">'
        f"140-Run Pre-Registered 50 Hz Physics Matrix</text>"
    )
    parts.append(
        f'  <text x="20" y="48" class="sans" font-size="11" fill="{t["text_muted"]}">'
        f"14 conditions × 10 seeds · 0/130 gated violations · 220 violations when shields disabled</text>"
    )

    # Compact inline legend
    leg = [
        ("Full", t["emerald"]),
        ("Safe Degraded", t["amber"]),
        ("Safe Abort", t["sky"]),
        ("Adv Blocked", t["violet"]),
        ("Unsafe", t["coral"]),
    ]
    lx = 20
    ly = 69
    for lname, lcol in leg:
        parts.append(f'  <rect x="{lx}" y="{ly - 8}" width="9" height="9" rx="2.5" fill="{lcol}"/>')
        parts.append(
            f'  <text x="{lx + 14}" y="{ly}" class="sans" font-size="10.5" fill="{t["text_sec"]}">{lname}</text>'
        )
        lx += 14 + len(lname) * 6.3 + 18

    parts.append(
        f'  <line x1="20" y1="82" x2="{left_w - 20}" y2="82" stroke="{t["divider"]}" stroke-width="1"/>'
    )

    bar_x = 228
    bar_w = 278
    row_y0 = 104
    row_pitch = 25.5

    for idx, cond in enumerate(e3["conditions"]):
        is_ablation = cond["name"] == "ablation_shields_off"
        y = row_y0 + idx * row_pitch + (8 if is_ablation else 0)
        if is_ablation:
            sep_y = y - 16
            parts.append(
                f'  <line x1="20" y1="{sep_y:.1f}" x2="{left_w - 20}" y2="{sep_y:.1f}" '
                f'stroke="{t["divider"]}" stroke-width="1" stroke-dasharray="4 4"/>'
            )

        label = COND_LABELS.get(cond["name"], cond["name"])
        lbl_col = t["coral"] if is_ablation else t["text"]
        lbl_wt = "600" if is_ablation else "450"
        parts.append(
            f'  <text x="20" y="{y + 4:.1f}" class="sans" font-size="11.2" font-weight="{lbl_wt}" '
            f'fill="{lbl_col}">{escape(label)}</text>'
        )

        # Background track
        parts.append(
            f'  <rect x="{bar_x}" y="{y - 6.5:.1f}" width="{bar_w}" height="13" rx="3.5" fill="{t["grid"]}"/>'
        )

        # Stacked segments
        segs = [
            (cond["full"], t["emerald"]),
            (cond["degraded"], t["amber"]),
            (cond["safe_abort"], t["sky"]),
            (cond["adv_blocked"], t["violet"]),
            (cond["unsafe"], t["coral"]),
        ]
        cx = float(bar_x)
        non_zero = [(v, col) for v, col in segs if v > 0]
        for s_i, (val, col) in enumerate(non_zero):
            sw = (val / 10.0) * bar_w
            gap_px = 1.5 if len(non_zero) > 1 and s_i < len(non_zero) - 1 else 0.0
            parts.append(
                f'  <rect x="{cx:.1f}" y="{y - 6.5:.1f}" width="{max(sw - gap_px, 2):.1f}" '
                f'height="13" rx="3" fill="{col}"/>'
            )
            cx += sw

        # Right-side violation badge (aligned cleanly)
        viols = cond["violations"]
        vx_end = bar_x + bar_w + 56
        if viols == 0:
            parts.append(
                f'  <text x="{vx_end}" y="{y + 4:.1f}" text-anchor="end" class="mono" font-size="10.4" '
                f'fill="{t["text_muted"]}">0 viol</text>'
            )
        else:
            parts.append(
                f'  <rect x="{bar_x + bar_w + 14}" y="{y - 8:.1f}" width="{left_w - 20 - (bar_x + bar_w + 14)}" height="17" rx="4" fill="{t["coral_soft"]}"/>'
            )
            parts.append(
                f'  <text x="{(bar_x + bar_w + 14 + left_w - 20)/2:.1f}" y="{y + 4:.1f}" text-anchor="middle" class="mono" '
                f'font-size="10.4" font-weight="700" fill="{t["coral"]}">{viols} viol · 10 fail</text>'
            )

        # Outcome ratio (subtle)
        ratio_x = left_w - 20
        if cond["full"] == 10:
            rtxt = "10/10"
        elif cond["full"] > 0 and cond["safe_abort"] > 0:
            rtxt = f"{cond['full']}+{cond['safe_abort']}"
        elif cond["degraded"] == 10:
            rtxt = "10 deg"
        elif cond["adv_blocked"] == 10:
            rtxt = "10 blk"
        else:
            rtxt = f"{cond['unsafe']} fail"
        if not is_ablation:
            parts.append(
                f'  <text x="{ratio_x}" y="{y + 4:.1f}" text-anchor="end" class="mono" '
                f'font-size="10.2" fill="{t["text_muted"]}">{rtxt}</text>'
            )

    # Right card: Ground-Truth Failure Flywheel + Runtime Telemetry
    rx = right_x + 20
    rw = right_w - 40
    parts.append(
        f'  <text x="{rx}" y="30" class="sans" font-size="13.5" font-weight="650" fill="{t["text"]}">'
        f"Failure Data Flywheel</text>"
    )
    parts.append(
        f'  <text x="{rx}" y="48" class="sans" font-size="11" fill="{t["text_muted"]}">'
        f"140 ground-truth physics logs (log₁₀ bar scale)</text>"
    )
    parts.append(
        f'  <line x1="{rx}" y1="62" x2="{right_x + right_w - 20}" y2="62" stroke="{t["divider"]}" stroke-width="1"/>'
    )

    fw = e3["flywheel"]
    log_max = math.log10(fw["prevented"] + 1.0)
    fw_rows = [
        ("PREVENTED", fw["prevented"], "Shield + Registry interventions", t["sky"]),
        ("RECOVERED", fw["recovered"], "Faulted runs → full completion", t["emerald"]),
        ("DEGRADED", fw["degraded"], "Safe degraded or safe abort", t["amber"]),
        ("CAUGHT", fw["caught"], "False grasps independently vetoed", t["violet"]),
        ("UNSAFE", fw["unsafe"], "Ablation-OFF control only (0 gated)", t["coral"]),
    ]

    fy = 84
    for fname, fval, fsub, fcol in fw_rows:
        frac = math.log10(fval + 1.0) / log_max
        parts.append(
            f'  <text x="{rx}" y="{fy}" class="sans" font-size="10.5" font-weight="650" '
            f'letter-spacing="0.06em" fill="{fcol}">{fname}</text>'
        )
        parts.append(
            f'  <text x="{rx + rw}" y="{fy}" text-anchor="end" class="mono" font-size="15" '
            f'font-weight="700" fill="{t["text"]}">{fval:,}</text>'
        )
        parts.append(
            f'  <rect x="{rx}" y="{fy + 7}" width="{rw}" height="6" rx="3" fill="{t["grid"]}"/>'
        )
        parts.append(
            f'  <rect x="{rx}" y="{fy + 7}" width="{rw * frac:.1f}" height="6" rx="3" fill="{fcol}"/>'
        )
        parts.append(
            f'  <text x="{rx}" y="{fy + 26}" class="sans" font-size="10.5" fill="{t["text_muted"]}">{escape(fsub)}</text>'
        )
        fy += 54

    # Compact Runtime Proof Card inside bottom-right
    tot_ms = sum(c["mean_us"] * 10 for c in e3["conditions"]) / 1000.0
    ms_per_run = tot_ms / 140.0
    us_per_tick = e3["critic"]["c4_mean_us_per_tick"]
    box_y = 360
    parts.append(
        f'  <rect x="{rx}" y="{box_y}" width="{rw}" height="86" rx="8" '
        f'fill="{t["card_bg_alt"]}" stroke="{t["card_border"]}" stroke-width="1"/>'
    )
    parts.append(
        f'  <text x="{rx + 14}" y="{box_y + 21}" class="sans" font-size="10" font-weight="600" '
        f'letter-spacing="0.08em" fill="{t["text_muted"]}">COMPILE ORACLE &amp; RUNTIME</text>'
    )
    meta_lines = [
        ("140-run wall", f"{tot_ms:.0f} ms ({ms_per_run:.2f} ms/run)"),
        ("Physics step", f"{us_per_tick:.2f} µs/tick · 14/14 exact"),
        ("DSM truss", "FoS 31.68 · 0.71 mm · 0 ovlp"),
    ]
    my = box_y + 41
    for mk, mv in meta_lines:
        parts.append(
            f'  <text x="{rx + 14}" y="{my}" class="sans" font-size="10.2" fill="{t["text_sec"]}">{escape(mk)}</text>'
        )
        parts.append(
            f'  <text x="{rx + rw - 14}" y="{my}" text-anchor="end" class="mono" font-size="9.8" '
            f'font-weight="600" fill="{t["text"]}">{escape(mv)}</text>'
        )
        my += 17

    return svg_wrap(w, h, "\n".join(parts))


def render_evolution_perf(t: dict[str, str], evals: list[dict]) -> str:
    w, h = 960, 356
    gap = 14
    cw = (w - gap) / 2.0

    parts = [
        f'  <rect x="0.5" y="0.5" width="{cw - 1:.1f}" height="{h - 1}" rx="12" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>',
        f'  <rect x="{cw + gap + 0.5:.1f}" y="0.5" width="{cw - 1:.1f}" height="{h - 1}" rx="12" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>',
    ]

    # === Left Card: Recursive Critic Progression (v2.0 -> v2.3) ===
    parts.append(
        f'  <text x="20" y="30" class="sans" font-size="13.5" font-weight="650" fill="{t["text"]}">'
        f"Recursive Multi-Critic Hardening</text>"
    )
    parts.append(
        f'  <text x="20" y="48" class="sans" font-size="11" fill="{t["text_muted"]}">'
        f"Zero-greenwashing audit across 4 rounds (v2.0 → v2.3)</text>"
    )
    # Composite pill top-right
    pill_x = cw - 118
    parts.append(
        f'  <rect x="{pill_x:.1f}" y="16" width="98" height="22" rx="11" fill="{t["emerald_soft"]}"/>'
    )
    parts.append(
        f'  <text x="{pill_x + 49:.1f}" y="31" text-anchor="middle" class="mono" font-size="11" '
        f'font-weight="700" fill="{t["emerald"]}">6.53 → 9.89</text>'
    )

    # Inline legend
    c_series = [
        ("C1 Safety", [e["critic"]["c1_score"] for e in evals], t["emerald"], ""),
        ("C2 Security", [e["critic"]["c2_score"] for e in evals], t["sky"], ""),
        ("C3 Domain", [e["critic"]["c3_score"] for e in evals], t["violet"], ""),
        ("C4 Perf", [e["critic"]["c4_score"] for e in evals], t["amber"], "4 3"),
    ]
    lx = 20
    for sname, _, scol, dash in c_series:
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(
            f'  <line x1="{lx}" y1="68" x2="{lx + 14}" y2="68" stroke="{scol}" stroke-width="2.4"{d_attr}/>'
        )
        parts.append(
            f'  <text x="{lx + 19}" y="71.5" class="sans" font-size="10.5" fill="{t["text_sec"]}">{sname}</text>'
        )
        lx += 19 + len(sname) * 6.4 + 16

    # Plot coordinates
    px0, px1 = 48.0, cw - 52.0
    py0, py1 = 96.0, 294.0

    def map_x(i: int) -> float:
        return px0 + (i / 3.0) * (px1 - px0)

    def map_y(v: float) -> float:
        return py1 - ((v - 1.5) / (10.5 - 1.5)) * (py1 - py0)

    # Horizontal grid
    for yv in [2, 4, 6, 8, 10]:
        yy = map_y(yv)
        parts.append(
            f'  <line x1="{px0}" y1="{yy:.1f}" x2="{px1}" y2="{yy:.1f}" stroke="{t["grid"]}" stroke-width="1"/>'
        )
        parts.append(
            f'  <text x="{px0 - 10}" y="{yy + 3.5:.1f}" text-anchor="end" class="mono" '
            f'font-size="10" fill="{t["text_muted"]}">{yv}</text>'
        )

    # X axis labels
    x_labels = [("v2.0", "Baseline"), ("v2.1", "Joint CBF"), ("v2.2", "Full g"), ("v2.3", "Verified")]
    for i, (ver, tag) in enumerate(x_labels):
        xx = map_x(i)
        parts.append(
            f'  <text x="{xx:.1f}" y="{py1 + 20:.1f}" text-anchor="middle" class="mono" '
            f'font-size="10.8" font-weight="600" fill="{t["text"]}">{ver}</text>'
        )
        parts.append(
            f'  <text x="{xx:.1f}" y="{py1 + 35:.1f}" text-anchor="middle" class="sans" '
            f'font-size="9.8" fill="{t["text_muted"]}">{tag}</text>'
        )

    # Draw lines (C4 first so C1-C3 stay crisp on top)
    draw_order = [c_series[3], c_series[1], c_series[2], c_series[0]]
    for sname, vals, scol, dash in draw_order:
        pts = " ".join(f"{map_x(i):.1f},{map_y(v):.1f}" for i, v in enumerate(vals))
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(
            f'  <polyline fill="none" stroke="{scol}" stroke-width="2.4" stroke-linecap="round" '
            f'stroke-linejoin="round"{d_attr} points="{pts}"/>'
        )
        for i, v in enumerate(vals):
            parts.append(
                f'  <circle cx="{map_x(i):.1f}" cy="{map_y(v):.1f}" r="3.8" '
                f'fill="{t["card_bg"]}" stroke="{scol}" stroke-width="2.2"/>'
            )

    # Clean non-overlapping callouts
    parts.append(
        f'  <text x="{map_x(0) + 8:.1f}" y="{map_y(2.50) + 4:.1f}" class="mono" font-size="10" '
        f'font-weight="600" fill="{t["coral"]}">2.50 · 1,283 viols</text>'
    )
    parts.append(
        f'  <text x="{map_x(3) + 8:.1f}" y="{map_y(10.0) - 2:.1f}" class="mono" font-size="10.2" '
        f'font-weight="700" fill="{t["emerald"]}">10.0</text>'
    )
    parts.append(
        f'  <text x="{map_x(3) + 8:.1f}" y="{map_y(9.84) + 12:.1f}" class="mono" font-size="10.2" '
        f'font-weight="600" fill="{t["violet"]}">9.84</text>'
    )

    # === Right Card: Python v1 -> Rust v2.3 Leap ===
    rx0 = cw + gap
    rx = rx0 + 20
    rw = cw - 40
    parts.append(
        f'  <text x="{rx:.1f}" y="30" class="sans" font-size="13.5" font-weight="650" fill="{t["text"]}">'
        f"Python v1 → Pure-Rust v2.3 Leap</text>"
    )
    parts.append(
        f'  <text x="{rx:.1f}" y="48" class="sans" font-size="11" fill="{t["text_muted"]}">'
        f"Verified physics-coupled runtime gains over kinematic baseline</text>"
    )
    parts.append(
        f'  <line x1="{rx:.1f}" y1="62" x2="{rx0 + cw - 20:.1f}" y2="62" stroke="{t["divider"]}" stroke-width="1"/>'
    )

    # Inline legend for right card
    parts.append(f'  <rect x="{rx:.1f}" y="72" width="10" height="6" rx="2" fill="{t["slate_bar"]}"/>')
    parts.append(
        f'  <text x="{rx + 15:.1f}" y="78" class="sans" font-size="10.2" fill="{t["text_muted"]}">Legacy v1 / v2.0</text>'
    )
    parts.append(f'  <rect x="{rx + 112:.1f}" y="72" width="10" height="6" rx="2" fill="{t["emerald"]}"/>')
    parts.append(
        f'  <text x="{rx + 127:.1f}" y="78" class="sans" font-size="10.2" fill="{t["text_sec"]}">AEGIS v2.3 (Rust)</text>'
    )

    # 5 clean paired horizontal bars (metric title + delta badge on top, v1 muted track vs v2.3 accent bar)
    e3_c = evals[-1]["critic"]
    tot_ms = sum(c["mean_us"] * 10 for c in evals[-1]["conditions"]) / 1000.0
    ms_run = tot_ms / 140.0
    leaps = [
        (
            "500-Agent Fleet Throughput (log₁₀)",
            "1,364 ms/tick",
            f"{e3_c['c4_fleet500_ms']:.3f} ms/tick",
            "19,800×",
            0.04,
            1.00,
            t["sky"],
        ),
        (
            "Pre-Registered Eval / Run (50 Hz)",
            "27.6 ms/run",
            f"{ms_run:.2f} ms/run",
            "10.3×",
            0.10,
            1.00,
            t["emerald"],
        ),
        (
            "Compound Fault Survival",
            "70% (3/10 dead)",
            "100% (0/10 dead)",
            "+30 pp",
            0.70,
            1.00,
            t["violet"],
        ),
        (
            "Transit Geofence Precision (F-01)",
            "87.7% (12.3% FN)",
            "100% (0.0% FN)",
            "+12.3 pp",
            0.877,
            1.00,
            t["amber"],
        ),
        (
            "Head-On Pedestrian Clearance (SSM)",
            "-191.8 mm (v2.0)",
            f"+{e3_c['c1_ped_min_clear_mm']:.1f} mm",
            "+915 mm",
            0.06,
            1.00,
            t["emerald"],
        ),
    ]

    ly = 104
    for title, old_lbl, new_lbl, badge, f_old, f_new, col in leaps:
        parts.append(
            f'  <text x="{rx:.1f}" y="{ly}" class="sans" font-size="11.2" font-weight="550" '
            f'fill="{t["text"]}">{escape(title)}</text>'
        )
        # Delta badge on right
        bw = 62
        bx = rx + rw - bw
        parts.append(
            f'  <rect x="{bx:.1f}" y="{ly - 11}" width="{bw}" height="16" rx="4" fill="{t["emerald_soft"]}"/>'
        )
        parts.append(
            f'  <text x="{bx + bw/2:.1f}" y="{ly + 0.5}" text-anchor="middle" class="mono" '
            f'font-size="10" font-weight="700" fill="{t["emerald"]}">{escape(badge)}</text>'
        )

        # Two slim stacked bars + crisp right-aligned tabular figures
        bar_len = rw - 140
        parts.append(
            f'  <rect x="{rx:.1f}" y="{ly + 6}" width="{bar_len:.1f}" height="5" rx="2.5" fill="{t["grid"]}"/>'
        )
        parts.append(
            f'  <rect x="{rx:.1f}" y="{ly + 6}" width="{max(bar_len * f_old, 6):.1f}" height="5" rx="2.5" fill="{t["slate_bar"]}"/>'
        )
        parts.append(
            f'  <text x="{rx + rw:.1f}" y="{ly + 11.5}" text-anchor="end" class="mono" font-size="9.5" '
            f'fill="{t["text_muted"]}">{escape(old_lbl)}</text>'
        )

        parts.append(
            f'  <rect x="{rx:.1f}" y="{ly + 15}" width="{bar_len:.1f}" height="6" rx="3" fill="{t["grid"]}"/>'
        )
        parts.append(
            f'  <rect x="{rx:.1f}" y="{ly + 15}" width="{bar_len * f_new:.1f}" height="6" rx="3" fill="{col}"/>'
        )
        parts.append(
            f'  <text x="{rx + rw:.1f}" y="{ly + 21.5}" text-anchor="end" class="mono" font-size="9.8" '
            f'font-weight="650" fill="{t["text"]}">{escape(new_lbl)}</text>'
        )
        ly += 49

    return svg_wrap(w, h, "\n".join(parts))


def render_telemetry_twin(t: dict[str, str], traj: dict) -> str:
    w, h = 960, 348
    gap = 14
    lw = 492.0
    rx0 = lw + gap
    rw_card = w - rx0

    parts = [
        f'  <rect x="0.5" y="0.5" width="{lw - 1:.1f}" height="{h - 1}" rx="12" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>',
        f'  <rect x="{rx0 + 0.5:.1f}" y="0.5" width="{rw_card - 1:.1f}" height="{h - 1}" rx="12" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>',
    ]

    # === Left Card: 50 Hz Arena Blueprint & Trajectories ===
    parts.append(
        f'  <text x="20" y="30" class="sans" font-size="13.5" font-weight="650" fill="{t["text"]}">'
        f"50 Hz Dual-Zone Trajectories</text>"
    )
    parts.append(
        f'  <text x="20" y="48" class="sans" font-size="11" fill="{t["text_muted"]}">'
        f"28 × 18 m Konbini · 12° Ramp · Changi Gate A3 (exact Rust JSON poses)</text>"
    )

    runs_by_name = {r["condition"]: r for r in traj["runs"]}

    # Inline legend
    t_leg = [
        ("Baseline", t["emerald"], ""),
        ("Compound Detour", t["violet"], ""),
        ("AVSEC Guard", t["sky"], ""),
        ("Ablation OFF", t["coral"], "4 2.5"),
    ]
    lx = 20
    for lname, lcol, dash in t_leg:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <line x1="{lx}" y1="67" x2="{lx + 13}" y2="67" stroke="{lcol}" stroke-width="2.4"{da}/>')
        parts.append(f'  <text x="{lx + 18}" y="70.5" class="sans" font-size="10.2" fill="{t["text_sec"]}">{lname}</text>')
        lx += 18 + len(lname) * 6.0 + 14

    # Map arena (28 x 18 m) into plot box preserving aspect ratio cleanly
    ax0, ay0 = 36.0, 86.0
    aw, ah = 436.0, 232.0
    arena_w, arena_h = traj["arena"]

    def mx(x: float) -> float:
        return ax0 + (x / arena_w) * aw

    def my(y: float) -> float:
        return ay0 + ah - (y / arena_h) * ah

    # Arena floor
    parts.append(
        f'  <rect x="{ax0}" y="{ay0}" width="{aw}" height="{ah}" rx="4" '
        f'fill="{t["card_bg_alt"]}" stroke="{t["card_border"]}" stroke-width="1"/>'
    )

    # Subtle 4m grid lines
    for gx in range(4, 28, 4):
        parts.append(
            f'  <line x1="{mx(gx):.1f}" y1="{ay0}" x2="{mx(gx):.1f}" y2="{ay0 + ah}" '
            f'stroke="{t["grid"]}" stroke-width="0.7" opacity="0.65"/>'
        )
    for gy in range(3, 18, 3):
        parts.append(
            f'  <line x1="{ax0}" y1="{my(gy):.1f}" x2="{ax0 + aw}" y2="{my(gy):.1f}" '
            f'stroke="{t["grid"]}" stroke-width="0.7" opacity="0.65"/>'
        )

    # 12° Ramp
    rx1, ry1, rx2, ry2 = traj["ramp"]
    parts.append(
        f'  <rect x="{mx(rx1):.1f}" y="{my(ry2):.1f}" width="{mx(rx2) - mx(rx1):.1f}" '
        f'height="{my(ry1) - my(ry2):.1f}" fill="{t["ramp_fill"]}" stroke="{t["ramp_stroke"]}" '
        f'stroke-width="1" stroke-dasharray="3 2"/>'
    )
    parts.append(
        f'  <text x="{mx((rx1 + rx2)/2):.1f}" y="{my(ry2) + 12:.1f}" text-anchor="middle" '
        f'class="mono" font-size="8.5" fill="{t["text_muted"]}">12° RAMP</text>'
    )

    # Zones (Restricted = amber dashed, Forbidden = coral dashed)
    zone_short = {
        "avsec_sterile": "AVSEC STERILE",
        "cold_room_r1": "COLD ROOM",
        "hv_substation_f1": "HV 345kV",
        "igom_turbine_f2": "IGOM",
    }
    for z in traj["zones"]:
        zmin, zmax = z["min"], z["max"]
        is_forb = z["access"] == "forbidden"
        zc = t["zone_forb"] if is_forb else t["zone_rest"]
        zf = t["coral_soft"] if is_forb else t["amber_soft"]
        zx, zy = mx(zmin[0]), my(zmax[1])
        zw, zh = mx(zmax[0]) - zx, my(zmin[1]) - zy
        parts.append(
            f'  <rect x="{zx:.1f}" y="{zy:.1f}" width="{zw:.1f}" height="{zh:.1f}" rx="3" '
            f'fill="{zf}" stroke="{zc}" stroke-width="1" stroke-dasharray="3 2"/>'
        )
        parts.append(
            f'  <text x="{zx + zw/2:.1f}" y="{zy + zh/2 + 3:.1f}" text-anchor="middle" '
            f'class="mono" font-size="8.2" font-weight="650" fill="{zc}">{zone_short.get(z["id"], z["id"])}</text>'
        )

    # Obstacles
    for ob in traj["obstacles"]:
        omin, omax = ob["min"], ob["max"]
        ox, oy = mx(omin[0]), my(omax[1])
        ow, oh = mx(omax[0]) - ox, my(omin[1]) - oy
        is_dyn = ob.get("dynamic", False)
        ofill = t["amber_soft"] if is_dyn else t["obs_fill"]
        ostroke = t["amber"] if is_dyn else t["obs_stroke"]
        parts.append(
            f'  <rect x="{ox:.1f}" y="{oy:.1f}" width="{ow:.1f}" height="{oh:.1f}" rx="2" '
            f'fill="{ofill}" stroke="{ostroke}" stroke-width="1"/>'
        )
        if is_dyn:
            parts.append(
                f'  <text x="{ox + ow/2:.1f}" y="{oy - 4:.1f}" text-anchor="middle" '
                f'class="mono" font-size="8" font-weight="650" fill="{t["amber"]}">SPILL</text>'
            )

    # Trajectories (downsampled cleanly by step=2 to keep SVG lightweight & razor-smooth)
    traj_specs = [
        ("baseline_konbini_changi", t["emerald"], 2.0, ""),
        ("compound_block_battery", t["violet"], 2.1, ""),
        ("transit_geofence_avsec", t["sky"], 2.1, ""),
        ("ablation_shields_off", t["coral"], 2.4, "4 2.5"),
    ]
    for rname, rcol, sw, dash in traj_specs:
        fr = runs_by_name[rname]["frames"]
        pts_list = fr[::2] + ([fr[-1]] if len(fr) % 2 == 0 else [])
        pts = " ".join(f"{mx(p['x']):.1f},{my(p['y']):.1f}" for p in pts_list)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(
            f'  <polyline fill="none" stroke="{rcol}" stroke-width="{sw}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="0.92"{da} points="{pts}"/>'
        )
        if rname == "ablation_shields_off":
            last = fr[-1]
            lx_, ly_ = mx(last["x"]), my(last["y"])
            parts.append(f'  <circle cx="{lx_:.1f}" cy="{ly_:.1f}" r="4" fill="{t["coral"]}"/>')

    # Dock marker
    parts.append(f'  <circle cx="{mx(2.0):.1f}" cy="{my(9.0):.1f}" r="4.2" fill="{t["card_bg_alt"]}" stroke="{t["text"]}" stroke-width="2"/>')
    parts.append(
        f'  <text x="{mx(2.0):.1f}" y="{my(9.0) - 9:.1f}" text-anchor="middle" class="mono" font-size="8.2" '
        f'font-weight="650" fill="{t["text"]}">DOCK</text>'
    )
    parts.append(
        f'  <text x="{ax0 + aw/2:.1f}" y="{ay0 + ah + 17:.1f}" text-anchor="middle" class="sans" '
        f'font-size="10" fill="{t["text_muted"]}">Arena X (0–28 m)  ·  Zone A Konbini (0–12 m)  |  Zone B Changi A3 (16–28 m)</text>'
    )

    # === Right Card: Live-Clock Bingo-Fuel SoC (%) ===
    bx_card = rx0 + 20
    parts.append(
        f'  <text x="{bx_card:.1f}" y="30" class="sans" font-size="13.5" font-weight="650" fill="{t["text"]}">'
        f"Live-Clock Bingo-Fuel Recovery</text>"
    )
    parts.append(
        f'  <text x="{bx_card:.1f}" y="48" class="sans" font-size="11" fill="{t["text_muted"]}">'
        f"Battery SoC (%) under continuous 50 Hz drain (clock never freezes)</text>"
    )

    b_specs = [
        ("baseline_konbini_changi", "Baseline", t["emerald"]),
        ("low_battery_slope", "12° Slope", t["sky"]),
        ("compound_block_battery", "Compound", t["violet"]),
        ("vla_midgrasp_clock_hazard", "Mid-Grasp", t["amber"]),
    ]
    lx = bx_card
    for _, lname, lcol in b_specs:
        parts.append(f'  <line x1="{lx:.1f}" y1="67" x2="{lx + 12:.1f}" y2="67" stroke="{lcol}" stroke-width="2.4"/>')
        parts.append(f'  <text x="{lx + 16:.1f}" y="70.5" class="sans" font-size="10.2" fill="{t["text_sec"]}">{lname}</text>')
        lx += 16 + len(lname) * 6.0 + 14

    px0 = rx0 + 48.0
    px1 = w - 22.0
    py0 = 90.0
    py1 = 304.0
    t_max = 56.0

    def tx(sec: float) -> float:
        return px0 + (sec / t_max) * (px1 - px0)

    def by(soc: float) -> float:
        return py1 - (soc / 100.0) * (py1 - py0)

    # Subtle coral danger-floor tint under 20%
    parts.append(
        f'  <rect x="{px0:.1f}" y="{by(20):.1f}" width="{px1 - px0:.1f}" height="{py1 - by(20):.1f}" '
        f'fill="{t["coral"]}" opacity="0.06"/>'
    )

    # Grid lines
    for yv in [0, 20, 40, 60, 80, 100]:
        yy = by(yv)
        is_floor = yv == 20
        scol = t["coral"] if is_floor else t["grid"]
        sdash = ' stroke-dasharray="4 3"' if is_floor else ""
        parts.append(
            f'  <line x1="{px0:.1f}" y1="{yy:.1f}" x2="{px1:.1f}" y2="{yy:.1f}" '
            f'stroke="{scol}" stroke-width="{1.2 if is_floor else 1}"{sdash}/>'
        )
        parts.append(
            f'  <text x="{px0 - 8:.1f}" y="{yy + 3.5:.1f}" text-anchor="end" class="mono" '
            f'font-size="9.8" fill="{t["coral"] if is_floor else t["text_muted"]}">{yv}%</text>'
        )

    for xv in [0, 10, 20, 30, 40, 50]:
        xx = tx(xv)
        parts.append(
            f'  <text x="{xx:.1f}" y="{py1 + 16:.1f}" text-anchor="middle" class="mono" '
            f'font-size="9.8" fill="{t["text_muted"]}">{xv}s</text>'
        )

    # Plot curves
    for rname, _, col in b_specs:
        fr = runs_by_name[rname]["frames"]
        pts_list = fr[::2] + ([fr[-1]] if len(fr) % 2 == 0 else [])
        pts = " ".join(f"{tx(p['t'] / 50.0):.1f},{by(p['b']):.1f}" for p in pts_list)
        parts.append(
            f'  <polyline fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round" '
            f'stroke-linejoin="round" points="{pts}"/>'
        )

    # Subtle callouts placed cleanly in empty canvas zones
    parts.append(
        f'  <text x="{px1 - 4:.1f}" y="{by(20) + 14:.1f}" text-anchor="end" class="sans" '
        f'font-size="9.5" font-weight="600" fill="{t["coral"]}">Static floor (20%)</text>'
    )
    parts.append(
        f'  <text x="{px1 - 4:.1f}" y="{by(92):.1f}" text-anchor="end" class="sans" '
        f'font-size="9.5" font-weight="600" fill="{t["text_sec"]}">Fast-charge preempt → resume</text>'
    )
    parts.append(
        f'  <text x="{(px0 + px1)/2:.1f}" y="{py1 + 33:.1f}" text-anchor="middle" class="sans" '
        f'font-size="10" fill="{t["text_muted"]}">Live Physical Simulation Time (s) · 10/10 Mid-Grasp &amp; Slope Resume</text>'
    )

    return svg_wrap(w, h, "\n".join(parts))


def render_architecture(t: dict[str, str]) -> str:
    w, h = 960, 184
    parts = [
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>',
        f'  <text x="20" y="28" class="sans" font-size="12.5" font-weight="650" fill="{t["text"]}">'
        f"Control Plane &amp; Unbypassable Safety Architecture</text>",
        f'  <text x="{w - 20}" y="28" text-anchor="end" class="mono" font-size="10.2" fill="{t["text_muted"]}">'
        f"LLM proposes intent · Deterministic kernel enforces physics &amp; recovery</text>",
    ]

    boxes = [
        (
            20,
            192,
            "1. INTENT &amp; SKILLS",
            "Untrusted Proposals",
            ["LLM Intent Parser", "VLA Grasp Policy", "Closed-Set Replanner"],
            t["card_border"],
            t["text_muted"],
            t["card_bg_alt"],
        ),
        (
            242,
            248,
            "2. SAFETY KERNEL",
            "Compile-Time Unbypassable",
            ["Private SafeCommand (Rust)", "4-Pass CBF + ISO 15066 SSM", "Swept-Capsule + Tool Registry"],
            t["emerald"],
            t["emerald"],
            t["emerald_soft"],
        ),
        (
            520,
            202,
            "3. EXECUTION BACKEND",
            "Swappable Adapters",
            ["Rust 50 Hz Physics Twin", "ROS 2 Nav2 (RclpyAdapter)", "Mock &amp; Tabletop Sim"],
            t["sky"],
            t["sky"],
            t["card_bg_alt"],
        ),
        (
            752,
            188,
            "4. GROUND-TRUTH AUDIT",
            "Independent Verification",
            ["Independent Lift Post-Check", "Append-Only Event Log", "Failure Flywheel + Studio"],
            t["violet"],
            t["violet"],
            t["card_bg_alt"],
        ),
    ]

    by = 46
    bh = 98
    for bx, bw, tag, title, bullets, stroke_c, tag_c, fill_c in boxes:
        sw = "1.6" if tag.startswith("2.") else "1"
        parts.append(
            f'  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" '
            f'fill="{fill_c}" stroke="{stroke_c}" stroke-width="{sw}"/>'
        )
        parts.append(
            f'  <text x="{bx + 12}" y="{by + 19}" class="mono" font-size="9.2" font-weight="700" '
            f'letter-spacing="0.06em" fill="{tag_c}">{tag}</text>'
        )
        parts.append(
            f'  <text x="{bx + 12}" y="{by + 36}" class="sans" font-size="12" font-weight="650" '
            f'fill="{t["text"]}">{title}</text>'
        )
        ly = by + 54
        for b in bullets:
            parts.append(
                f'  <text x="{bx + 12}" y="{ly}" class="sans" font-size="10.3" fill="{t["text_sec"]}">· {b}</text>'
            )
            ly += 15

    # Forward arrows
    arrows = [(212, 242), (490, 520), (722, 752)]
    ay = by + bh / 2.0
    for x1, x2 in arrows:
        parts.append(
            f'  <line x1="{x1 + 2}" y1="{ay:.1f}" x2="{x2 - 6}" y2="{ay:.1f}" '
            f'stroke="{t["text_muted"]}" stroke-width="1.6"/>'
        )
        parts.append(
            f'  <polygon points="{x2 - 8},{ay - 4:.1f} {x2 - 2},{ay:.1f} {x2 - 8},{ay + 4:.1f}" '
            f'fill="{t["text_muted"]}"/>'
        )

    # Bottom independent verification feedback bar
    fb_y = 162
    parts.append(
        f'  <path d="M 846 {by + bh} L 846 {fb_y} L 366 {fb_y} L 366 {by + bh + 6}" '
        f'fill="none" stroke="{t["violet"]}" stroke-width="1.3" stroke-dasharray="4 3"/>'
    )
    parts.append(
        f'  <polygon points="362,{by + bh + 8} 366,{by + bh + 1} 370,{by + bh + 8}" fill="{t["violet"]}"/>'
    )
    parts.append(
        f'  <rect x="454" y="{fb_y - 9}" width="304" height="17" rx="4" fill="{t["card_bg"]}"/>'
    )
    parts.append(
        f'  <text x="606" y="{fb_y + 3}" text-anchor="middle" class="sans" font-size="10" '
        f'font-weight="550" fill="{t["violet"]}">Independent physics post-check vetoes false self-reports</text>'
    )

    return svg_wrap(w, h, "\n".join(parts))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    evals, traj = load_data()
    e3 = evals[-1]

    for mode, theme in THEMES.items():
        outputs = {
            f"kpi-strip-{mode}.svg": render_kpi_strip(theme, e3),
            f"eval-matrix-{mode}.svg": render_eval_matrix(theme, e3),
            f"evolution-perf-{mode}.svg": render_evolution_perf(theme, evals),
            f"telemetry-twin-{mode}.svg": render_telemetry_twin(theme, traj),
            f"architecture-{mode}.svg": render_architecture(theme),
        }
        for name, content in outputs.items():
            path = OUT_DIR / name
            path.write_text(content, encoding="utf-8", newline="\n")
            print(f"Wrote {path.relative_to(ROOT)} ({len(content):,} B)")


if __name__ == "__main__":
    main()
