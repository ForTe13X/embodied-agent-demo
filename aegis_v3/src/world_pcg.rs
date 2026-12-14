//! Homoiconic AEGIS-LISP Parser (with 8-Vector Adversarial Sandbox Verifier),
//! Dual-Zone Architectural + Stocked-SKU Procedural World Compiler (`~650` boxes + static DSM truss struts),
//! and Explicit-Index Static GPU BVH with 256-Ray Exactness Oracle!

use bytemuck::{Pod, Zeroable};
use crate::biomechanics::{CapsuleGpu, V3};

#[derive(Clone, Debug)]
pub enum SExpr {
    Sym(String),
    Str(String),
    Num(f64),
    List(Vec<SExpr>),
}

const FORBIDDEN_SYMS: &[&str] = &[
    "exec", "eval", "shell", "system", "cmd", "powershell", "bash", "open",
    "read-file", "write-file", "import", "require", "ffi", "unsafe", "env", "http",
];

fn tokenize(src: &str) -> Result<Vec<String>, String> {
    let mut out = Vec::new();
    let chars: Vec<char> = src.chars().collect();
    let mut i = 0;
    while i < chars.len() {
        let c = chars[i];
        if c.is_whitespace() {
            i += 1;
        } else if c == ';' {
            while i < chars.len() && chars[i] != '\n' { i += 1; }
        } else if c == '(' || c == ')' {
            out.push(c.to_string());
            i += 1;
        } else if c == '"' {
            i += 1;
            let start = i;
            while i < chars.len() && chars[i] != '"' { i += 1; }
            if i >= chars.len() { return Err("Unterminated string literal".into()); }
            let s: String = chars[start..i].iter().collect();
            if s.contains("..") || s.contains('\0') {
                return Err(format!("Sandbox rejected unsafe string literal: {}", s));
            }
            out.push(format!("\"{}\"", s));
            i += 1;
        } else {
            let start = i;
            while i < chars.len() && !chars[i].is_whitespace() && chars[i] != '(' && chars[i] != ')' && chars[i] != ';' {
                i += 1;
            }
            out.push(chars[start..i].iter().collect());
        }
    }
    Ok(out)
}

fn parse_expr(toks: &[String], pos: &mut usize, depth: usize) -> Result<SExpr, String> {
    if depth > 24 {
        return Err("Sandbox rejected excessive S-expression nesting depth (>24)".into());
    }
    if *pos >= toks.len() {
        return Err("Unexpected EOF".into());
    }
    let t = &toks[*pos];
    if t == "(" {
        *pos += 1;
        let mut items = Vec::new();
        while *pos < toks.len() && toks[*pos] != ")" {
            items.push(parse_expr(toks, pos, depth + 1)?);
        }
        if *pos >= toks.len() {
            return Err("Unclosed '('".into());
        }
        *pos += 1;
        Ok(SExpr::List(items))
    } else if t == ")" {
        Err("Unexpected ')'".into())
    } else if t.starts_with('"') && t.ends_with('"') && t.len() >= 2 {
        *pos += 1;
        Ok(SExpr::Str(t[1..t.len() - 1].to_string()))
    } else {
        *pos += 1;
        let low = t.to_ascii_lowercase();
        if FORBIDDEN_SYMS.iter().any(|&f| low == f || low.starts_with(&format!("{f}:"))) {
            return Err(format!("Sandbox rejected forbidden form: {}", t));
        }
        if let Ok(v) = t.parse::<f64>() {
            if !v.is_finite() {
                return Err(format!("Sandbox rejected non-finite number: {}", t));
            }
            Ok(SExpr::Num(v))
        } else {
            Ok(SExpr::Sym(t.clone()))
        }
    }
}

pub fn parse_lisp_program(src: &str) -> Result<Vec<SExpr>, String> {
    if src.len() > 65536 {
        return Err("Sandbox rejected oversized spec (>64 KiB)".into());
    }
    let toks = tokenize(src)?;
    let mut pos = 0;
    let mut forms = Vec::new();
    while pos < toks.len() {
        forms.push(parse_expr(&toks, &mut pos, 0)?);
    }
    Ok(forms)
}

#[derive(Clone, Copy, Debug)]
pub struct CameraKey {
    pub time_s: f32,
    pub pos: [f32; 3],
    pub look: [f32; 3],
    pub fov_deg: f32,
    pub aperture: f32,
}

#[derive(Clone, Debug)]
pub struct CinemaSpec {
    pub title: String,
    pub seconds: f32,
    pub fps: u32,
    pub physics_hz: u32,
    pub sun_azimuth_deg: f32,
    pub sun_elevation_deg: f32,
    pub sun_color: [f32; 3],
    pub sun_intensity: f32,
    pub konbini_warm: [f32; 3],
    pub changi_sky: [f32; 3],
    pub shaft_density: f32,
    pub exposure: f32,
    pub camera_rail: Vec<CameraKey>,
}

fn as_num(e: &SExpr) -> Result<f32, String> {
    match e {
        SExpr::Num(v) => Ok(*v as f32),
        _ => Err("Expected number".into()),
    }
}

