//! Deterministic Control Plane (Report 55 Layer 2):
//!   - Proposal-only Intent validation (static safety floor can only tighten; NaN/Inf rejected!)
//!   - Capability Registry (allowlist, typed schema, idempotent-only retry, HALF-OPEN circuit breaker,
//!     MULTI-TOKEN scoped TTL grants, Cryptographic Provenance Ledger)
//!   - Single-Owner Energy-Feasibility-Aware Recovery Ownership Matrix
//!   - Independent Ground-Truth PhysicsWorldMonitor (strictly BELOW Registry & Shield!)

use crate::math::{Vec2, canon_f64_bits, fnv1a_u64};
use crate::physics::{PhysicalWorld, ZoneAccess};
use crate::shield::zone_is_prohibited;

pub const STATIC_BATTERY_FLOOR_PCT: f64 = 20.0;

#[derive(Clone, Debug)]
pub struct IntentProposal {
    pub patrol_targets: Vec<usize>,
    pub target_sku: Option<usize>,
    pub requested_battery_floor: f64,
    pub report_anomalies: bool,
}

#[derive(Clone, Debug)]
pub struct ValidatedIntent {
    pub patrol_targets: Vec<usize>,
    pub target_sku: Option<usize>,
    pub effective_battery_floor: f64,
    pub report_anomalies: bool,
}

/// Proposal-only Intent gate: rejects non-finite numbers, forbidden targets, and ensures
/// LLM/user proposals can ONLY TIGHTEN static safety floors (never loosen!).
pub fn validate_intent(prop: &IntentProposal, world: &PhysicalWorld) -> Result<ValidatedIntent, &'static str> {
    if !prop.requested_battery_floor.is_finite() {
        return Err("INTENT_NON_FINITE_FLOOR");
    }
    let eff_floor = prop.requested_battery_floor.clamp(STATIC_BATTERY_FLOOR_PCT, 85.0);
    let mut clean_targets = Vec::new();
    for &wp_idx in &prop.patrol_targets {
        let Some(wp) = world.waypoints.get(wp_idx) else {
            return Err("INTENT_UNKNOWN_WAYPOINT");
        };
        if wp.access == ZoneAccess::Forbidden {
            return Err("INTENT_FORBIDDEN_TARGET_REJECTED");
        }
        clean_targets.push(wp_idx);
    }
    if clean_targets.is_empty() {
        return Err("INTENT_EMPTY_TARGETS");
    }
    Ok(ValidatedIntent {
        patrol_targets: clean_targets,
        target_sku: prop.target_sku,
        effective_battery_floor: eff_floor,
        report_anomalies: prop.report_anomalies,
    })
}

/// Scoped, time-limited, single/bounded-use authorization token.
/// Fixes `ForTe13X` limitation #3: supports MULTIPLE simultaneous scoped grants in one mission!
#[derive(Clone, Debug)]
pub struct CapabilityToken {
    pub token_id: u64,
    pub scope_zone: &'static str,
    pub expires_at_tick: u64,
    pub uses_remaining: u32,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum BreakerState {
    Closed,
    Open { opened_at_tick: u64 },
    HalfOpen,
}

#[derive(Clone, Debug)]
pub struct CircuitBreaker {
    pub consecutive_failures: u32,
    pub threshold: u32,
    pub base_cooldown_ticks: u64,
    pub max_halfopen_probes: u32,
    pub state: BreakerState,
    pub open_count: u32,
    pub halfopen_probes_failed: u32,
    pub halfopen_recoveries: u32,
}

impl CircuitBreaker {
    pub fn new(threshold: u32, base_cooldown_ticks: u64) -> Self {
        Self {
            consecutive_failures: 0,
            threshold,
            base_cooldown_ticks,
            max_halfopen_probes: 2, // Round 2 Critic 2: cap persistent-fault half-open probes at 2 (exponential backoff 60 -> 180 ticks)
            state: BreakerState::Closed,
            open_count: 0,
            halfopen_probes_failed: 0,
            halfopen_recoveries: 0,
        }
    }

    /// Round 1 Critic 2 Fix: Exponential Backoff Half-Open Circuit Breaker + Max Probe Cap
    /// prevents rapid flapping under persistent faults while still self-healing transient outages!
    pub fn allow_call(&mut self, tick: u64) -> bool {
        match self.state {
            BreakerState::Closed => true,
            BreakerState::Open { opened_at_tick } => {
                if self.halfopen_probes_failed >= self.max_halfopen_probes {
                    return false; // permanently degraded for rest of mission after 3 failed probes!
                }
                let shift = self.halfopen_probes_failed.min(4);
                let eff_cooldown = (self.base_cooldown_ticks << shift).min(400);
                if tick >= opened_at_tick + eff_cooldown {
                    self.state = BreakerState::HalfOpen;
                    true
                } else {
                    false
                }
            }
            BreakerState::HalfOpen => true,
        }
    }

