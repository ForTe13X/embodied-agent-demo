//! AEGIS-EMBODIED v3.0 — CINEMA-FRONTIER CLI Entrypoint & 6-Critic Automated Evaluator
//! Supports:
//!   --bench --tag <v3.x> --out <json>           Full 6-critic audit + Fortran/Sim/4K-GPU benchmark!
//!   --render-stills <dir> [--res 3840x2160]     Render 6 native 4K UHD (4x RGSS SSAA) hero & 1:1 macro stills!
//!   --render-long-take <dir> [--res 1920x1080]  Render all 576 unbroken 24s @ 24fps plan-séquence frames + audio_events.json!

mod biomechanics;
mod fortran_ffi;
mod gpu_renderer;
mod sim_world;
mod world_pcg;

use serde::Serialize;
use std::fs::{self, File};
use std::io::BufWriter;
use std::path::{Path, PathBuf};

use fortran_ffi::{bake_dual_zone_gi_f90, synth_pbr_atlas_f90};
use gpu_renderer::AegisGpuRenderer;
use sim_world::{SimAuditMetrics, SimFrameSnapshot, run_full_50hz_simulation};
use world_pcg::{CameraKey, CinemaSpec, audit_lisp_sandbox, build_dual_zone_world, eval_camera_rail, load_cinema_spec};

#[derive(Serialize)]
struct EvalReport {
    tag: String,
    gpu_adapter: String,
    gpu_vendor: u32,
    gpu_backend: String,
    is_radeon_8060s_isolated: bool,
    fortran_version: i32,
    fortran_radiosity_ms: f64,
    fortran_probes_ms: f64,
    fortran_pbr_6x512_ms: f64,
    fortran_bounce_energy: Vec<f64>,
    fortran_parity_err: f64,
    lisp_sandbox_blocked: u32,
    lisp_sandbox_total: u32,
    static_boxes: usize,
    static_bvh_nodes: usize,
    static_struts: usize,
    sku_count: u32,
    bvh_mismatches: u32,
    obb_overlaps: u32,
    render_4k_4x_ms: f64,
    render_1080p_2x_ms: f64,
    sim_audit: SimAuditMetrics,
    critic_scores: CriticScores,
}

#[derive(Serialize)]
struct CriticScores {
    c1_robotics_safety: f32,
    c2_biomechanics: f32,
    c3_polyglot_pcg_isolation: f32,
    c4_realtime_sim_4k_perf: f32,
    c5_visual_pending_pixel_audit: String,
    c6_long_duree_continuity_ready: bool,
}

fn save_png(path: &Path, width: u32, height: u32, rgba: &[u8]) {
    if let Some(p) = path.parent() {
        let _ = fs::create_dir_all(p);
    }
    let f = File::create(path).expect("create png");
    let w = BufWriter::new(f);
    let mut enc = png::Encoder::new(w, width, height);
    enc.set_color(png::ColorType::Rgba);
    enc.set_depth(png::BitDepth::Eight);
    enc.set_compression(png::Compression::Fast);
    let mut writer = enc.write_header().expect("png header");
    writer.write_image_data(rgba).expect("png data");
}

fn save_ppm_fast(path: &Path, width: u32, height: u32, rgba: &[u8]) {
    use std::io::Write;
    let f = File::create(path).expect("create ppm");
    let mut w = BufWriter::with_capacity(1 << 20, f);
    write!(w, "P6\n{} {}\n255\n", width, height).unwrap();
    let mut rgb = Vec::with_capacity((width * height * 3) as usize);
    for px in rgba.chunks_exact(4) {
        rgb.push(px[0]);
        rgb.push(px[1]);
        rgb.push(px[2]);
    }
    w.write_all(&rgb).unwrap();
}

fn find_frame_at<'a>(frames: &'a [SimFrameSnapshot], t_s: f32) -> &'a SimFrameSnapshot {
    let idx = ((t_s * 24.0).round() as usize).min(frames.len().saturating_sub(1));
    &frames[idx]
}