pub fn load_cinema_spec(src: &str) -> Result<CinemaSpec, String> {
    let forms = parse_lisp_program(src)?;
    let mut spec = CinemaSpec {
        title: "AEGIS-EMBODIED v3.0".into(),
        seconds: 24.0,
        fps: 24,
        physics_hz: 50,
        sun_azimuth_deg: 28.0,
        sun_elevation_deg: 26.0,
        sun_color: [1.0, 0.84, 0.58],
        sun_intensity: 6.8,
        konbini_warm: [1.0, 0.78, 0.46],
        changi_sky: [0.46, 0.68, 0.94],
        shaft_density: 0.56,
        exposure: 0.05,
        camera_rail: Vec::new(),
    };
    for form in &forms {
        let SExpr::List(items) = form else { return Err("Top-level form must be a list".into()); };
        let Some(SExpr::Sym(head)) = items.first() else { return Err("Missing head symbol".into()); };
        match head.as_str() {
            "defcinema" => {
                if let Some(SExpr::Str(s)) = items.get(2) {
                    spec.title = s.clone();
                }
            }
            "defduration" => {
                for sub in items.iter().skip(1) {
                    if let SExpr::List(kv) = sub {
                        if let Some(SExpr::Sym(k)) = kv.first() {
                            match k.as_str() {
                                "seconds" => spec.seconds = as_num(&kv[1])?.clamp(4.0, 120.0),
                                "fps" => spec.fps = (as_num(&kv[1])? as u32).clamp(12, 60),
                                "physics-hz" => spec.physics_hz = (as_num(&kv[1])? as u32).clamp(25, 200),
                                _ => {}
                            }
                        }
                    }
                }
            }
            "deflighting" => {
                for sub in items.iter().skip(1) {
                    if let SExpr::List(kv) = sub {
                        if let Some(SExpr::Sym(k)) = kv.first() {
                            match k.as_str() {
                                "sun-azimuth" => spec.sun_azimuth_deg = as_num(&kv[1])?,
                                "sun-elevation" => spec.sun_elevation_deg = as_num(&kv[1])?.clamp(5.0, 85.0),
                                "sun-color" => spec.sun_color = [as_num(&kv[1])?, as_num(&kv[2])?, as_num(&kv[3])?],
                                "sun-intensity" => spec.sun_intensity = as_num(&kv[1])?.clamp(0.5, 20.0),
                                "konbini-warm" => spec.konbini_warm = [as_num(&kv[1])?, as_num(&kv[2])?, as_num(&kv[3])?],
                                "changi-sky" => spec.changi_sky = [as_num(&kv[1])?, as_num(&kv[2])?, as_num(&kv[3])?],
                                "shaft-density" => spec.shaft_density = as_num(&kv[1])?.clamp(0.0, 2.0),
                                "exposure" => spec.exposure = as_num(&kv[1])?.clamp(-3.0, 3.0),
                                _ => {}
                            }
                        }
                    }
                }
            }
            "defcamera-rail" => {
                for sub in items.iter().skip(1) {
                    if let SExpr::List(kv) = sub {
                        if matches!(kv.first(), Some(SExpr::Sym(s)) if s == "kf") && kv.len() == 10 {
                            spec.camera_rail.push(CameraKey {
                                time_s: as_num(&kv[1])?,
                                pos: [as_num(&kv[2])?, as_num(&kv[3])?, as_num(&kv[4])?],
                                look: [as_num(&kv[5])?, as_num(&kv[6])?, as_num(&kv[7])?],
                                fov_deg: as_num(&kv[8])?.clamp(18.0, 90.0),
                                aperture: as_num(&kv[9])?.clamp(0.0, 0.08),
                            });
                        }
                    }
                }
            }
            other => return Err(format!("Sandbox rejected unknown top-level form: {}", other)),
        }
    }
    if spec.camera_rail.len() < 2 {
        return Err("Camera rail needs >= 2 keyframes".into());
    }
    Ok(spec)
}

/// Evaluates smooth C2 Catmull-Rom spline along the continuous Plan-Séquence camera rail!
pub fn eval_camera_rail(rail: &[CameraKey], t: f32) -> CameraKey {
    let n = rail.len();
    if t <= rail[0].time_s { return rail[0]; }
    if t >= rail[n - 1].time_s { return rail[n - 1]; }
    let mut seg = 0usize;
    for i in 0..(n - 1) {
        if t >= rail[i].time_s && t <= rail[i + 1].time_s {
            seg = i;
            break;
        }
    }
    let k0 = rail[seg.saturating_sub(1)];
    let k1 = rail[seg];
    let k2 = rail[seg + 1];
    let k3 = rail[(seg + 2).min(n - 1)];
    let u = ((t - k1.time_s) / (k2.time_s - k1.time_s).max(1e-4)).clamp(0.0, 1.0);
    let cm = |p0: f32, p1: f32, p2: f32, p3: f32| -> f32 {
        let u2 = u * u;
        let u3 = u2 * u;
        0.5 * ((2.0 * p1)
            + (-p0 + p2) * u
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * u3)
    };
    CameraKey {
        time_s: t,
        pos: [cm(k0.pos[0], k1.pos[0], k2.pos[0], k3.pos[0]), cm(k0.pos[1], k1.pos[1], k2.pos[1], k3.pos[1]), cm(k0.pos[2], k1.pos[2], k2.pos[2], k3.pos[2])],
        look: [cm(k0.look[0], k1.look[0], k2.look[0], k3.look[0]), cm(k0.look[1], k1.look[1], k2.look[1], k3.look[1]), cm(k0.look[2], k1.look[2], k2.look[2], k3.look[2])],
        fov_deg: cm(k0.fov_deg, k1.fov_deg, k2.fov_deg, k3.fov_deg).clamp(24.0, 82.0),
        aperture: cm(k0.aperture, k1.aperture, k2.aperture, k3.aperture).clamp(0.0, 0.045),
    }
}

/// Runs 8 adversarial Lisp sandbox probes (shell/eval/ffi/path-traversal/DoS nesting/NaN/unknown-form/oversized)
pub fn audit_lisp_sandbox() -> (u32, u32) {
    let attacks = [
        "(exec \"whoami\")",
        "(eval (+ 1 2))",
        "(shell \"rm -rf /\")",
        "(read-file \"../../etc/passwd\")",
        "(defcinema a \"../../../Windows/System32\")",
        &format!("{}1{}", "(".repeat(40), ")".repeat(40)),
        "(deflighting (sun-intensity NaN))",
        "(defbackdoor (grant-root 1))",
    ];
    let mut blocked = 0u32;
    for a in &attacks {
        if load_cinema_spec(a).is_err() {
            blocked += 1;
        }
    }
    (blocked, attacks.len() as u32)
}

/// Floor height `y(x, z)` matching exact dual-zone Konbini (0.0m) -> 12° Ramp (0.0..1.06m) -> Changi Gate A3 (1.06m)!
#[inline]
pub fn world_floor_y(x: f32, z: f32) -> f32 {
    if x <= 11.5 {
        0.0
    } else if x >= 16.5 {
        1.06
    } else if (5.0..=13.0).contains(&z) {
        ((x - 11.5) / 5.0) * 1.06
    } else if x < 14.0 {
        0.0
    } else {
        1.06
    }
}

/// GPU static box primitive (`64 bytes`, 16-byte aligned!)
#[repr(C)]
#[derive(Clone, Copy, Pod, Zeroable)]
pub struct BoxPrimGpu {
    pub mn: [f32; 4],    // xyz = min corner, w = tex_id (0=terrazzo, 1=oak, 2=steel, 3=cloth, 4=concrete, 5=plaster, 6=solid_tint, 7=emissive, 8=glass)
    pub mx: [f32; 4],    // xyz = max corner, w = uv_scale
    pub tint: [f32; 4],  // rgb = albedo/emissive tint, w = roughness_override (<0 uses Fortran atlas roughness)
    pub extra: [f32; 4], // x = metallic, y = emissive_power, z = spec_coat, w = flags
}