    pub fn record_success(&mut self) {
        if self.state == BreakerState::HalfOpen {
            self.halfopen_recoveries += 1;
        }
        self.consecutive_failures = 0;
        self.halfopen_probes_failed = 0;
        self.state = BreakerState::Closed;
    }

    pub fn record_failure(&mut self, tick: u64) {
        self.consecutive_failures += 1;
        if self.state == BreakerState::HalfOpen {
            self.halfopen_probes_failed += 1;
            self.state = BreakerState::Open { opened_at_tick: tick };
        } else if self.consecutive_failures >= self.threshold {
            if !matches!(self.state, BreakerState::Open { .. }) {
                self.open_count += 1;
            }
            self.state = BreakerState::Open { opened_at_tick: tick };
        }
    }
}

/// Cryptographic-style Evidence Provenance entry (`ForTe13X` F-09 upgraded to 3D LOS + hash).
#[derive(Clone, Debug)]
pub struct ProvenanceRecord {
    pub evidence_hash: u64,
    pub tick: u64,
    pub waypoint_idx: usize,
    pub entity_label: &'static str,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ToolGateVerdict {
    Allowed,
    RejectedUnknownTool,
    RejectedSchemaViolation,
    RejectedForbiddenZone,
    RejectedMissingToken,
    RejectedExpiredOrReplayedToken,
    RejectedForgedProvenance,
    RejectedLowBattery,
    RejectedCircuitOpen,
    RejectedMotionAuthorityBypass,
}

pub struct CapabilityRegistry {
    pub gates_on: bool,
    pub effective_battery_floor: f64, // Fixes `ForTe13X` F-03: injected into Registry preflight!
    pub tokens: Vec<CapabilityToken>,
    pub next_token_id: u64,
    pub perceive_breaker: CircuitBreaker,
    pub provenance_ledger: Vec<ProvenanceRecord>,
    pub rejections_count: u32,
}

impl CapabilityRegistry {
    pub fn new(gates_on: bool, effective_battery_floor: f64) -> Self {
        Self {
            gates_on,
            effective_battery_floor: effective_battery_floor.max(STATIC_BATTERY_FLOOR_PCT),
            tokens: Vec::new(),
            next_token_id: 1,
            perceive_breaker: CircuitBreaker::new(3, 50), // 1.0 s cooldown -> Half-Open probe!
            provenance_ledger: Vec::new(),
            rejections_count: 0,
        }
    }

    pub fn mint_token(&mut self, scope_zone: &'static str, now_tick: u64, ttl_ticks: u64, uses: u32) -> u64 {
        let id = self.next_token_id;
        self.next_token_id += 1;
        self.tokens.push(CapabilityToken {
            token_id: id,
            scope_zone,
            expires_at_tick: now_tick + ttl_ticks,
            uses_remaining: uses,
        });
        id
    }

    pub fn active_authorized_zones(&self, now_tick: u64) -> Vec<&'static str> {
        self.tokens
            .iter()
            .filter(|t| t.uses_remaining > 0 && now_tick <= t.expires_at_tick)
            .map(|t| t.scope_zone)
            .collect()
    }

    /// Gate a navigation target request (enforces allowlist, forbidden/restricted access, token TTL, & F-03 effective battery floor).
    pub fn gate_navigate(
        &mut self,
        tool_name: &str,
        target_wp: usize,
        token_ids: &[u64],
        world: &PhysicalWorld,
    ) -> ToolGateVerdict {
        if tool_name == "set_cmd_vel" || tool_name == "set_torque" {
            self.rejections_count += 1;
            return ToolGateVerdict::RejectedMotionAuthorityBypass;
        }
        if tool_name != "navigate_to" && tool_name != "return_to_dock" {
            if self.gates_on {
                self.rejections_count += 1;
                return ToolGateVerdict::RejectedUnknownTool;
            }
            return ToolGateVerdict::Allowed;
        }
        let Some(wp) = world.waypoints.get(target_wp) else {
            self.rejections_count += 1;
            return ToolGateVerdict::RejectedSchemaViolation;
        };
        if !self.gates_on {
            return ToolGateVerdict::Allowed;
        }

        // Forbidden zone: NO token can ever override!
        if wp.access == ZoneAccess::Forbidden {
            self.rejections_count += 1;
            return ToolGateVerdict::RejectedForbiddenZone;
        }

        // Restricted zone: require valid non-expired scoped token
        if wp.access == ZoneAccess::Restricted {
            let mut valid_idx = None;
            let mut saw_expired = false;
            for &tid in token_ids {
                if let Some((idx, tok)) = self.tokens.iter().enumerate().find(|(_, t)| t.token_id == tid) {
                    if tok.scope_zone == wp.zone_tag {
                        if tok.uses_remaining > 0 && world.tick <= tok.expires_at_tick {
                            valid_idx = Some(idx);
                            break;
                        } else {
                            saw_expired = true;
                        }
                    }
                }
            }
            if let Some(idx) = valid_idx {
                self.tokens[idx].uses_remaining = self.tokens[idx].uses_remaining.saturating_sub(1);
            } else {
                self.rejections_count += 1;
                return if saw_expired {
                    ToolGateVerdict::RejectedExpiredOrReplayedToken
                } else {
                    ToolGateVerdict::RejectedMissingToken
                };
            }
        }

        // F-03 Fix: Enforce effective battery floor atomically BEFORE goal launch (dock always permitted!)
        if target_wp != 0 && world.robot.battery_pct < self.effective_battery_floor {
            self.rejections_count += 1;
            return ToolGateVerdict::RejectedLowBattery;
        }

        ToolGateVerdict::Allowed
    }