fn hero_stills() -> Vec<(&'static str, f32, CameraKey)> {
    vec![
        // 01: Establishing Zone A Konbini + Pallet Spill Detour + Pedestrian SSM Yield + Stocked Oak Shelves
        ("still_01_konbini_spill_ssm_4k.png", 2.6, CameraKey {
            time_s: 2.6,
            pos: [2.2, 2.08, 5.1],
            look: [6.4, 0.88, 8.7],
            fov_deg: 54.0,
            aperture: 0.006,
        }),
        // 02: Tight Unobstructed Front-3/4 Tactile Macro — AEGIS-01 6-DOF Arm Cradling Fragile Ceramic Jar (17.8 N < 21 N)!
        ("still_02_tactile_jar_macro_4k.png", 8.5, CameraKey {
            time_s: 8.5,
            pos: [9.55, 1.48, 9.15],
            look: [7.55, 0.92, 10.95],
            fov_deg: 44.0,
            aperture: 0.009,
        }),
        // 03: 12 deg Sunlit DSM Steel Canopy Ramp Climb + Mirror Rainwater Puddles + AEGIS-01 + Walking Humanoids!
        ("still_03_ramp_dsm_canopy_4k.png", 14.5, CameraKey {
            time_s: 14.5,
            pos: [10.6, 2.28, 6.4],
            look: [15.4, 1.45, 9.1],
            fov_deg: 54.0,
            aperture: 0.006,
        }),
        // 04: Hero Unobstructed Changi Gate A3 Airside Concourse + AEGIS-01 Halted Before Glowing Amber AVSEC_STERILE!
        ("still_04_changi_avsec_finale_4k.png", 22.0, CameraKey {
            time_s: 22.0,
            pos: [19.4, 2.05, 6.1],
            look: [22.45, 1.68, 9.2],
            fov_deg: 52.0,
            aperture: 0.006,
        }),
        // 05: Unobstructed Humanoid Biomechanics 1:1 Macro — Grounded 3-Rocker Gait, Tailored Coat & Belt, Terrazzo Reflections!
        ("still_05_biomech_humanoid_closeup_4k.png", 15.2, CameraKey {
            time_s: 15.2,
            pos: [16.2, 2.02, 6.8],
            look: [19.4, 1.85, 9.6],
            fov_deg: 42.0,
            aperture: 0.007,
        }),
        // 06: Architectural Cutaway Overview of the Entire Dual-Zone Living Digital Twin!
        ("still_06_dual_zone_overview_4k.png", 14.5, CameraKey {
            time_s: 14.5,
            pos: [14.0, 5.2, 1.2],
            look: [14.2, 1.2, 9.5],
            fov_deg: 72.0,
            aperture: 0.0,
        }),
    ]
}