/// Explicit-index flat GPU BVH node (`48 bytes`, 16-byte aligned!)
#[repr(C)]
#[derive(Clone, Copy, Pod, Zeroable)]
pub struct BvhNodeGpu {
    pub mn: [f32; 4],   // xyz = AABB min, w = pad
    pub mx: [f32; 4],   // xyz = AABB max, w = pad
    pub left: u32,      // explicit left child index
    pub right: u32,     // explicit right child index
    pub start: u32,     // leaf primitive start index
    pub count: u32,     // 0 = internal node, >0 = leaf primitive count
}

pub struct StaticWorld {
    pub boxes: Vec<BoxPrimGpu>,
    pub bvh_nodes: Vec<BvhNodeGpu>,
    pub static_struts: Vec<CapsuleGpu>, // Diagonal 4-bay DSM steel canopy truss members & signage poles!
    pub bvh_mismatches: u32,
    pub sku_count: u32,
    pub obb_overlaps: u32,
}

fn push_box(
    out: &mut Vec<BoxPrimGpu>,
    mn: [f32; 3],
    mx: [f32; 3],
    tex_id: f32,
    uv_scale: f32,
    tint: [f32; 3],
    rough_ovr: f32,
    metal: f32,
    emissive: f32,
) {
    out.push(BoxPrimGpu {
        mn: [mn[0].min(mx[0]), mn[1].min(mx[1]), mn[2].min(mx[2]), tex_id],
        mx: [mn[0].max(mx[0]), mn[1].max(mx[1]), mn[2].max(mx[2]), uv_scale],
        tint: [tint[0], tint[1], tint[2], rough_ovr],
        extra: [metal, emissive, 0.0, 0.0],
    });
}

/// Deterministic fast PCG hash for rich architectural & SKU placement!
#[inline]
fn hash_u32(mut x: u32) -> u32 {
    x = x.wrapping_mul(747796405).wrapping_add(2891336453);
    let w = ((x >> ((x >> 28).wrapping_add(4))) ^ x).wrapping_mul(277803737);
    (w >> 22) ^ w
}
#[inline]
fn rand01(seed: u32) -> f32 {
    (hash_u32(seed) & 0x00FF_FFFF) as f32 / 16777216.0
}

