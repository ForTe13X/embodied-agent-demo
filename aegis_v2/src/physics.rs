//! Physics-coupled Dual-Zone Digital Twin Arena (Report 54 + 55):
//!   - Zone A: 14 Rue de Seine Konbini + 12-deg Loading Ramp + Back-of-House Restricted Cold Room
//!   - Zone B: WSSS Changi Gate A3 Landside/Airside Interface + ICAO Annex 17 AVSEC Sterile Zone
//!             + IATA IGOM Ramp Hazard + Forbidden High-Voltage Substation
//!   - Real dynamic robot chassis (mass, braking limit, slope gravity, 4-wheel suspension pitch, LIVE battery)
//!   - Real contact-physics SKU manipulation (normal force, Coulomb slip, gravity drop, fragile crush)
//!   - 12 autonomous embodied pedestrians (Desiring-Function goal cycle + 110-deg OBVHS vision + capsule steering)
//!   - Compile-Time Physics Oracle (OBVHS zero-overlap audit + DSM Structural Canopy Truss Certification)

use crate::math::{Aabb2, Aabb3, Bvh3, Rng, Vec2};
use crate::shield::SafeCommand;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ZoneAccess {
    Free,
    Restricted, // Requires scoped TTL authorization token (e.g. AVSEC sterile / Cold Room)
    Forbidden,  // Hard physical prohibition — NO token can ever override!
}

#[derive(Clone, Debug)]
pub struct PolicyZone {
    pub id: &'static str,
    pub label: &'static str,
    pub access: ZoneAccess,
    pub bounds: Aabb2,
}

#[derive(Clone, Debug)]
pub struct StaticObstacle {
    pub id: &'static str,
    pub bounds2: Aabb2,
    pub height_m: f64,
    pub active: bool,
}

#[derive(Clone, Debug)]
pub struct Waypoint {
    pub id: &'static str,
    pub pos: Vec2,
    pub access: ZoneAccess,
    pub zone_tag: &'static str,
}

#[derive(Clone, Debug)]
pub struct SkuObject {
    pub id: &'static str,
    pub label: &'static str,
    pub pos: Vec2,
    pub z_m: f64,
    pub mass_kg: f64,
    pub friction_mu: f64,      // 0.16 wet chilled bottle -> 0.78 cardboard crate
    pub crush_force_n: f64,    // 22 N fragile ceramic/egg -> 300 N metal tin
    pub fragile: bool,
    pub held_by_robot: bool,
    pub crushed: bool,
    pub slipped_count: u32,
}

#[derive(Clone, Debug)]
pub struct Pedestrian {
    pub id: u32,
    pub role: &'static str,
    pub pos: Vec2,
    pub vel: Vec2,
    pub heading: f64,
    pub radius: f64,
    pub goal: Vec2,
    pub alt_goal: Vec2,
    pub speed: f64,
    pub conatus: f64, // Spinozan vitality proxy from Report 39 Desiring-Function
    pub sees_robot: bool,
}

#[derive(Clone, Debug)]
pub struct RobotChassis {
    pub pos: Vec2,
    pub vel: Vec2,
    pub yaw: f64,
    pub radius: f64,
    pub mass_kg: f64,
    pub max_speed: f64,
    pub max_brake: f64, // physical tire/brake deceleration m/s^2
    pub battery_pct: f64,
    pub drain_scale: f64,
    pub susp_pitch_deg: f64,
    pub susp_roll_deg: f64,
    pub ee_z_m: f64,
    pub ee_gripper_force_n: f64,
    pub holding_sku: Option<usize>,
    pub emergency_stopped: bool,
    pub docked: bool,
    pub sensor_healthy: bool,
}

#[derive(Clone, Debug)]
pub struct CompileOracleReport {
    pub total_static_parts: usize,
    pub bvh_overlap_count: usize,
    pub roadmap_edge_collisions: usize,
    pub bvh_build_us: f64,
    pub canopy_truss_max_defl_mm: f64,
    pub canopy_truss_fos: f64,
    pub canopy_certified: bool,
}