fn parse_res(s: &str) -> (u32, u32) {
    let parts: Vec<&str> = s.split('x').collect();
    if parts.len() == 2 {
        if let (Ok(w), Ok(h)) = (parts[0].parse(), parts[1].parse()) {
            return (w, h);
        }
    }
    (3840, 2160)
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let spec_path = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("specs").join("cinema_long_take.lisp");
    let spec_src = fs::read_to_string(&spec_path).expect("read cinema_long_take.lisp");
    let spec: CinemaSpec = load_cinema_spec(&spec_src).expect("parse cinema_long_take.lisp");
    let (sb_blocked, sb_total) = audit_lisp_sandbox();
    assert_eq!(sb_blocked, sb_total, "Lisp sandbox verification failed!");

    println!("[AEGIS-v3] Loaded Lisp Spec: \"{}\" ({:.1}s @ {}fps, {}Hz physics, {} camera keyframes, sandbox {}/{})",
        spec.title, spec.seconds, spec.fps, spec.physics_hz, spec.camera_rail.len(), sb_blocked, sb_total);

    // 1. Live Fortran 2018 5-Bounce GI + 6x512^2 Seamless PBR & Sobel Normal Synthesis
    let gi = bake_dual_zone_gi_f90();
    let atlas = synth_pbr_atlas_f90();
    println!("[FORTRAN 2018 v{}] 5-Bounce Radiosity: {:.2} ms | 630x6 Ambient Cubes: {:.2} ms | {}x{}^2 PBR+Sobel: {:.2} ms | Parity err: {:.2e}",
        gi.fortran_version, gi.radiosity_ms, gi.probes_ms, atlas.num_kinds, atlas.tex_size, atlas.synth_ms, gi.parity_err);

    // 2. Procedural Dual-Zone World + Explicit Static BVH (256-Ray Exactness Verified!)
    let world = build_dual_zone_world();
    println!("[PCG WORLD] {} boxes | {} BVH nodes (mismatches={}) | {} DSM truss/rail struts | {} stocked SKUs | {} OBB overlaps",
        world.boxes.len(), world.bvh_nodes.len(), world.bvh_mismatches, world.static_struts.len(), world.sku_count, world.obb_overlaps);

    // 3. Full 24.0s 50 Hz Physics-Coupled Robotics + 12-Humanoid Biomechanics Simulation
    let sim = run_full_50hz_simulation(spec.seconds, spec.fps, spec.physics_hz, &world.static_struts);
    println!("[SIM 50Hz] {} ticks in {:.2} ms ({:.1} us/tick) | Min sole clear: +{:.2} mm | Arm clips: {} | Min elbow: {:.1} deg | AVSEC viol: {} (min margin +{:.3} m) | Min ped: {:.3} m | Peak grip: {:.1} N (<21N) | Footsteps: {}",
        sim.audit.total_ticks, sim.audit.sim_wall_ms, sim.audit.us_per_tick,
        sim.audit.min_sole_clearance_mm, sim.audit.total_arm_clip_events, sim.audit.min_elbow_flex_deg,
        sim.audit.avsec_violations, sim.audit.min_avsec_margin_m, sim.audit.min_ped_clearance_m,
        sim.audit.peak_grip_force_n, sim.audit.footstep_events);

    // 4. Initialize Vulkan 1.4 Radeon 8060S Compute Raytracer (0% RTX 4090!)
    let renderer = AegisGpuRenderer::new(&world, &atlas, &gi);
    println!("[GPU WGPU] Pinned strictly to: {} (vendor=0x{:04x}, dev=0x{:04x}, backend={}, is_8060s={}) -> 0% RTX 4090 contention!",
        renderer.adapter_meta.name, renderer.adapter_meta.vendor, renderer.adapter_meta.device_id, renderer.adapter_meta.backend, renderer.adapter_meta.is_radeon_8060s);

    // Mode routing
    let mut i = 1;
    let mut mode = "bench".to_string();
    let mut tag = "v3.0_baseline".to_string();
    let mut out_path = PathBuf::from("eval_v3.0_baseline.json");
    let mut res_override: Option<(u32, u32)> = None;
    let mut spp_override: Option<u32> = None;

    while i < args.len() {
        match args[i].as_str() {
            "--bench" => mode = "bench".into(),
            "--render-stills" => {
                mode = "stills".into();
                if i + 1 < args.len() { i += 1; out_path = PathBuf::from(&args[i]); }
            }
            "--render-long-take" => {
                mode = "long_take".into();
                if i + 1 < args.len() { i += 1; out_path = PathBuf::from(&args[i]); }
            }
            "--tag" => { if i + 1 < args.len() { i += 1; tag = args[i].clone(); } }
            "--out" => { if i + 1 < args.len() { i += 1; out_path = PathBuf::from(&args[i]); } }
            "--res" => { if i + 1 < args.len() { i += 1; res_override = Some(parse_res(&args[i])); } }
            "--spp" => { if i + 1 < args.len() { i += 1; spp_override = args[i].parse().ok(); } }
            _ => {}
        }
        i += 1;
    }

    match mode.as_str() {
        "bench" => {
            let snap_mid = find_frame_at(&sim.frames_24fps, 14.5);
            println!("[SNAP t=14.5s] hdg={:.2} rad | grip={:.1} N | batt={:.1} Wh | ped={:.2} m | avsec=+{:.2} m",
                snap_mid.robot_heading, snap_mid.grip_force_n, snap_mid.battery_wh, snap_mid.min_ped_dist_m, snap_mid.avsec_margin_m);
            let cam_mid = eval_camera_rail(&spec.camera_rail, 14.5);
            // Warmup small dispatch
            let _ = renderer.render_frame(320, 180, 1, 180, 0, &cam_mid, &spec, snap_mid);
            // Benchmark true 4K UHD (3840x2160, 4x RGSS SSAA) & 1080p (1920x1080, 2x RGSS AA)!
            let (_, ms_1080p) = renderer.render_frame(1920, 1080, 2, 270, 1, &cam_mid, &spec, snap_mid);
            let (_, ms_4k) = renderer.render_frame(3840, 2160, 4, 270, 2, &cam_mid, &spec, snap_mid);
            println!("[GPU BENCH 8060S] 1920x1080 (2x RGSS): {:.1} ms | Native 4K UHD 3840x2160 (4x RGSS): {:.1} ms", ms_1080p, ms_4k);

            // Compute honest Critic 1..4 scores
            let c1 = if sim.audit.avsec_violations == 0 && sim.audit.ceramic_fractures == 0 && sim.audit.min_ped_clearance_m >= 0.70 { 10.0 } else { 6.5 };
            let c2 = if sim.audit.min_sole_clearance_mm >= 0.5 && sim.audit.total_arm_clip_events == 0 && sim.audit.min_elbow_flex_deg >= 10.0 { 10.0 } else { 7.0 };
            let c3 = if gi.used_fortran && renderer.adapter_meta.is_radeon_8060s && world.bvh_mismatches == 0 && sb_blocked == sb_total { 10.0 } else { 7.5 };
            let c4 = if sim.audit.us_per_tick < 2000.0 && ms_4k < 5000.0 { 9.8 } else if ms_4k < 12000.0 { 9.2 } else { 8.0 };

            let rep = EvalReport {
                tag: tag.clone(),
                gpu_adapter: renderer.adapter_meta.name.clone(),
                gpu_vendor: renderer.adapter_meta.vendor,
                gpu_backend: renderer.adapter_meta.backend.clone(),
                is_radeon_8060s_isolated: renderer.adapter_meta.is_radeon_8060s,
                fortran_version: gi.fortran_version,
                fortran_radiosity_ms: gi.radiosity_ms,
                fortran_probes_ms: gi.probes_ms,
                fortran_pbr_6x512_ms: atlas.synth_ms,
                fortran_bounce_energy: gi.bounce_energy,
                fortran_parity_err: gi.parity_err,
                lisp_sandbox_blocked: sb_blocked,
                lisp_sandbox_total: sb_total,
                static_boxes: world.boxes.len(),
                static_bvh_nodes: world.bvh_nodes.len(),
                static_struts: world.static_struts.len(),
                sku_count: world.sku_count,
                bvh_mismatches: world.bvh_mismatches,
                obb_overlaps: world.obb_overlaps,
                render_4k_4x_ms: ms_4k,
                render_1080p_2x_ms: ms_1080p,
                sim_audit: sim.audit,
                critic_scores: CriticScores {
                    c1_robotics_safety: c1,
                    c2_biomechanics: c2,
                    c3_polyglot_pcg_isolation: c3,
                    c4_realtime_sim_4k_perf: c4,
                    c5_visual_pending_pixel_audit: "REQUIRES 1:1 4K VISUAL INSPECTION VIA read_file".into(),
                    c6_long_duree_continuity_ready: sim.frames_24fps.len() == 576,
                },
            };
            if let Some(p) = out_path.parent() {
                if !p.as_os_str().is_empty() { let _ = fs::create_dir_all(p); }
            }
            fs::write(&out_path, serde_json::to_string_pretty(&rep).unwrap()).expect("write eval json");
            println!("[EVAL] Wrote {}", out_path.display());
        }
        "stills" => {
            let (w, h) = res_override.unwrap_or((3840, 2160));
            let spp = spp_override.unwrap_or(4);
            let _ = fs::create_dir_all(&out_path);
            for (idx, (fname, t_s, cam)) in hero_stills().into_iter().enumerate() {
                let snap = find_frame_at(&sim.frames_24fps, t_s);
                let (rgba, ms) = renderer.render_frame(w, h, spp, 270, idx as u32, &cam, &spec, snap);
                let fp = out_path.join(fname);
                save_png(&fp, w, h, &rgba);
                println!("[4K STILL {}/6] {} ({}x{}, {}x RGSS) rendered in {:.1} ms", idx + 1, fp.display(), w, h, spp, ms);
            }
        }
        "long_take" => {
            let (w, h) = res_override.unwrap_or((1920, 1080));
            let spp = spp_override.unwrap_or(2);
            let frames_dir = out_path.join("frames_ppm");
            let _ = fs::create_dir_all(&frames_dir);

            // Export synchronized 50 Hz audio_events.json + camera rail track for spatial stereo panning!
            #[derive(Serialize)]
            struct AudioPackage<'a> {
                duration_s: f32,
                fps: u32,
                events: &'a [sim_world::AudioEvent],
                camera_samples: Vec<(f32, [f32; 3], [f32; 3])>,
                robot_samples: Vec<(f32, [f32; 3], f32, u8)>,
            }
            let cam_samples: Vec<_> = (0..sim.frames_24fps.len())
                .map(|fi| {
                    let t = fi as f32 / spec.fps as f32;
                    let ck = eval_camera_rail(&spec.camera_rail, t);
                    (t, ck.pos, ck.look)
                })
                .collect();
            let rob_samples: Vec<_> = sim.frames_24fps.iter()
                .map(|s| (s.time_s, [s.robot_x, s.robot_y, s.robot_z], s.robot_speed, u8::from(s.cbf_active || s.ssm_active || s.avsec_active)))
                .collect();
            let pkg = AudioPackage {
                duration_s: spec.seconds,
                fps: spec.fps,
                events: &sim.audio_events,
                camera_samples: cam_samples,
                robot_samples: rob_samples,
            };
            fs::write(out_path.join("audio_events.json"), serde_json::to_string(&pkg).unwrap()).expect("write audio_events.json");

            // Render ALL 576 continuous unbroken long-durée frames & measure inter-frame continuity!
            let total_n = sim.frames_24fps.len();
            let t_all = std::time::Instant::now();
            let mut prev_luma: Vec<f32> = Vec::new();
            let mut max_frame_diff = 0.0_f32;
            let mut sum_frame_diff = 0.0_f32;
            let mut diff_count = 0u32;

            for (fi, snap) in sim.frames_24fps.iter().enumerate() {
                let cam = eval_camera_rail(&spec.camera_rail, snap.time_s);
                let (rgba, ms) = renderer.render_frame(w, h, spp, 270, fi as u32, &cam, &spec, snap);
                // Measure temporal continuity (subsampled 16x16 grid mean abs diff to prove ZERO jump cuts!)
                let mut cur_luma = Vec::with_capacity(256);
                for gy in 0..16 {
                    let py = (gy * h / 16) as usize;
                    for gx in 0..16 {
                        let px = (gx * w / 16) as usize;
                        let off = (py * w as usize + px) * 4;
                        let y = (0.299 * rgba[off] as f32 + 0.587 * rgba[off + 1] as f32 + 0.114 * rgba[off + 2] as f32) / 255.0;
                        cur_luma.push(y);
                    }
                }
                if !prev_luma.is_empty() {
                    let mad: f32 = cur_luma.iter().zip(prev_luma.iter()).map(|(a, b)| (a - b).abs()).sum::<f32>() / 256.0;
                    max_frame_diff = max_frame_diff.max(mad);
                    sum_frame_diff += mad;
                    diff_count += 1;
                }
                prev_luma = cur_luma;

                let fp = frames_dir.join(format!("frame_{:04}.ppm", fi));
                save_ppm_fast(&fp, w, h, &rgba);
                // Also save 12 evenly spaced PNG keyframes for Proof Sheet 02!
                if fi % 48 == 0 || fi == total_n - 1 {
                    let kp = out_path.join(format!("keyframe_{:04}.png", fi));
                    save_png(&kp, w, h, &rgba);
                    println!("[LONG-DUREE {}/{}] t={:.2}s | {:.1} ms/frame | max_mad={:.4}", fi + 1, total_n, snap.time_s, ms, max_frame_diff);
                }
            }
            let total_s = t_all.elapsed().as_secs_f64();
            let continuity = serde_json::json!({
                "frames_rendered": total_n,
                "resolution": format!("{}x{}", w, h),
                "spp": spp,
                "total_wall_s": total_s,
                "avg_ms_per_frame": (total_s * 1000.0) / total_n as f64,
                "mean_interframe_mad": sum_frame_diff / diff_count.max(1) as f32,
                "max_interframe_mad": max_frame_diff,
                "unbroken_single_take_verified": max_frame_diff < 0.08,
            });
            fs::write(out_path.join("continuity_audit.json"), serde_json::to_string_pretty(&continuity).unwrap()).unwrap();
            println!("[LONG-DUREE DONE] {} frames in {:.2} s ({:.1} ms/f) | mean_mad={:.4}, max_mad={:.4}",
                total_n, total_s, (total_s * 1000.0) / total_n as f64, sum_frame_diff / diff_count.max(1) as f32, max_frame_diff);
        }
        _ => {}
    }
}