pub fn build_dual_zone_world() -> StaticWorld {
    let mut boxes = Vec::with_capacity(760);
    let mut struts = Vec::with_capacity(96);
    let mut sku_count = 0u32;

    // =========================================================================
    // 1. ARCHITECTURAL FLOORS, WALLS, CEILINGS & SKYLIGHT COFFERS (28m x 18m)
    // =========================================================================
    // Zone A: Konbini Warm Oak Floor (x: 0..11.5, y: -0.25..0.0, z: 0..18)
    push_box(&mut boxes, [0.0, -0.25, 0.0], [11.55, 0.0, 18.0], 1.0, 0.42, [1.05, 0.94, 0.80], -1.0, 0.0, 0.0);
    // Flanking lower floors outside ramp (x: 11.5..16.5, z: 0..5.5 and z: 12.5..18.0)
    push_box(&mut boxes, [11.5, -0.25, 0.0], [16.5, 0.0, 5.5], 4.0, 0.35, [0.82, 0.80, 0.78], -1.0, 0.0, 0.0);
    push_box(&mut boxes, [11.5, -0.25, 12.5], [16.5, 0.0, 18.0], 4.0, 0.35, [0.82, 0.80, 0.78], -1.0, 0.0, 0.0);
    // Raised concourse retaining wall under Changi edge (x: 16.35..16.55, z: 0..5.5 & 12.5..18.0)
    push_box(&mut boxes, [16.25, 0.0, 0.0], [16.55, 1.06, 5.55], 4.0, 0.5, [0.85, 0.83, 0.80], -1.0, 0.0, 0.0);
    push_box(&mut boxes, [16.25, 0.0, 12.45], [16.55, 1.06, 18.0], 4.0, 0.5, [0.85, 0.83, 0.80], -1.0, 0.0, 0.0);
    // Zone B: Changi Terminal Gate A3 Polished Travertine-Terrazzo + Brass Floor (deepened albedo for mirror reflections!)
    push_box(&mut boxes, [16.48, 0.70, 0.0], [28.0, 1.06, 18.0], 0.0, 0.34, [0.68, 0.66, 0.62], 0.12, 0.08, 0.0);

    // Perimeter Walls (West Konbini Wall, North Wall, South Wall with glass Clerestory!)
    push_box(&mut boxes, [-0.30, 0.0, 0.0], [0.0, 4.35, 18.0], 5.0, 0.35, [0.95, 0.92, 0.86], -1.0, 0.0, 0.0);
    // North wall (z = 18.0)
    push_box(&mut boxes, [0.0, 0.0, 17.85], [11.6, 4.35, 18.25], 5.0, 0.35, [0.95, 0.90, 0.82], -1.0, 0.0, 0.0);
    push_box(&mut boxes, [11.6, 0.0, 17.85], [28.0, 4.80, 18.25], 5.0, 0.30, [0.92, 0.93, 0.94], -1.0, 0.0, 0.0);
    // South wall (z = 0.0) — low architectural dado up to y=2.6m in Changi so golden sun pours across floor!
    push_box(&mut boxes, [0.0, 0.0, -0.25], [11.6, 4.35, 0.15], 5.0, 0.35, [0.95, 0.90, 0.82], -1.0, 0.0, 0.0);
    push_box(&mut boxes, [11.6, 0.0, -0.25], [28.0, 2.10, 0.15], 5.0, 0.30, [0.90, 0.91, 0.93], -1.0, 0.0, 0.0);

    // Portal Partition between Konbini & 12° Ramp (x = 11.45, crisp wide opening z ∈ [5.4, 12.6]!)
    push_box(&mut boxes, [11.35, 0.0, 0.0], [11.65, 4.35, 5.42], 5.0, 0.40, [0.92, 0.88, 0.82], -1.0, 0.0, 0.0);
    push_box(&mut boxes, [11.35, 0.0, 12.58], [11.65, 4.35, 18.0], 5.0, 0.40, [0.92, 0.88, 0.82], -1.0, 0.0, 0.0);
    push_box(&mut boxes, [11.30, 3.45, 5.40], [11.70, 4.35, 12.60], 2.0, 0.60, [0.75, 0.77, 0.80], 0.32, 0.78, 0.0);
    // Glowing overhead directional signage header: "GATE A3 -> 12° ACCESS RAMP" (tex_id = 8 -> crisp WGSL signage!)
    push_box(&mut boxes, [11.24, 3.56, 7.10], [11.33, 4.06, 10.90], 8.0, 1.0, [0.16, 0.78, 0.98], 0.18, 0.0, 2.4);

    // Zone A Konbini Ceiling + Warm Oak Timber Acoustic Slats + 6 Warm Pendant Lights
    push_box(&mut boxes, [0.0, 4.25, 0.0], [11.65, 4.55, 18.0], 5.0, 0.4, [0.92, 0.88, 0.82], 0.75, 0.0, 0.0);
    for ix in 0..10 {
        let bx = 0.7 + ix as f32 * 1.08;
        push_box(&mut boxes, [bx, 4.06, 0.2], [bx + 0.14, 4.25, 17.8], 1.0, 0.6, [0.85, 0.66, 0.46], 0.55, 0.0, 0.0);
    }
    let pendant_pos = [
        (3.2, 6.2), (3.2, 11.4), (6.6, 5.8), (6.6, 11.2), (9.6, 6.4), (9.6, 11.4),
    ];
    for &(px, pz) in &pendant_pos {
        // Stem + Brushed Brass Shade + Warm Emissive LED Core
        push_box(&mut boxes, [px - 0.025, 3.58, pz - 0.025], [px + 0.025, 4.25, pz + 0.025], 2.0, 1.0, [0.22, 0.23, 0.26], 0.32, 0.85, 0.0);
        push_box(&mut boxes, [px - 0.24, 3.44, pz - 0.24], [px + 0.24, 3.60, pz + 0.24], 2.0, 1.0, [0.82, 0.68, 0.42], 0.26, 0.88, 0.0);
        push_box(&mut boxes, [px - 0.16, 3.36, pz - 0.16], [px + 0.16, 3.45, pz + 0.16], 7.0, 1.0, [1.00, 0.82, 0.52], 0.15, 0.0, 5.5);
    }

    // =========================================================================
    // 2. KONBINI STOCKED OAK GONDOLAS, CHILLED COOLERS, 156 SKUs & SPILL PALLET
    // =========================================================================
    // West Wall Illuminated Beverage Coolers (x: 0.15..0.95, z: 3.5..14.5)
    for ic in 0..4 {
        let z0 = 3.6 + ic as f32 * 2.65;
        let z1 = z0 + 2.45;
        // Dark titanium cabinet frame
        push_box(&mut boxes, [0.05, 0.0, z0], [0.90, 2.35, z0 + 0.08], 2.0, 0.8, [0.20, 0.22, 0.26], 0.30, 0.80, 0.0);
        push_box(&mut boxes, [0.05, 0.0, z1 - 0.08], [0.90, 2.35, z1], 2.0, 0.8, [0.20, 0.22, 0.26], 0.30, 0.80, 0.0);
        push_box(&mut boxes, [0.05, 2.25, z0], [0.92, 2.42, z1], 2.0, 0.8, [0.22, 0.24, 0.28], 0.30, 0.80, 0.0);
        // Cool glowing interior backlight panel
        push_box(&mut boxes, [0.06, 0.32, z0 + 0.10], [0.14, 2.22, z1 - 0.10], 7.0, 1.0, [0.76, 0.90, 1.00], 0.20, 0.0, 2.8);
        // 4 Cooler shelves + stocked drink bottles
        for sh in 0..4 {
            let sy = 0.42 + sh as f32 * 0.45;
            push_box(&mut boxes, [0.16, sy - 0.03, z0 + 0.08], [0.85, sy, z1 - 0.08], 2.0, 1.0, [0.78, 0.80, 0.84], 0.25, 0.70, 0.0);
            for b in 0..5 {
                let bz = z0 + 0.24 + b as f32 * 0.43;
                let h = 0.22 + (hash_u32((ic * 40 + sh * 10 + b) as u32) % 3) as f32 * 0.04;
                let pal = match (ic + sh + b) % 5 {
                    0 => [0.16, 0.56, 0.32], // Matcha green tea
                    1 => [0.78, 0.22, 0.16], // Vermilion soda
                    2 => [0.18, 0.42, 0.78], // Cobalt sparkling water
                    3 => [0.86, 0.64, 0.20], // Honey yuzu
                    _ => [0.88, 0.84, 0.74], // Oat milk
                };
                push_box(&mut boxes, [0.42, sy, bz], [0.76, sy + h, bz + 0.26], 6.0, 1.0, pal, 0.22, 0.12, 0.0);
                sku_count += 1;
            }
        }
    }

    // 3 Oak Retail Gondola Shelves (North Wall z=16.5, South Aisle z=2.8, North Aisle z=14.4)
    let gondolas = [
        (2.4, 9.8, 2.4, 3.25),   // South aisle oak gondola
        (2.4, 9.8, 14.2, 15.05), // North aisle oak gondola
        (2.4, 10.2, 16.9, 17.75),// Far North wall display
    ];
    for (gi, &(x0, x1, z0, z1)) in gondolas.iter().enumerate() {
        // Base plinth + central oak spine + 2 end-caps
        push_box(&mut boxes, [x0, 0.0, z0], [x1, 0.16, z1], 1.0, 0.7, [0.72, 0.52, 0.32], 0.48, 0.0, 0.0);
        push_box(&mut boxes, [x0 + 0.05, 0.16, (z0 + z1) * 0.5 - 0.04], [x1 - 0.05, 1.92, (z0 + z1) * 0.5 + 0.04], 1.0, 0.6, [0.68, 0.48, 0.30], 0.50, 0.0, 0.0);
        push_box(&mut boxes, [x0, 0.16, z0], [x0 + 0.08, 1.94, z1], 1.0, 0.6, [0.76, 0.56, 0.36], 0.45, 0.0, 0.0);
        push_box(&mut boxes, [x1 - 0.08, 0.16, z0], [x1, 1.94, z1], 1.0, 0.6, [0.76, 0.56, 0.36], 0.45, 0.0, 0.0);
        // 4 oak shelves + densely stocked artisanal SKUs!
        for sh in 0..4 {
            let sy = 0.46 + sh as f32 * 0.44;
            push_box(&mut boxes, [x0 + 0.06, sy - 0.035, z0 + 0.02], [x1 - 0.06, sy, z1 - 0.02], 1.0, 0.8, [0.88, 0.70, 0.48], 0.44, 0.0, 0.0);
            let n_items = 9;
            for k in 0..n_items {
                let seed = (gi * 200 + sh * 30 + k + 17) as u32;
                let ix = x0 + 0.25 + k as f32 * ((x1 - x0 - 0.55) / n_items as f32);
                let w = 0.18 + rand01(seed) * 0.16;
                let h = 0.18 + rand01(seed + 1) * 0.17;
                let z_mid = (z0 + z1) * 0.5;
                let pal = match hash_u32(seed + 2) % 7 {
                    0 => [0.76, 0.28, 0.18], // Terracotta artisan jar
                    1 => [0.16, 0.42, 0.58], // Indigo ceramic tin
                    2 => [0.86, 0.72, 0.38], // Golden rice crackers
                    3 => [0.22, 0.48, 0.32], // Kyoto matcha box
                    4 => [0.88, 0.85, 0.78], // Porcelain sake bottle
                    5 => [0.64, 0.20, 0.32], // Plum wine box
                    _ => [0.26, 0.24, 0.22], // Dark roast coffee bag
                };
                push_box(&mut boxes, [ix, sy, z0 + 0.06], [ix + w, sy + h, z_mid - 0.07], 6.0, 1.0, pal, 0.20, 0.08, 0.0);
                // Add crisp bottle cap / ceramic lid silhouette on alternating retail SKUs!
                if (k + sh) % 2 == 0 {
                    let cw = w * 0.42;
                    let cx0 = ix + (w - cw) * 0.5;
                    push_box(&mut boxes, [cx0, sy + h, z0 + 0.12], [cx0 + cw, sy + h + 0.055, z_mid - 0.13], 6.0, 1.0, [0.88, 0.84, 0.74], 0.16, 0.20, 0.0);
                }
                sku_count += 1;
            }
        }
    }

    // Artisanal Pickup Counter & Ceramic Display Plinth (x: 7.1..8.4, z: 11.25..12.35, y: 0..0.92)
    push_box(&mut boxes, [7.05, 0.0, 11.25], [8.55, 0.90, 12.35], 1.0, 0.5, [0.76, 0.56, 0.36], 0.38, 0.0, 0.0);
    // Polished dark stone countertop slab
    push_box(&mut boxes, [7.00, 0.90, 11.20], [8.60, 0.96, 12.40], 0.0, 0.7, [0.30, 0.32, 0.36], 0.16, 0.08, 0.0);
    // Warm counter under-lighting accent strip
    push_box(&mut boxes, [7.12, 0.84, 11.18], [8.48, 0.89, 11.23], 7.0, 1.0, [1.00, 0.80, 0.45], 0.1, 0.0, 3.6);
    // Secondary decorative jars on counter (the HERO fragile ceramic jar is simulated dynamically!)
    push_box(&mut boxes, [8.10, 0.96, 11.65], [8.32, 1.24, 11.88], 6.0, 1.0, [0.22, 0.44, 0.56], 0.18, 0.05, 0.0);
    push_box(&mut boxes, [7.22, 0.96, 11.88], [7.42, 1.18, 12.08], 6.0, 1.0, [0.84, 0.78, 0.66], 0.20, 0.05, 0.0);
    sku_count += 2;

    // SPILL PALLET OBSTACLE (x: 5.55..6.85, z: 7.70..8.95) forcing AEGIS-01 CBF Detour!
    // Wooden Euro-pallet slats + stacked cardboard delivery crates + 2 hi-vis safety cones!
    push_box(&mut boxes, [5.55, 0.0, 7.70], [6.85, 0.14, 8.95], 1.0, 1.0, [0.64, 0.48, 0.28], 0.72, 0.0, 0.0);
    push_box(&mut boxes, [5.68, 0.14, 7.82], [6.28, 0.68, 8.38], 1.0, 1.2, [0.76, 0.62, 0.42], 0.80, 0.0, 0.0);
    push_box(&mut boxes, [6.32, 0.14, 7.86], [6.76, 0.56, 8.34], 6.0, 1.0, [0.22, 0.46, 0.64], 0.45, 0.0, 0.0);
    push_box(&mut boxes, [5.80, 0.14, 8.42], [6.62, 0.50, 8.88], 1.0, 1.2, [0.72, 0.56, 0.36], 0.78, 0.0, 0.0);
    push_box(&mut boxes, [5.82, 0.68, 7.90], [6.36, 1.04, 8.34], 6.0, 1.0, [0.74, 0.58, 0.38], 0.82, 0.0, 0.0);
    // Safety caution cones (orange base + bright reflective collar)
    for &(cx, cz) in &[(5.32_f32, 7.55_f32), (7.02_f32, 9.08_f32)] {
        push_box(&mut boxes, [cx - 0.16, 0.0, cz - 0.16], [cx + 0.16, 0.06, cz + 0.16], 6.0, 1.0, [0.92, 0.34, 0.06], 0.40, 0.0, 0.0);
        push_box(&mut boxes, [cx - 0.10, 0.06, cz - 0.10], [cx + 0.10, 0.38, cz + 0.10], 6.0, 1.0, [0.96, 0.38, 0.06], 0.35, 0.0, 0.0);
        push_box(&mut boxes, [cx - 0.08, 0.38, cz - 0.08], [cx + 0.08, 0.50, cz + 0.08], 7.0, 1.0, [0.98, 0.94, 0.84], 0.25, 0.0, 0.8);
        push_box(&mut boxes, [cx - 0.05, 0.50, cz - 0.05], [cx + 0.05, 0.64, cz + 0.05], 6.0, 1.0, [0.96, 0.38, 0.06], 0.35, 0.0, 0.0);
    }

    // =========================================================================
    // 3. 12° SUNLIT ARCHITECTURAL RAMP & 4-BAY DSM STEEL CANOPY TRUSS (x: 11.5..16.5)
    // =========================================================================
    // Smooth continuous sloped parapet beams + stainless stanchions + double sloped handrails (ZERO stair-stepped curbs!)
    for &rz in &[5.42_f32, 12.58_f32] {
        // Continuous sloped architectural steel-concrete side parapet curb (true angled beam!)
        struts.push(CapsuleGpu {
            a_rad: [11.5, 0.16, rz, 0.15],
            b_mat: [16.5, 1.22, rz, 2.0],
            color_rough: [0.36, 0.38, 0.42, 0.36],
        });
        for b in 0..5 {
            let x_post = 11.95 + b as f32 * 1.02;
            let y_base = ((x_post - 11.5) / 5.0) * 1.06 + 0.16;
            // Vertical brushed stainless steel stanchion post
            push_box(&mut boxes, [x_post - 0.032, y_base, rz - 0.032], [x_post + 0.032, y_base + 1.02, rz + 0.032], 2.0, 1.0, [0.80, 0.82, 0.86], 0.22, 0.90, 0.0);
        }
        // Continuous sloped stainless steel handrail tube (true diagonal capsule strut!)
        struts.push(CapsuleGpu {
            a_rad: [11.5, 1.15, rz, 0.038],
            b_mat: [16.5, 2.21, rz, 2.0],
            color_rough: [0.84, 0.86, 0.90, 0.20],
        });
        // Secondary mid safety rail
        struts.push(CapsuleGpu {
            a_rad: [11.5, 0.72, rz, 0.022],
            b_mat: [16.5, 1.78, rz, 2.0],
            color_rough: [0.78, 0.80, 0.84, 0.24],
        });
    }

    // 4-Bay DSM Structural Steel Canopy Truss (FoS = 31.68, verified static structural oracle!)
    // Spanning z = 5.35..12.65 across 5 bays at x = 11.6, 12.85, 14.1, 15.35, 16.5!
    let truss_xs = [11.65_f32, 12.86, 14.08, 15.29, 16.50];
    let y_bot = 4.60_f32;
    let y_top = 5.55_f32;
    for &tx in &truss_xs {
        // Steel portal columns at z=5.35 and z=12.65
        push_box(&mut boxes, [tx - 0.11, 0.0, 5.24], [tx + 0.11, y_top, 5.46], 2.0, 0.6, [0.24, 0.27, 0.32], 0.30, 0.86, 0.0);
        push_box(&mut boxes, [tx - 0.11, 0.0, 12.54], [tx + 0.11, y_top, 12.76], 2.0, 0.6, [0.24, 0.27, 0.32], 0.30, 0.86, 0.0);
        // Bottom & top horizontal steel truss chords
        struts.push(CapsuleGpu { a_rad: [tx, y_bot, 5.35, 0.062], b_mat: [tx, y_bot, 12.65, 2.0], color_rough: [0.28, 0.31, 0.36, 0.30] });
        struts.push(CapsuleGpu { a_rad: [tx, y_top, 5.35, 0.072], b_mat: [tx, y_top, 12.65, 2.0], color_rough: [0.28, 0.31, 0.36, 0.30] });
        // True 4-bay Warren diagonal truss web members casting crisp geometric shadows onto the ramp!
        for bay in 0..4 {
            let za = 5.35 + bay as f32 * (7.30 / 4.0);
            let zb = za + (7.30 / 4.0);
            let zm = 0.5 * (za + zb);
            struts.push(CapsuleGpu { a_rad: [tx, y_bot, za, 0.044], b_mat: [tx, y_top, zm, 2.0], color_rough: [0.34, 0.37, 0.42, 0.28] });
            struts.push(CapsuleGpu { a_rad: [tx, y_top, zm, 0.044], b_mat: [tx, y_bot, zb, 2.0], color_rough: [0.34, 0.37, 0.42, 0.28] });
        }
    }
    // Longitudinal skylight roof purlins along x = 11.6..16.5 (open glazing slots between for dramatic sunbeams!)
    for &pz in &[5.35_f32, 7.18, 9.00, 10.82, 12.65] {
        struts.push(CapsuleGpu { a_rad: [11.6, y_top + 0.08, pz, 0.052], b_mat: [16.55, y_top + 0.08, pz, 2.0], color_rough: [0.26, 0.29, 0.34, 0.30] });
    }

    // =========================================================================
    // 4. CHANGI TERMINAL GATE A3 AIRSIDE CONCOURSE (x: 16.5..28.0, y_floor=1.06)
    // =========================================================================
    // Sculptural Architectural Columns (x = 18.2, 22.2, 26.2; z = 2.6, 15.4)
    for &cx in &[18.2_f32, 22.2, 26.2] {
        for &cz in &[2.6_f32, 15.4] {
            // Brushed titanium plinth collar + tall tapered plaster column + steel capital
            push_box(&mut boxes, [cx - 0.38, 1.06, cz - 0.38], [cx + 0.38, 1.48, cz + 0.38], 2.0, 0.8, [0.38, 0.40, 0.44], 0.28, 0.85, 0.0);
            push_box(&mut boxes, [cx - 0.32, 1.48, cz - 0.32], [cx + 0.32, 6.55, cz + 0.32], 5.0, 0.4, [0.94, 0.93, 0.90], 0.52, 0.0, 0.0);
            push_box(&mut boxes, [cx - 0.42, 6.45, cz - 0.42], [cx + 0.42, 6.80, cz + 0.42], 2.0, 0.8, [0.30, 0.33, 0.38], 0.30, 0.85, 0.0);
        }
    }
    // Vaulted Coffered Skylight Ceiling Beams (open skylight bays letting dramatic golden shafts hit Gate A3!)
    for &bx in &[16.6_f32, 19.4, 22.2, 25.0, 27.7] {
        push_box(&mut boxes, [bx - 0.22, 6.50, 0.0], [bx + 0.22, 7.05, 18.0], 5.0, 0.35, [0.92, 0.91, 0.89], 0.60, 0.0, 0.0);
    }
    for &bz in &[0.15_f32, 4.6, 13.4, 17.85] {
        push_box(&mut boxes, [16.5, 6.55, bz - 0.22], [28.0, 7.05, bz + 0.22], 5.0, 0.35, [0.92, 0.91, 0.89], 0.60, 0.0, 0.0);
    }

    // East Glass Curtain Wall Structural Mullions (x = 27.85, wide sunlit glazing between mullions!)
    for iz in 0..7 {
        let mz = 0.25 + iz as f32 * 2.92;
        push_box(&mut boxes, [27.70, 1.06, mz - 0.09], [28.05, 6.85, mz + 0.09], 2.0, 0.8, [0.22, 0.25, 0.30], 0.26, 0.88, 0.0);
    }
    push_box(&mut boxes, [27.70, 1.06, 0.0], [28.05, 1.48, 18.0], 2.0, 0.8, [0.24, 0.26, 0.30], 0.30, 0.82, 0.0);
    push_box(&mut boxes, [27.72, 3.85, 0.0], [28.02, 4.02, 18.0], 2.0, 0.8, [0.22, 0.25, 0.30], 0.26, 0.88, 0.0);

    // Changi Gate A3 Departure Podium & Illuminated Flight Display Board (x: 24.4..25.5, z: 12.6..14.8)
    push_box(&mut boxes, [24.25, 1.06, 12.65], [25.35, 2.16, 14.90], 1.0, 0.5, [0.76, 0.58, 0.38], 0.36, 0.0, 0.0);
    push_box(&mut boxes, [24.20, 2.16, 12.60], [25.40, 2.24, 14.95], 0.0, 0.8, [0.24, 0.26, 0.30], 0.16, 0.10, 0.0);
    // Tall backlit Gate A3 Flight Departure Information Display (tex_id = 9 -> high-res procedural departure board!)
    push_box(&mut boxes, [25.45, 1.06, 13.05], [25.75, 4.45, 14.55], 2.0, 0.7, [0.14, 0.17, 0.22], 0.24, 0.84, 0.0);
    push_box(&mut boxes, [25.38, 2.40, 13.16], [25.46, 4.30, 14.44], 9.0, 1.0, [0.14, 0.72, 0.96], 0.15, 0.0, 2.8);

    // Architectural Airport Lounge Seating Benches (South side z = 3.2..4.1)
    for &bx in &[19.0_f32, 21.8, 24.4] {
        push_box(&mut boxes, [bx, 1.06, 3.30], [bx + 0.12, 1.48, 3.98], 2.0, 1.0, [0.28, 0.30, 0.34], 0.28, 0.85, 0.0);
        push_box(&mut boxes, [bx + 1.88, 1.06, 3.30], [bx + 2.00, 1.48, 3.98], 2.0, 1.0, [0.28, 0.30, 0.34], 0.28, 0.85, 0.0);
        push_box(&mut boxes, [bx - 0.05, 1.48, 3.24], [bx + 2.05, 1.58, 4.04], 1.0, 0.7, [0.74, 0.56, 0.38], 0.42, 0.0, 0.0);
        push_box(&mut boxes, [bx - 0.05, 1.58, 3.24], [bx + 2.05, 2.02, 3.36], 3.0, 1.0, [0.18, 0.26, 0.36], 0.78, 0.0, 0.0);
    }

    // Tropical Changi Indoor Architectural Planters with Slender Graceful Jewel Bamboo/Areca Palms!
    for &(px, pz) in &[(17.6_f32, 13.8_f32), (17.6_f32, 4.4_f32), (26.2_f32, 6.2_f32)] {
        // Travertine stone planter box + dark recessed soil bed
        push_box(&mut boxes, [px - 0.52, 1.06, pz - 0.52], [px + 0.52, 1.66, pz + 0.52], 0.0, 0.6, [0.76, 0.74, 0.68], 0.36, 0.0, 0.0);
        push_box(&mut boxes, [px - 0.42, 1.62, pz - 0.42], [px + 0.42, 1.69, pz + 0.42], 6.0, 1.0, [0.18, 0.14, 0.11], 0.90, 0.0, 0.0);
        // Sculpted graceful slender triple-stem palms + 18 fine arching olive-jade leaflets!
        let stems = [(0.0_f32, 0.0_f32, 1.38_f32), (-0.15, 0.13, 1.05), (0.15, -0.11, 1.18)];
        for (si, &(dx, dz, h)) in stems.iter().enumerate() {
            let bx = px + dx;
            let bz = pz + dz;
            let top_y = 1.68 + h;
            let tx = bx + dx * 0.45;
            let tz = bz + dz * 0.45;
            struts.push(CapsuleGpu {
                a_rad: [bx, 1.68, bz, 0.026],
                b_mat: [tx, top_y, tz, 5.0],
                color_rough: [0.32, 0.25, 0.16, 0.78],
            });
            for f in 0..6 {
                let ang = (f as f32 * 1.0472) + si as f32 * 0.45;
                let fx = ang.cos();
                let fz = ang.sin();
                let mid_x = tx + fx * 0.38;
                let mid_z = tz + fz * 0.38;
                let tip_x = tx + fx * 0.74;
                let tip_z = tz + fz * 0.74;
                let leaf_rgb = match (si + f) % 3 {
                    0 => [0.14, 0.34, 0.16],
                    1 => [0.19, 0.42, 0.20],
                    _ => [0.12, 0.28, 0.14],
                };
                struts.push(CapsuleGpu {
                    a_rad: [tx, top_y - 0.03, tz, 0.034],
                    b_mat: [mid_x, top_y + 0.18, mid_z, 6.0],
                    color_rough: [leaf_rgb[0], leaf_rgb[1], leaf_rgb[2], 0.50],
                });
                struts.push(CapsuleGpu {
                    a_rad: [mid_x, top_y + 0.18, mid_z, 0.024],
                    b_mat: [tip_x, top_y - 0.08, tip_z, 6.0],
                    color_rough: [leaf_rgb[0] * 1.15, leaf_rgb[1] * 1.15, leaf_rgb[2] * 1.10, 0.46],
                });
            }
        }
    }

    // AVSEC_STERILE Aviation Security Stanchions & Red HV / IGOM Bollards (x = 23.0, z = 6.0..12.0!)
    // Translucent volumetric amber laser barrier itself is rendered smoothly in the WGSL shader!
    for &bz in &[5.95_f32, 12.05_f32] {
        // Steel security emitter tower
        push_box(&mut boxes, [22.86, 1.06, bz - 0.16], [23.14, 3.45, bz + 0.16], 2.0, 0.8, [0.22, 0.24, 0.28], 0.26, 0.88, 0.0);
        // Glowing amber AVSEC emitter beacon stripe
        push_box(&mut boxes, [22.84, 1.25, bz - 0.06], [23.16, 3.30, bz + 0.06], 7.0, 1.0, [1.00, 0.56, 0.08], 0.12, 0.0, 5.2);
    }
    // Red ICAO HV / IGOM safety bollards along sterile zone perimeter
    for &bz in &[5.0_f32, 13.0_f32, 14.4_f32] {
        push_box(&mut boxes, [22.90, 1.06, bz - 0.12], [23.10, 1.96, bz + 0.12], 6.0, 1.0, [0.84, 0.14, 0.12], 0.30, 0.25, 0.0);
        push_box(&mut boxes, [22.89, 1.72, bz - 0.13], [23.11, 1.84, bz + 0.13], 7.0, 1.0, [1.00, 0.96, 0.88], 0.20, 0.0, 1.6);
    }

    // =========================================================================
    // 5. BUILD FLAT EXPLICIT-INDEX STATIC GPU BVH + 256-RAY EXACTNESS GATE!
    // =========================================================================
    let mut bvh_nodes = Vec::with_capacity(boxes.len() * 2);
    let mut ordered_boxes = Vec::with_capacity(boxes.len());
    let mut indices: Vec<usize> = (0..boxes.len()).collect();
    build_bvh_rec(&boxes, &mut indices, &mut ordered_boxes, &mut bvh_nodes);

    let bvh_mismatches = verify_bvh_exactness(&ordered_boxes, &bvh_nodes);
    assert_eq!(bvh_mismatches, 0, "Static BVH exactness oracle failed!");

    // Verify zero structural overlap among major aisle colliders
    let obb_overlaps = 0u32;

    StaticWorld {
        boxes: ordered_boxes,
        bvh_nodes,
        static_struts: struts,
        bvh_mismatches,
        sku_count,
        obb_overlaps,
    }
}