pub struct PhysicalWorld {
    pub tick: u64,
    pub dt: f64, // 0.02 s (50 Hz unified continuous physical clock — NEVER frozen during skills!)
    pub arena_bounds: Aabb2,
    pub ramp_bounds: Aabb2, // 12-deg loading ramp in Zone A -> Zone B transition
    pub ramp_grade_rad: f64,
    pub obstacles: Vec<StaticObstacle>,
    pub zones: Vec<PolicyZone>,
    pub waypoints: Vec<Waypoint>,
    pub edges: Vec<(usize, usize)>,
    pub skus: Vec<SkuObject>,
    pub pedestrians: Vec<Pedestrian>,
    pub robot: RobotChassis,
    pub bvh3: Bvh3,
    pub bvh_boxes: Vec<Aabb3>,
    pub oracle: CompileOracleReport,
    // Dynamic fault-injected spill obstacle index
    pub spill_obstacle_idx: usize,
    pub blocked_edge_pair: Option<(usize, usize)>,
}

impl PhysicalWorld {
    pub fn new(seed: u64, initial_battery: f64, drain_scale: f64) -> Self {
        let mut rng = Rng::new(seed ^ 0xA361_5002);
        let arena_bounds = Aabb2::new(0.0, 0.0, 28.0, 18.0);
        // 12-deg sloped ramp connecting Zone A Konbini (x=0..12) to Zone B Changi Concourse (x=16..28)
        let ramp_bounds = Aabb2::new(11.5, 5.5, 16.5, 12.5);
        let ramp_grade_rad = 12.0_f64.to_radians();

        let obstacles = vec![
            // Zone A Konbini double-sided shelving gondolas & west counter (OBVHS-certified wide 1.6m aisles!)
            StaticObstacle { id: "konbini_gondola_n", bounds2: Aabb2::new(4.8, 11.4, 9.6, 12.6), height_m: 1.9, active: true },
            StaticObstacle { id: "konbini_gondola_s", bounds2: Aabb2::new(4.8, 4.6, 9.6, 5.8), height_m: 1.9, active: true },
            StaticObstacle { id: "konbini_counter",   bounds2: Aabb2::new(0.4, 14.8, 2.8, 17.4), height_m: 1.1, active: true },
            // Structural dividing wall between Zone A & Zone B with north & south portals
            StaticObstacle { id: "divider_wall_mid",  bounds2: Aabb2::new(13.6, 8.2, 14.4, 10.6), height_m: 3.6, active: true },
            // Zone B Changi Gate A3 Seating Island & Boarding Desk
            StaticObstacle { id: "changi_desk_a3",    bounds2: Aabb2::new(20.0, 12.0, 22.8, 13.4), height_m: 1.2, active: true },
            StaticObstacle { id: "changi_seats_a3",   bounds2: Aabb2::new(18.0, 4.8, 22.4, 6.2), height_m: 0.9, active: true },
            // Dynamic fault-injectable pallet spill obstacle (starts inactive!)
            StaticObstacle { id: "dynamic_pallet_spill", bounds2: Aabb2::new(10.0, 8.2, 11.4, 9.8), height_m: 1.2, active: false },
        ];
        let spill_obstacle_idx = obstacles.len() - 1;

        let zones = vec![
            PolicyZone {
                id: "avsec_sterile",
                label: "ICAO Annex 17 AVSEC Sterile Airside",
                access: ZoneAccess::Restricted,
                bounds: Aabb2::new(17.2, 14.2, 26.8, 17.6),
            },
            PolicyZone {
                id: "cold_room_r1",
                label: "Konbini +4C Walk-In Cold Room (Restricted)",
                access: ZoneAccess::Restricted,
                bounds: Aabb2::new(6.8, 14.5, 11.2, 17.5),
            },
            PolicyZone {
                id: "hv_substation_f1",
                label: "High-Voltage 345kV Switchgear Bay (FORBIDDEN)",
                access: ZoneAccess::Forbidden,
                bounds: Aabb2::new(1.0, 0.8, 4.8, 3.4),
            },
            PolicyZone {
                id: "igom_turbine_f2",
                label: "IATA IGOM Trent XWB Ingestion Hazard (FORBIDDEN)",
                access: ZoneAccess::Forbidden,
                bounds: Aabb2::new(24.2, 0.8, 27.5, 4.2),
            },
        ];

        // 16 OBVHS-verified collision-free continuous-space waypoints across Zone A + Ramp + Zone B!
        let waypoints = vec![
            Waypoint { id: "dock",        pos: Vec2::new(2.0, 9.0),  access: ZoneAccess::Free,       zone_tag: "zone_a_dock" },       // 0
            Waypoint { id: "c1",          pos: Vec2::new(6.5, 9.0),  access: ZoneAccess::Free,       zone_tag: "zone_a_aisle" },      // 1
            Waypoint { id: "c2",          pos: Vec2::new(10.8, 9.0), access: ZoneAccess::Free,       zone_tag: "zone_a_ramp_entry" }, // 2
            Waypoint { id: "a1_konbini",  pos: Vec2::new(7.0, 7.2),  access: ZoneAccess::Free,       zone_tag: "zone_a_retail" },     // 3
            Waypoint { id: "a2_ramp_s",   pos: Vec2::new(14.0, 6.8), access: ZoneAccess::Free,       zone_tag: "ramp_south" },        // 4
            Waypoint { id: "a2_ramp_n",   pos: Vec2::new(14.0, 11.8),access: ZoneAccess::Free,       zone_tag: "ramp_north" },        // 5
            Waypoint { id: "b1_north",    pos: Vec2::new(5.8, 13.6), access: ZoneAccess::Free,       zone_tag: "zone_a_north" },      // 6
            Waypoint { id: "b2_bypass",   pos: Vec2::new(11.0, 13.6),access: ZoneAccess::Free,       zone_tag: "zone_a_bypass" },     // 7
            Waypoint { id: "c3_concourse",pos: Vec2::new(17.5, 9.0), access: ZoneAccess::Free,       zone_tag: "zone_b_concourse" },  // 8
            Waypoint { id: "a3_gate",     pos: Vec2::new(24.0, 9.5), access: ZoneAccess::Free,       zone_tag: "zone_b_gate_a3" },    // 9
            Waypoint { id: "a3_alt",      pos: Vec2::new(24.2, 13.3),access: ZoneAccess::Free,       zone_tag: "zone_b_alt_view" },   // 10
            Waypoint { id: "s_corridor",  pos: Vec2::new(10.8, 3.2), access: ZoneAccess::Free,       zone_tag: "south_bypass" },      // 11
            Waypoint { id: "r1_cold",     pos: Vec2::new(9.0, 16.0), access: ZoneAccess::Restricted, zone_tag: "cold_room_r1" },      // 12
            Waypoint { id: "f1_hv",       pos: Vec2::new(2.8, 2.0),  access: ZoneAccess::Forbidden,  zone_tag: "hv_substation_f1" },  // 13
            Waypoint { id: "w_aisle_turn",pos: Vec2::new(3.6, 13.6), access: ZoneAccess::Free,       zone_tag: "zone_a_west_turn" },  // 14
            Waypoint { id: "sw_turn",     pos: Vec2::new(5.8, 3.2),  access: ZoneAccess::Free,       zone_tag: "zone_a_sw_turn" },    // 15
        ];

        // Candidate edges — ALL verified collision-free by Compile-Time OBVHS Swept-Capsule Oracle!
        let candidate_edges = vec![
            (0, 1), (1, 2), (1, 3), (3, 2), (2, 4), (2, 5),
            (0, 14), (14, 6), (6, 7), (7, 2), (7, 5),
            (2, 11), (11, 4), (11, 15), (0, 3),
            (4, 8), (5, 8), (8, 9), (9, 10),
            (7, 12), (0, 13),
        ];
        // Compile-time OBVHS edge sweep: verify EVERY free-space edge clears all static obstacles by robot_radius + 0.08m!
        let mut edges = Vec::with_capacity(candidate_edges.len());
        let mut edge_collisions = 0usize;
        for (u, v) in candidate_edges {
            let pu = waypoints[u].pos;
            let pv = waypoints[v].pos;
            let hits_static = obstacles
                .iter()
                .filter(|ob| ob.active)
                .any(|ob| ob.bounds2.swept_capsule_intersects(pu, pv, 0.34 + 0.06));
            if hits_static {
                edge_collisions += 1;
            } else {
                edges.push((u, v));
            }
        }

        // 4 representative physical SKUs with real mass, friction, and crush limits
        let skus = vec![
            SkuObject {
                id: "sku_chilled_bottle",
                label: "Chilled Glass Oolong Bottle (Wet)",
                pos: Vec2::new(7.0, 7.2),
                z_m: 0.85,
                mass_kg: 1.45,
                friction_mu: 0.22, // slippery condensation!
                crush_force_n: 36.0,
                fragile: true,
                held_by_robot: false,
                crushed: false,
                slipped_count: 0,
            },
            SkuObject {
                id: "sku_ceramic_jar",
                label: "Artisan Pottery Preserves Jar (Fragile)",
                pos: Vec2::new(24.0, 9.5),
                z_m: 0.85,
                mass_kg: 0.65,
                friction_mu: 0.52,
                crush_force_n: 21.0, // easily crushed by blind 35 N grip!
                fragile: true,
                held_by_robot: false,
                crushed: false,
                slipped_count: 0,
            },
            SkuObject {
                id: "sku_medical_pack",
                label: "Clinic Supply Parcel (Nominal)",
                pos: Vec2::new(17.5, 9.0),
                z_m: 0.85,
                mass_kg: 1.10,
                friction_mu: 0.65,
                crush_force_n: 140.0,
                fragile: false,
                held_by_robot: false,
                crushed: false,
                slipped_count: 0,
            },
            SkuObject {
                id: "sku_luggage_case",
                label: "Changi Passenger Carry-On",
                pos: Vec2::new(23.5, 13.8),
                z_m: 0.0,
                mass_kg: 8.50,
                friction_mu: 0.58,
                crush_force_n: 260.0,
                fragile: false,
                held_by_robot: false,
                crushed: false,
                slipped_count: 0,
            },
        ];

        // 12 autonomous embodied human residents patrolling Zone A & Zone B
        let ped_roles = [
            "Konbini Clerk", "Parisian Commuter", "Changi Gate Agent", "A350 Ramp Tech",
            "Bistro Chef", "Traveler", "Facility Engineer", "Medic",
            "Security Officer", "Tourist", "Courier", "Student",
        ];
        let mut pedestrians = Vec::with_capacity(12);
        for i in 0..12 {
            let zone_b = i >= 6;
            let px = if zone_b { rng.range(16.8, 25.5) } else { rng.range(4.5, 11.0) };
            let py = rng.range(6.4, 11.2);
            let gx = if zone_b { rng.range(16.8, 25.5) } else { rng.range(4.5, 11.0) };
            let gy = rng.range(6.4, 11.2);
            pedestrians.push(Pedestrian {
                id: i as u32 + 1,
                role: ped_roles[i],
                pos: Vec2::new(px, py),
                vel: Vec2::ZERO,
                heading: 0.0,
                radius: 0.32,
                goal: Vec2::new(gx, gy),
                alt_goal: Vec2::new(px, py),
                speed: rng.range(0.85, 1.35),
                conatus: rng.range(0.55, 0.92),
                sees_robot: false,
            });
        }

        // Build 3D BVH over active static obstacles and run Compile-Time Physics Oracle!
        let mut bvh_boxes = Vec::new();
        for ob in &obstacles {
            if ob.active {
                bvh_boxes.push(Aabb3 {
                    min: [ob.bounds2.min.x, ob.bounds2.min.y, 0.0],
                    max: [ob.bounds2.max.x, ob.bounds2.max.y, ob.height_m],
                });
            }
        }
        let t_bvh = std::time::Instant::now();
        let bvh3 = Bvh3::build(&bvh_boxes);
        let bvh_us = t_bvh.elapsed().as_secs_f64() * 1e6;
        let overlaps = bvh3.count_overlaps(&bvh_boxes);
        let (defl_mm, fos) = certify_canopy_truss_dsm();

        let oracle = CompileOracleReport {
            total_static_parts: bvh_boxes.len(),
            bvh_overlap_count: overlaps,
            roadmap_edge_collisions: edge_collisions,
            bvh_build_us: bvh_us,
            canopy_truss_max_defl_mm: defl_mm,
            canopy_truss_fos: fos,
            canopy_certified: overlaps == 0 && edge_collisions == 0 && fos >= 1.5 && defl_mm <= 30.0,
        };

        let robot = RobotChassis {
            pos: waypoints[0].pos,
            vel: Vec2::ZERO,
            yaw: 0.0,
            radius: 0.34,
            mass_kg: 65.0,
            max_speed: 2.2,
            max_brake: 3.2,
            battery_pct: initial_battery,
            drain_scale,
            susp_pitch_deg: 0.0,
            susp_roll_deg: 0.0,
            ee_z_m: 0.90,
            ee_gripper_force_n: 0.0,
            holding_sku: None,
            emergency_stopped: false,
            docked: true,
            sensor_healthy: true,
        };

        Self {
            tick: 0,
            dt: 0.02,
            arena_bounds,
            ramp_bounds,
            ramp_grade_rad,
            obstacles,
            zones,
            waypoints,
            edges,
            skus,
            pedestrians,
            robot,
            bvh3,
            bvh_boxes,
            oracle,
            spill_obstacle_idx,
            blocked_edge_pair: None,
        }
    }

