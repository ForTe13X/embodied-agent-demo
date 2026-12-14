"""AEGIS-EMBODIED v3.2 — Physics-Synchronized Spatial Stereo Soundtrack Synthesizer.
Reads `audio_events.json` exported from `aegis-embodied-v3 --render-long-take <dir>`
and synthesizes a 48 kHz 16-bit stereo WAV aligned to every heel-strike, velocity-coupled
robot servo harmonic, tactile ceramic grasp, CBF chime, and Konbini -> Changi ambiance.
"""
import argparse
import json
import math
import wave
from pathlib import Path
import numpy as np

SR = 48000

def pan_gains(ev_pos, cam_pos, cam_look):
    dx = cam_look[0] - cam_pos[0]
    dz = cam_look[2] - cam_pos[2]
    fl = math.hypot(dx, dz) + 1e-6
    fx, fz = dx / fl, dz / fl
    rx, rz = -fz, fx
    ex = ev_pos[0] - cam_pos[0]
    ey = ev_pos[1] - cam_pos[1]
    ez = ev_pos[2] - cam_pos[2]
    dist = math.sqrt(ex * ex + ey * ey + ez * ez) + 0.65
    pan = max(-0.88, min(0.88, (ex * rx + ez * rz) / (dist + 0.5)))
    att = min(1.0, 2.2 / (dist * 0.85 + 0.6))
    return att * math.sqrt(0.5 * (1.0 - pan)), att * math.sqrt(0.5 * (1.0 + pan))

def sample_track(samples, t):
    idx = min(len(samples) - 1, max(0, int(round(t * 24.0))))
    return samples[idx]