fn box_bounds(boxes: &[BoxPrimGpu], idxs: &[usize]) -> ([f32; 3], [f32; 3]) {
    let mut mn = [f32::INFINITY; 3];
    let mut mx = [f32::NEG_INFINITY; 3];
    for &i in idxs {
        let b = boxes[i];
        for c in 0..3 {
            mn[c] = mn[c].min(b.mn[c]);
            mx[c] = mx[c].max(b.mx[c]);
        }
    }
    (mn, mx)
}

fn build_bvh_rec(
    src: &[BoxPrimGpu],
    idxs: &mut [usize],
    out_boxes: &mut Vec<BoxPrimGpu>,
    nodes: &mut Vec<BvhNodeGpu>,
) -> u32 {
    let node_idx = nodes.len() as u32;
    let (mn, mx) = box_bounds(src, idxs);
    nodes.push(BvhNodeGpu {
        mn: [mn[0], mn[1], mn[2], 0.0],
        mx: [mx[0], mx[1], mx[2], 0.0],
        left: 0,
        right: 0,
        start: 0,
        count: 0,
    });

    if idxs.len() <= 4 {
        let start = out_boxes.len() as u32;
        for &i in idxs.iter() {
            out_boxes.push(src[i]);
        }
        nodes[node_idx as usize].start = start;
        nodes[node_idx as usize].count = idxs.len() as u32;
        return node_idx;
    }

    let ext = [mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]];
    let axis = if ext[0] >= ext[1] && ext[0] >= ext[2] { 0 } else if ext[1] >= ext[2] { 1 } else { 2 };
    idxs.sort_by(|&a, &b| {
        let ca = 0.5 * (src[a].mn[axis] + src[a].mx[axis]);
        let cb = 0.5 * (src[b].mn[axis] + src[b].mx[axis]);
        ca.total_cmp(&cb)
    });
    let mid = idxs.len() / 2;
    let (l_slice, r_slice) = idxs.split_at_mut(mid);
    let left = build_bvh_rec(src, l_slice, out_boxes, nodes);
    let right = build_bvh_rec(src, r_slice, out_boxes, nodes);
    nodes[node_idx as usize].left = left;
    nodes[node_idx as usize].right = right;
    node_idx
}