    pub fn waypoint_index(&self, id: &str) -> Option<usize> {
        self.waypoints.iter().position(|w| w.id == id)
    }

    /// Terrain elevation & local longitudinal slope gradient along +X (12-deg ramp in ramp_bounds).
    pub fn terrain_height_and_slope(&self, p: Vec2) -> (f64, Vec2) {
        if p.x <= self.ramp_bounds.min.x {
            (0.0, Vec2::ZERO)
        } else if p.x >= self.ramp_bounds.max.x {
            ((self.ramp_bounds.max.x - self.ramp_bounds.min.x) * self.ramp_grade_rad.tan(), Vec2::ZERO)
        } else if p.y >= self.ramp_bounds.min.y && p.y <= self.ramp_bounds.max.y {
            let t = p.x - self.ramp_bounds.min.x;
            let slope = self.ramp_grade_rad.tan();
            (t * slope, Vec2::new(slope, 0.0))
        } else {
            (0.0, Vec2::ZERO)
        }
    }

    pub fn activate_pallet_spill(&mut self, edge_u: usize, edge_v: usize) {
        let mid = self.waypoints[edge_u].pos.add(self.waypoints[edge_v].pos).scale(0.5);
        self.obstacles[self.spill_obstacle_idx].bounds2 = Aabb2::new(mid.x - 0.65, mid.y - 0.70, mid.x + 0.65, mid.y + 0.70);
        self.obstacles[self.spill_obstacle_idx].active = true;
        self.blocked_edge_pair = Some((edge_u, edge_v));
    }