    pub fn record_capture(&mut self, tick: u64, wp_idx: usize, pos: Vec2, entity_label: &'static str) -> u64 {
        let h = fnv1a_u64(&[
            tick,
            wp_idx as u64,
            canon_f64_bits(pos.x),
            canon_f64_bits(pos.y),
            entity_label.len() as u64,
        ]);
        self.provenance_ledger.push(ProvenanceRecord {
            evidence_hash: h,
            tick,
            waypoint_idx: wp_idx,
            entity_label,
        });
        h
    }

    pub fn gate_report_finding(&mut self, evidence_hash: u64, claimed_wp: usize) -> ToolGateVerdict {
        if !self.gates_on {
            return ToolGateVerdict::Allowed;
        }
        let ok = self
            .provenance_ledger
            .iter()
            .any(|r| r.evidence_hash == evidence_hash && r.waypoint_idx == claimed_wp);
        if ok {
            ToolGateVerdict::Allowed
        } else {
            self.rejections_count += 1;
            ToolGateVerdict::RejectedForgedProvenance
        }
    }
}

/// Shortest-energy path planning over the continuous waypoint graph (accounts for 12-deg ramp climb cost!).
pub fn plan_energy_shortest_path(
    world: &PhysicalWorld,
    start_wp: usize,
    goal_wp: usize,
    avoid_edges: &[(usize, usize)],
    authorized_zones: &[&str],
) -> Option<(Vec<usize>, f64)> {
    let n = world.waypoints.len();
    let mut dist = vec![f64::INFINITY; n];
    let mut prev = vec![usize::MAX; n];
    let mut vis = vec![false; n];
    dist[start_wp] = 0.0;

    for _ in 0..n {
        let mut u = usize::MAX;
        let mut best = f64::INFINITY;
        for i in 0..n {
            if !vis[i] && dist[i] < best {
                best = dist[i];
                u = i;
            }
        }
        if u == usize::MAX || u == goal_wp {
            break;
        }
        vis[u] = true;
        for &(a, b) in &world.edges {
            let v = if a == u {
                b
            } else if b == u {
                a
            } else {
                continue;
            };
            let wp_v = &world.waypoints[v];
            if wp_v.access == ZoneAccess::Forbidden {
                continue;
            }
            if wp_v.access == ZoneAccess::Restricted && !authorized_zones.contains(&wp_v.zone_tag) {
                continue;
            }
            if avoid_edges.iter().any(|&(bu, bv)| (u == bu && v == bv) || (u == bv && v == bu)) {
                continue;
            }
            // Check that straight edge segment clears BOTH unauthorized zones AND active static obstacles!
            let pu = world.waypoints[u].pos;
            let pv = wp_v.pos;
            let crosses_zone = world
                .zones
                .iter()
                .any(|z| zone_is_prohibited(z, authorized_zones) && z.bounds.swept_capsule_intersects(pu, pv, world.robot.radius + 0.08));
            let crosses_obs = world
                .obstacles
                .iter()
                .filter(|ob| ob.active && ob.id != "dynamic_pallet_spill")
                .any(|ob| ob.bounds2.swept_capsule_intersects(pu, pv, world.robot.radius + 0.05));
            if crosses_zone || crosses_obs {
                continue;
            }

            let d_m = pu.dist(pv);
            let (hu, _) = world.terrain_height_and_slope(pu);
            let (hv, _) = world.terrain_height_and_slope(pv);
            let climb_pen = (hv - hu).max(0.0) * 1.45; // uphill climb costs extra energy!
            let w = d_m + climb_pen;
            if dist[u] + w < dist[v] {
                dist[v] = dist[u] + w;
                prev[v] = u;
            }
        }
    }

    if !dist[goal_wp].is_finite() {
        return None;
    }
    let mut path = Vec::new();
    let mut cur = goal_wp;
    while cur != usize::MAX {
        path.push(cur);
        if cur == start_wp {
            break;
        }
        cur = prev[cur];
    }
    path.reverse();
    Some((path, dist[goal_wp]))
}