def add_stereo(buf_l, buf_r, start_i, mono, gl, gr):
    end_i = min(len(buf_l), start_i + len(mono))
    if end_i <= start_i or start_i < 0:
        return
    m = mono[: end_i - start_i]
    buf_l[start_i:end_i] += m * gl
    buf_r[start_i:end_i] += m * gr

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, default=Path(__file__).resolve().parent / "long_take_v3.2")
    args = ap.parse_args()
    root = args.dir
    pkg = json.loads((root / "audio_events.json").read_text(encoding="utf-8"))
    dur = float(pkg["duration_s"])
    n_samp = int(round(dur * SR))
    rng = np.random.default_rng(20261214)

    buf_l = np.zeros(n_samp, dtype=np.float64)
    buf_r = np.zeros(n_samp, dtype=np.float64)
    t_arr = np.arange(n_samp, dtype=np.float64) / SR

    def lowpass(x, alpha):
        y = np.empty_like(x)
        v = 0.0
        for i in range(len(x)):
            v += alpha * (x[i] - v)
            y[i] = v
        return y

    noise_l = rng.standard_normal(n_samp)
    noise_r = rng.standard_normal(n_samp)
    amb_konbini_l = lowpass(noise_l, 0.018) * 0.14
    amb_konbini_r = lowpass(noise_r, 0.018) * 0.14
    amb_changi_l = lowpass(noise_l, 0.045) * 0.18 + np.sin(2 * np.pi * 112.0 * t_arr) * 0.008
    amb_changi_r = lowpass(noise_r, 0.045) * 0.18 + np.sin(2 * np.pi * 113.2 * t_arr) * 0.008
    w_changi = np.clip((t_arr - 10.0) / 6.0, 0.0, 1.0)
    w_changi = w_changi * w_changi * (3.0 - 2.0 * w_changi)
    pad = (
        0.020 * np.sin(2 * np.pi * 146.83 * t_arr)
        + 0.014 * np.sin(2 * np.pi * 220.00 * t_arr + 0.4)
        + 0.010 * np.sin(2 * np.pi * 293.66 * t_arr + 1.1)
        + 0.008 * np.sin(2 * np.pi * 329.63 * t_arr + 2.0) * (0.4 + 0.6 * w_changi)
    )
    fade_io = np.minimum(np.clip(t_arr / 1.2, 0.0, 1.0), np.clip((dur - t_arr) / 1.5, 0.0, 1.0))
    buf_l += ((1.0 - w_changi) * amb_konbini_l + w_changi * amb_changi_l + pad) * fade_io
    buf_r += ((1.0 - w_changi) * amb_konbini_r + w_changi * amb_changi_r + pad) * fade_io

    cam_samps = pkg["camera_samples"]
    rob_samps = pkg["robot_samples"]
    phase_servo = 0.0
    for fi in range(len(rob_samps)):
        i0 = int(round((fi / 24.0) * SR))
        i1 = min(n_samp, int(round(((fi + 1) / 24.0) * SR)))
        if i1 <= i0:
            continue
        _, rpos, rspd, cbf_f = rob_samps[fi]
        _, cpos, clook = cam_samps[fi]
        gl, gr = pan_gains(rpos, cpos, clook)
        freq = 165.0 + rspd * 135.0 + (45.0 if 11.5 <= rpos[0] <= 16.5 else 0.0)
        ph = phase_servo + 2.0 * np.pi * freq * np.arange(i1 - i0) / SR
        phase_servo = (ph[-1] + 2.0 * np.pi * freq / SR) % (2.0 * np.pi)
        amp = (0.014 + 0.048 * min(rspd, 1.8)) * (1.15 if cbf_f else 1.0)
        sig = amp * (0.68 * np.sin(ph) + 0.22 * np.sin(2.0 * ph) + 0.10 * np.sin(3.0 * ph))
        buf_l[i0:i1] += sig * gl
        buf_r[i0:i1] += sig * gr

    foot_rendered = 0
    for ev in pkg["events"]:
        et = float(ev["time_s"])
        kind = ev["kind"]
        epos = ev["pos"]
        inten = float(ev["intensity"])
        _, cpos, clook = sample_track(cam_samps, et)
        gl, gr = pan_gains(epos, cpos, clook)
        si = int(round(et * SR))

        if kind.startswith("footstep"):
            foot_rendered += 1
            ns = int(0.095 * SR)
            tt = np.arange(ns) / SR
            nz = rng.standard_normal(ns)
            if kind == "footstep_oak":
                sig = (np.sin(2 * np.pi * 155.0 * tt) * np.exp(-tt * 42.0) * 0.55 + nz * np.exp(-tt * 65.0) * 0.25) * 0.22 * inten
            elif kind == "footstep_ramp":
                sig = (np.sin(2 * np.pi * 340.0 * tt) * np.exp(-tt * 60.0) * 0.35 + nz * np.exp(-tt * 85.0) * 0.42) * 0.20 * inten
            else:
                click = (np.sin(2 * np.pi * 780.0 * tt) * np.exp(-tt * 85.0) * 0.45 + nz * np.exp(-tt * 110.0) * 0.35) * 0.21 * inten
                sig = click
                add_stereo(buf_l, buf_r, si + int(0.082 * SR), click * 0.26, gr * 0.8, gl * 0.8)
            add_stereo(buf_l, buf_r, si, sig, gl, gr)
        elif kind == "grasp_click":
            tt = np.arange(int(0.32 * SR)) / SR
            sig = (
                0.18 * np.sin(2 * np.pi * 1920.0 * tt) * np.exp(-tt * 18.0)
                + 0.12 * np.sin(2 * np.pi * 2890.0 * tt) * np.exp(-tt * 24.0)
                + 0.14 * np.sin(2 * np.pi * 620.0 * tt) * np.exp(-tt * 38.0)
            )
            add_stereo(buf_l, buf_r, si, sig, max(gl, 0.35), max(gr, 0.35))
        elif kind == "cbf_chime":
            tt = np.arange(int(0.38 * SR)) / SR
            env = np.minimum(tt / 0.015, 1.0) * np.exp(-tt * 9.5)
            sig = 0.14 * env * (np.sin(2 * np.pi * 880.0 * tt) + 0.55 * np.sin(2 * np.pi * 1318.5 * tt))
            add_stereo(buf_l, buf_r, si, sig, max(gl, 0.28), max(gr, 0.28))
        elif kind == "avsec_halt":
            tt = np.arange(int(0.90 * SR)) / SR
            env = np.minimum(tt / 0.02, 1.0) * np.exp(-tt * 3.8)
            sig = 0.22 * env * (
                np.sin(2 * np.pi * 587.33 * tt)
                + 0.6 * np.sin(2 * np.pi * 880.0 * tt)
                + 0.35 * np.sin(2 * np.pi * 1174.66 * tt)
            )
            add_stereo(buf_l, buf_r, si, sig, 0.55, 0.55)

    peak = max(float(np.max(np.abs(buf_l))), float(np.max(np.abs(buf_r))), 1e-6)
    scale = min(0.84 / peak, 1.8)
    buf_l = np.tanh(buf_l * scale) * 0.88
    buf_r = np.tanh(buf_r * scale) * 0.88

    pcm_l = np.clip(np.round(buf_l * 32767.0), -32768, 32767).astype(np.int16)
    pcm_r = np.clip(np.round(buf_r * 32767.0), -32768, 32767).astype(np.int16)
    interleaved = np.empty(n_samp * 2, dtype=np.int16)
    interleaved[0::2] = pcm_l
    interleaved[1::2] = pcm_r

    wav_path = root / "aegis_v3_soundtrack.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())

    rms_l = float(np.sqrt(np.mean(buf_l ** 2)))
    rms_r = float(np.sqrt(np.mean(buf_r ** 2)))
    peak_db = 20.0 * math.log10(max(float(np.max(np.abs(buf_l))), float(np.max(np.abs(buf_r))), 1e-9))
    rms_db = 20.0 * math.log10(0.5 * (rms_l + rms_r) + 1e-9)
    stereo_corr = float(np.corrcoef(buf_l, buf_r)[0, 1])

    audit = {
        "sample_rate_hz": SR,
        "channels": 2,
        "duration_s": n_samp / SR,
        "footsteps_synthesized": foot_rendered,
        "total_events": len(pkg["events"]),
        "rms_dbfs": round(rms_db, 2),
        "peak_dbfs": round(peak_db, 2),
        "stereo_correlation": round(stereo_corr, 4),
        "zero_clipping": peak_db < -0.5,
    }
    (root / "audio_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"[AUDIO SYNTH] Wrote {wav_path} ({audit['duration_s']:.2f}s stereo, {foot_rendered} footsteps, RMS={rms_db:.1f} dBFS, Peak={peak_db:.1f} dBFS)")

if __name__ == "__main__":
    main()