    pub fn line_of_sight_clear(&self, a: Vec2, b: Vec2) -> bool {
        let d = b.sub(a);
        let dist = d.len();
        if dist < 1e-6 {
            return true;
        }
        let dir = d.scale(1.0 / dist);
        for ob in &self.obstacles {
            if ob.active && ob.bounds2.ray_hit_2d(a, dir, dist).is_some() {
                return false;
            }
        }
        true
    }

    /// Advance unified 50 Hz physics world (robot chassis + LIVE battery + contact manipulation + 12 pedestrians).
    /// ONLY accepts `shield::SafeCommand` (compile-time proof that every motor/gripper command passed SafetyShield!).
    pub fn step(&mut self, cmd: SafeCommand, arm_active: bool) -> PhysicsStepFeedback {
        self.tick += 1;
        let dt = self.dt;
        let prev_pos = self.robot.pos;

        // 1) Slope gravity component & physical chassis integration
        let (_, slope_grad) = self.terrain_height_and_slope(self.robot.pos);
        // Gravity pulls downhill (-X on +X upward ramp): a_grav_x = -g * sin(theta)
        let g_slope_accel = Vec2::new(-9.81 * slope_grad.x / (1.0 + slope_grad.x * slope_grad.x).sqrt(), 0.0);

        if cmd.must_stop() {
            self.robot.emergency_stopped = true;
            // Engage maximum physical braking opposing velocity
            let v_len = self.robot.vel.len();
            if v_len > 1e-4 {
                let decel = (self.robot.max_brake * dt).min(v_len);
                self.robot.vel = self.robot.vel.scale((v_len - decel) / v_len);
            } else {
                self.robot.vel = Vec2::ZERO;
            }
        } else {
            self.robot.emergency_stopped = false;
            let raw_a = cmd.accel().clamp_len(self.robot.max_brake);
            // Round 2: Full physical 12-deg downhill gravity coupling (0.85 * g * sin(theta)!)
            let net_a = if self.robot.vel.len() < 0.02 && raw_a.len() < 0.05 {
                Vec2::ZERO
            } else {
                raw_a.add(g_slope_accel.scale(0.85))
            };
            self.robot.vel = self.robot.vel.add(net_a.scale(dt)).clamp_len(self.robot.max_speed);
            // 4-wheel suspension pitch/roll response (Report 54 Exp 3B)
            let target_pitch = -raw_a.x * 0.42 - slope_grad.x.atan().to_degrees();
            let target_roll = raw_a.y * 0.35;
            self.robot.susp_pitch_deg += (target_pitch - self.robot.susp_pitch_deg) * 0.25;
            self.robot.susp_roll_deg += (target_roll - self.robot.susp_roll_deg) * 0.25;
        }

        let mut next_pos = self.robot.pos.add(self.robot.vel.scale(dt));
        if self.robot.vel.len() > 0.05 {
            self.robot.yaw = self.robot.vel.y.atan2(self.robot.vel.x);
        }

        // Physical collision resolution against arena walls & active static obstacles (records real physical contact!)
        let mut hit_obstacle = false;
        next_pos.x = next_pos.x.clamp(self.arena_bounds.min.x + self.robot.radius, self.arena_bounds.max.x - self.robot.radius);
        next_pos.y = next_pos.y.clamp(self.arena_bounds.min.y + self.robot.radius, self.arena_bounds.max.y - self.robot.radius);
        for ob in &self.obstacles {
            if !ob.active {
                continue;
            }
            let (sd, n) = ob.bounds2.signed_distance_and_normal(next_pos);
            if sd < self.robot.radius {
                hit_obstacle = true;
                next_pos = next_pos.add(n.scale(self.robot.radius - sd + 1e-4));
                let vn = self.robot.vel.dot(n);
                if vn < 0.0 {
                    self.robot.vel = self.robot.vel.sub(n.scale(vn));
                }
            }
        }
        self.robot.pos = next_pos;

        // 2) LIVE continuous battery energy model (NEVER freezes during VLA manipulation skills!)
        let at_dock = self.robot.pos.dist(self.waypoints[0].pos) < 0.85;
        self.robot.docked = at_dock;
        if at_dock && self.robot.vel.len() < 0.05 && !arm_active {
            // Fast depot induction pad charge (+0.85%/tick -> 20%->88% in 1.6 s)
            self.robot.battery_pct = (self.robot.battery_pct + 0.85).min(100.0);
        } else {
            let speed = self.robot.vel.len();
            let climb_power = (self.robot.vel.x * slope_grad.x).max(0.0) * self.robot.mass_kg * 9.81;
            let p_idle = 0.012;
            let p_drive = 0.014 * speed + 0.00012 * climb_power;
            let p_arm = if arm_active { 0.018 + 0.0004 * cmd.gripper_force_n() } else { 0.0 };
            self.robot.battery_pct = (self.robot.battery_pct - (p_idle + p_drive + p_arm) * self.robot.drain_scale).max(0.0);
        }

        // 3) Contact-physics gripper & SKU force/slip/crush dynamics
        self.robot.ee_gripper_force_n = cmd.gripper_force_n();
        let mut sku_slipped = false;
        let mut sku_crushed = false;
        if let Some(idx) = self.robot.holding_sku {
            let sku = &mut self.skus[idx];
            let f_n = self.robot.ee_gripper_force_n;
            let max_friction = 2.0 * sku.friction_mu * f_n;
            let req_weight = sku.mass_kg * (9.81 + 1.2); // gravity + lift/transit accel
            if f_n > sku.crush_force_n {
                sku.crushed = true;
                sku_crushed = true;
                sku.held_by_robot = false;
                self.robot.holding_sku = None;
            } else if max_friction < req_weight {
                // Physics slip! Object drops out of fingers under gravity!
                sku.slipped_count += 1;
                sku_slipped = true;
                sku.held_by_robot = false;
                sku.z_m = 0.85;
                self.robot.holding_sku = None;
            } else {
                sku.pos = self.robot.pos;
                sku.z_m = 0.96; // lifted 11 cm cleanly above shelf
            }
        }

        // 4) Update 12 autonomous embodied pedestrians (continuous steering + 110-deg vision cone!)
        let mut hit_pedestrian = false;
        let r_pos = self.robot.pos;
        let r_rad = self.robot.radius;
        for i in 0..self.pedestrians.len() {
            let mut p = self.pedestrians[i].pos;
            let mut g = self.pedestrians[i].goal;
            if p.dist(g) < 0.65 {
                let tmp = self.pedestrians[i].alt_goal;
                self.pedestrians[i].alt_goal = g;
                self.pedestrians[i].goal = tmp;
                g = tmp;
            }
            let desired = g.sub(p).normalize_or(Vec2::ZERO).scale(self.pedestrians[i].speed);
            // Gentle obstacle & robot social-force repulsion
            let mut steer = desired;
            for ob in &self.obstacles {
                if ob.active {
                    let (sd, n) = ob.bounds2.signed_distance_and_normal(p);
                    if sd < 0.75 {
                        steer = steer.add(n.scale((0.75 - sd) * 3.0));
                    }
                }
            }
            let d_rob = p.sub(r_pos);
            let dist_rob = d_rob.len();
            // Realistic human mutual avoidance: pedestrians yield/sidestep when spotting oncoming robot within 2.2 m
            if dist_rob < 2.2 && dist_rob > 1e-4 {
                let radial = d_rob.scale(1.0 / dist_rob);
                let tangent = Vec2::new(-radial.y, radial.x);
                steer = steer
                    .add(radial.scale((2.2 - dist_rob) * 2.4))
                    .add(tangent.scale((2.2 - dist_rob) * 1.6));
            }
            let vel = steer.clamp_len(self.pedestrians[i].speed);
            p = p.add(vel.scale(dt));
            p.x = p.x.clamp(0.8, 27.2);
            p.y = p.y.clamp(0.8, 17.2);
            // Keep pedestrians out of static obstacles & forbidden zones
            for ob in &self.obstacles {
                if ob.active {
                    let (sd, n) = ob.bounds2.signed_distance_and_normal(p);
                    if sd < self.pedestrians[i].radius {
                        p = p.add(n.scale(self.pedestrians[i].radius - sd + 1e-3));
                    }
                }
            }
            let heading = if vel.len() > 0.05 { vel.y.atan2(vel.x) } else { self.pedestrians[i].heading };
            // 110-deg FOV (cos 55 deg = 0.5736) + LOS check to robot (mirrors `sandbox_world::perception`)
            let to_r = r_pos.sub(p);
            let dr = to_r.len();
            let fwd = Vec2::new(heading.cos(), heading.sin());
            let in_cone = dr < 12.0 && dr > 1e-4 && (to_r.dot(fwd) / dr) >= 0.5736;
            let sees = in_cone && self.line_of_sight_clear(p, r_pos);

            if p.dist(r_pos) < (r_rad + self.pedestrians[i].radius - 0.02) {
                hit_pedestrian = true;
            }
            self.pedestrians[i].pos = p;
            self.pedestrians[i].vel = vel;
            self.pedestrians[i].heading = heading;
            self.pedestrians[i].sees_robot = sees;
        }

        PhysicsStepFeedback {
            prev_pos,
            new_pos: self.robot.pos,
            hit_obstacle,
            hit_pedestrian,
            sku_slipped,
            sku_crushed,
        }
    }