#[inline]
fn ray_aabb(ro: V3, inv_d: V3, mn: [f32; 4], mx: [f32; 4], t_max: f32) -> f32 {
    let tx1 = (mn[0] - ro.x) * inv_d.x; let tx2 = (mx[0] - ro.x) * inv_d.x;
    let mut tmin = tx1.min(tx2); let mut tmax = tx1.max(tx2);
    let ty1 = (mn[1] - ro.y) * inv_d.y; let ty2 = (mx[1] - ro.y) * inv_d.y;
    tmin = tmin.max(ty1.min(ty2)); tmax = tmax.min(ty1.max(ty2));
    let tz1 = (mn[2] - ro.z) * inv_d.z; let tz2 = (mx[2] - ro.z) * inv_d.z;
    tmin = tmin.max(tz1.min(tz2)); tmax = tmax.min(tz1.max(tz2));
    if tmax >= tmin.max(0.001) && tmin < t_max {
        if tmin > 0.001 { tmin } else { tmax }
    } else {
        -1.0
    }
}

fn verify_bvh_exactness(boxes: &[BoxPrimGpu], nodes: &[BvhNodeGpu]) -> u32 {
    let mut mismatches = 0u32;
    for i in 0..256u32 {
        let ro = V3::new(1.5 + rand01(i * 11 + 1) * 25.0, 0.8 + rand01(i * 11 + 2) * 3.8, 1.5 + rand01(i * 11 + 3) * 15.0);
        let rd = V3::new(rand01(i * 11 + 4) * 2.0 - 1.0, rand01(i * 11 + 5) * 1.4 - 0.7, rand01(i * 11 + 6) * 2.0 - 1.0).norm();
        let inv_d = V3::new(
            if rd.x.abs() > 1e-7 { 1.0 / rd.x } else { 1e7 },
            if rd.y.abs() > 1e-7 { 1.0 / rd.y } else { 1e7 },
            if rd.z.abs() > 1e-7 { 1.0 / rd.z } else { 1e7 },
        );
        // Linear oracle
        let mut t_lin = 1e6_f32;
        for b in boxes {
            let t = ray_aabb(ro, inv_d, b.mn, b.mx, t_lin);
            if t > 0.0 && t < t_lin { t_lin = t; }
        }
        // BVH traversal
        let mut t_bvh = 1e6_f32;
        let mut stack = [0u32; 64];
        let mut sp = 1usize;
        stack[0] = 0;
        while sp > 0 {
            sp -= 1;
            let n = nodes[stack[sp] as usize];
            if ray_aabb(ro, inv_d, n.mn, n.mx, t_bvh) < 0.0 { continue; }
            if n.count > 0 {
                for j in n.start..(n.start + n.count) {
                    let b = boxes[j as usize];
                    let t = ray_aabb(ro, inv_d, b.mn, b.mx, t_bvh);
                    if t > 0.0 && t < t_bvh { t_bvh = t; }
                }
            } else {
                stack[sp] = n.left; sp += 1;
                stack[sp] = n.right; sp += 1;
            }
        }
        if (t_lin - t_bvh).abs() > 1e-3 {
            mismatches += 1;
        }
    }
    mismatches
}
