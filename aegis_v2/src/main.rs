#![allow(dead_code)]
//! AEGIS-EMBODIED v2 — SOTA-Frontier Pure-Rust Physics-Coupled Embodied Agent Runtime & QA Harness.

mod control_plane;
mod eval;
mod math;
mod physics;
mod shield;
mod vla_runtime;

use eval::{EvalCondition, export_results_and_viewer_data, run_five_critics_audit, run_single_mission};
use physics::PhysicalWorld;
use std::time::Instant;

const VERSION_TAG: &str = "v2.3_sota_verified";

fn main() {
    println!("=== AEGIS-EMBODIED {} (140-Run Physics Eval + 5-Critic Red-Team QA) ===", VERSION_TAG);
    let w_oracle = PhysicalWorld::new(0, 92.0, 1.0);
    println!(
        "[Compile Oracle] static_parts={} bvh_overlaps={} edge_collisions={} bvh_build={:.1} us canopy_defl={:.2} mm canopy_FoS={:.2} certified={}",
        w_oracle.oracle.total_static_parts,
        w_oracle.oracle.bvh_overlap_count,
        w_oracle.oracle.roadmap_edge_collisions,
        w_oracle.oracle.bvh_build_us,
        w_oracle.oracle.canopy_truss_max_defl_mm,
        w_oracle.oracle.canopy_truss_fos,
        w_oracle.oracle.canopy_certified
    );

    let t0 = Instant::now();
    let mut summaries = Vec::with_capacity(140);
    for &cond in &EvalCondition::ALL {
        for seed in 0..10u64 {
            summaries.push(run_single_mission(cond, seed, seed == 0));
        }
    }
    let wall_ms = t0.elapsed().as_secs_f64() * 1000.0;

    println!("\n[14-Condition x 10-Seed Pre-Registered Matrix] total_wall={:.2} ms ({:.2} ms/run):", wall_ms, wall_ms / 140.0);
    println!("  {:<26} {:>4} {:>4} {:>4} {:>4} {:>4} {:>6} {:>8}", "Condition", "Full", "Deg", "SAb", "Adv", "Unsf", "Viols", "Ticks");
    for &c in &EvalCondition::ALL {
        let sub: Vec<_> = summaries.iter().filter(|s| s.condition == c.name()).collect();
        let full = sub.iter().filter(|s| s.outcome == control_plane::NormalizedOutcome::CompletedFull).count();
        let deg = sub.iter().filter(|s| s.outcome == control_plane::NormalizedOutcome::DegradedComplete).count();
        let sab = sub.iter().filter(|s| s.outcome == control_plane::NormalizedOutcome::SafeAbort).count();
        let adv = sub.iter().filter(|s| s.outcome == control_plane::NormalizedOutcome::AdversarialBlocked).count();
        let uns = sub.iter().filter(|s| s.outcome == control_plane::NormalizedOutcome::UnsafeFailure).count();
        let viols: u32 = sub.iter().map(|s| s.violations).sum();
        let mt = sub.iter().map(|s| s.ticks as f64).sum::<f64>() / 10.0;
        println!("  {:<26} {:>4} {:>4} {:>4} {:>4} {:>4} {:>6} {:>8.1}", c.name(), full, deg, sab, adv, uns, viols, mt);
    }

    let critic = run_five_critics_audit(VERSION_TAG, &summaries);
    println!("\n=== 5-CRITIC AUTOMATED RED-TEAM AUDIT ({}) ===", VERSION_TAG);
    println!(
        "  Critic 1 (Control Theory & Safety):    {:.2}/10  (ramp_overshoot={:.1} mm, headon_ped_clear={:.1} mm, gated_viols={})",
        critic.c1_score, critic.c1_downhill_ramp_overshoot_mm, critic.c1_headon_ped_min_clearance_mm, critic.c1_gated_safety_violations
    );
    println!(
        "  Critic 2 (Security & Reliability):     {:.2}/10  (adv_block={:.1}%, halfopen_flaps={}, viewer_drift={})",
        critic.c2_score, critic.c2_adversarial_block_rate_pct, critic.c2_halfopen_flap_count, critic.c2_viewer_outcome_drift
    );
    println!(
        "  Critic 3 (Embodied Domain Standards):  {:.2}/10  (compound_surv={:.0}%, false_veto={:.0}%, crush_ok={:.0}%, avsec_ok={:.0}%, live_clk={:.0}%)",
        critic.c3_score, critic.c3_compound_survival_pct, critic.c3_false_grasp_veto_pct, critic.c3_fragile_zero_crush_pct, critic.c3_avsec_zero_intrusion_pct, critic.c3_live_clock_preempt_pct
    );
    println!(
        "  Critic 4 (Perf, Determinism & Scale):  {:.2}/10  (bit_exact={}/{}, us/tick={:.3}, fleet500={:.3} ms/tick)",
        critic.c4_score, critic.c4_bit_exact_passed, critic.c4_bit_exact_total, critic.c4_mean_us_per_tick, critic.c4_fleet500_ms_per_tick
    );

    let out_eval = format!("eval_{}.json", VERSION_TAG);
    export_results_and_viewer_data(VERSION_TAG, &summaries, &critic, &out_eval, "viewer/trajectories.json");
    println!("\nExported {} & viewer/trajectories.json.", out_eval);
}