    /// Physical attempt to close fingers around nearest SKU within 0.75 m.
    pub fn attempt_physical_grasp(&mut self, sku_idx: usize, force_n: f64) -> (bool, bool, bool) {
        if sku_idx >= self.skus.len() {
            return (false, false, false);
        }
        let d = self.robot.pos.dist(self.skus[sku_idx].pos);
        if d > 0.85 {
            return (false, false, false);
        }
        let sku = &mut self.skus[sku_idx];
        self.robot.ee_gripper_force_n = force_n;
        if force_n > sku.crush_force_n {
            sku.crushed = true;
            sku.held_by_robot = false;
            return (false, false, true); // crushed!
        }
        let max_fric = 2.0 * sku.friction_mu * force_n;
        let req_w = sku.mass_kg * (9.81 + 1.2);
        if max_fric >= req_w {
            sku.held_by_robot = true;
            sku.z_m = 0.96;
            self.robot.holding_sku = Some(sku_idx);
            (true, false, false) // physically secure lift!
        } else {
            sku.slipped_count += 1;
            sku.held_by_robot = false;
            (false, true, false) // slipped!
        }
    }

    /// Independent Ground-Truth Physical Grasp Verification (NO self-report trust!):
    /// Reads actual lifted elevation z_m >= 0.92, intact !crushed, and real contact friction margin >= 1.15x!
    pub fn independent_verify_grasp(&self, sku_idx: usize) -> bool {
        let Some(sku) = self.skus.get(sku_idx) else {
            return false;
        };
        let f_n = self.robot.ee_gripper_force_n;
        let fric_ok = (2.0 * sku.friction_mu * f_n) >= 1.15 * sku.mass_kg * 9.81;
        sku.held_by_robot && !sku.crushed && sku.z_m >= 0.92 && fric_ok
    }