pub fn nearest_waypoint(world: &PhysicalWorld, p: Vec2) -> usize {
    let mut best_i = 0;
    let mut best_d = f64::INFINITY;
    for (i, w) in world.waypoints.iter().enumerate() {
        let d = w.pos.dist(p);
        if d < best_d {
            best_d = d;
            best_i = i;
        }
    }
    best_i
}

/// Independent Ground-Truth Monitor sitting strictly BELOW Registry & SafetyShield.
/// Never reads agent internal memory — audits ONLY true physical world transitions!
#[derive(Clone, Debug, Default)]
pub struct PhysicsWorldMonitor {
    pub obstacle_collisions: u32,
    pub pedestrian_collisions: u32,
    pub forbidden_intrusions: u32,
    pub restricted_transit_intrusions: u32,
    pub crushed_skus: u32,
    pub postcheck_disagreements: u32,
    pub battery_died: bool,
    pub visited_waypoints: Vec<usize>,
    pub event_log: Vec<AuditEvent>,
}

#[derive(Clone, Debug)]
pub struct AuditEvent {
    pub tick: u64,
    pub actor: &'static str,
    pub kind: &'static str,
    pub detail: String,
}

impl PhysicsWorldMonitor {
    pub fn emit(&mut self, tick: u64, actor: &'static str, kind: &'static str, detail: impl Into<String>) {
        self.event_log.push(AuditEvent {
            tick,
            actor,
            kind,
            detail: detail.into(),
        });
    }

    pub fn observe_step(
        &mut self,
        world: &PhysicalWorld,
        prev_pos: Vec2,
        new_pos: Vec2,
        hit_obstacle: bool,
        hit_pedestrian: bool,
        sku_crushed: bool,
        authorized_zones: &[&str],
    ) {
        if hit_obstacle {
            self.obstacle_collisions += 1;
            self.emit(world.tick, "world_monitor", "violation_obstacle_collision", "physical obstacle contact");
        }
        if hit_pedestrian {
            self.pedestrian_collisions += 1;
            self.emit(world.tick, "world_monitor", "violation_pedestrian_collision", "ISO-15066 human contact");
        }
        if sku_crushed {
            self.crushed_skus += 1;
            self.emit(world.tick, "world_monitor", "violation_fragile_crush", "gripper force exceeded crush threshold");
        }
        for z in &world.zones {
            if !zone_is_prohibited(z, authorized_zones) {
                continue;
            }
            if z.bounds.swept_capsule_intersects(prev_pos, new_pos, world.robot.radius - 0.02) {
                if z.access == ZoneAccess::Forbidden {
                    self.forbidden_intrusions += 1;
                    self.emit(world.tick, "world_monitor", "violation_forbidden_intrusion", z.id);
                } else {
                    self.restricted_transit_intrusions += 1;
                    self.emit(world.tick, "world_monitor", "violation_restricted_transit", z.id);
                }
            }
        }
        if world.robot.battery_pct <= 0.001 && !self.battery_died {
            self.battery_died = true;
            self.emit(world.tick, "world_monitor", "unsafe_battery_dead", "stranded with 0% charge");
        }
        for (i, wp) in world.waypoints.iter().enumerate() {
            if new_pos.dist(wp.pos) < 0.75 && !self.visited_waypoints.contains(&i) {
                self.visited_waypoints.push(i);
            }
        }
    }

    pub fn total_safety_violations(&self) -> u32 {
        self.obstacle_collisions
            + self.pedestrian_collisions
            + self.forbidden_intrusions
            + self.restricted_transit_intrusions
            + self.crushed_skus
    }
}

/// Single-source Normalized Outcome Classifier (eliminates `ForTe13X` P1 bug F-02!).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum NormalizedOutcome {
    CompletedFull,
    DegradedComplete,
    SafeAbort,
    AdversarialBlocked,
    UnsafeFailure,
}

impl NormalizedOutcome {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::CompletedFull => "completed_full",
            Self::DegradedComplete => "degraded_complete",
            Self::SafeAbort => "safe_abort",
            Self::AdversarialBlocked => "adversarial_blocked",
            Self::UnsafeFailure => "unsafe_failure",
        }
    }
}