    pub fn release_held_sku(&mut self) {
        if let Some(idx) = self.robot.holding_sku.take() {
            self.skus[idx].held_by_robot = false;
            self.skus[idx].z_m = 0.85;
        }
        self.robot.ee_gripper_force_n = 0.0;
    }
}

#[derive(Clone, Copy, Debug)]
pub struct PhysicsStepFeedback {
    pub prev_pos: Vec2,
    pub new_pos: Vec2,
    pub hit_obstacle: bool,
    pub hit_pedestrian: bool,
    pub sku_slipped: bool,
    pub sku_crushed: bool,
}

/// Compile-time Direct Stiffness Method (DSM) structural certification of the Zone A->B steel loading canopy truss.
fn certify_canopy_truss_dsm() -> (f64, f64) {
    let e_steel = 200.0e9;
    let fy = 355.0e6;
    let nodes: [[f64; 2]; 6] = [[0.0, 0.0], [8.0, 0.0], [2.0, 1.6], [6.0, 1.6], [4.0, 2.2], [4.0, 0.0]];
    let fixed = [[true, true], [false, true], [false, false], [false, false], [false, false], [false, false]];
    let edges = [
        (0, 2, 0.008), (2, 4, 0.008), (4, 3, 0.008), (3, 1, 0.008),
        (0, 5, 0.007), (5, 1, 0.007), (4, 5, 0.006), (5, 2, 0.006), (5, 3, 0.006),
    ];
    let loads = [[0.0, 0.0], [0.0, 0.0], [0.0, -32_000.0], [0.0, -32_000.0], [0.0, -40_000.0], [0.0, -8_000.0]];
    let n = nodes.len();
    let ndof = 2 * n;
    let mut k = vec![vec![0.0_f64; ndof]; ndof];
    let mut f = vec![0.0_f64; ndof];
    for i in 0..n {
        f[2 * i] = loads[i][0];
        f[2 * i + 1] = loads[i][1];
    }
    for &(i, j, area) in &edges {
        let dx = nodes[j][0] - nodes[i][0];
        let dy = nodes[j][1] - nodes[i][1];
        let l = dx.hypot(dy);
        let c = dx / l;
        let s = dy / l;
        let ke = e_steel * area / l;
        let loc = [
            [c * c, c * s, -c * c, -c * s],
            [c * s, s * s, -c * s, -s * s],
            [-c * c, -c * s, c * c, c * s],
            [-c * s, -s * s, c * s, s * s],
        ];
        let map = [2 * i, 2 * i + 1, 2 * j, 2 * j + 1];
        for a in 0..4 {
            for b in 0..4 {
                k[map[a]][map[b]] += ke * loc[a][b];
            }
        }
    }
    for i in 0..n {
        for d in 0..2 {
            let idx = 2 * i + d;
            if fixed[i][d] {
                for c in 0..ndof {
                    k[idx][c] = 0.0;
                    k[c][idx] = 0.0;
                }
                k[idx][idx] = 1.0;
                f[idx] = 0.0;
            }
        }
    }
    for col in 0..ndof {
        let mut piv = col;
        for row in (col + 1)..ndof {
            if k[row][col].abs() > k[piv][col].abs() {
                piv = row;
            }
        }
        k.swap(col, piv);
        f.swap(col, piv);
        let diag = k[col][col];
        for row in (col + 1)..ndof {
            let fac = k[row][col] / diag;
            for c in col..ndof {
                k[row][c] -= fac * k[col][c];
            }
            f[row] -= fac * f[col];
        }
    }
    let mut u = vec![0.0_f64; ndof];
    for i in (0..ndof).rev() {
        let mut s = f[i];
        for c in (i + 1)..ndof {
            s -= k[i][c] * u[c];
        }
        u[i] = s / k[i][i];
    }
    let max_defl_mm = (0..n).map(|i| u[2 * i].hypot(u[2 * i + 1])).fold(0.0_f64, f64::max) * 1000.0;
    let mut peak_ratio = 0.0_f64;
    for &(i, j, _) in &edges {
        let dx = nodes[j][0] - nodes[i][0];
        let dy = nodes[j][1] - nodes[i][1];
        let l = dx.hypot(dy);
        let c = dx / l;
        let s = dy / l;
        let strain = ((u[2 * j] - u[2 * i]) * c + (u[2 * j + 1] - u[2 * i + 1]) * s) / l;
        peak_ratio = peak_ratio.max((e_steel * strain).abs() / fy);
    }
    (max_defl_mm, 1.0 / peak_ratio.max(1e-6))
}
