;; AEGIS-EMBODIED v3.1 — Homoiconic Lisp Cinema Plan-Séquence & Golden-Hour Mood Spec
;; Refined after v3.0 1:1 4K visual audit: dramatic 19deg golden-hour chiaroscuro,
;; unobstructed hero Steadicam rail tracking AEGIS-01 from Konbini -> 12deg DSM Canopy -> Changi Gate A3.

(defcinema aegis_cinema_v3_2 "AEGIS-EMBODIED v3.2 SOTA-Final — Golden-Hour Dual-Zone Plan-Séquence")

(defduration
  (seconds 24.0)
  (fps 24)
  (physics-hz 50))

(deflighting
  (sun-azimuth 24.0)
  (sun-elevation 19.0)
  (sun-color 1.00 0.74 0.42)
  (sun-intensity 9.4)
  (konbini-warm 1.00 0.76 0.42)
  (changi-sky 0.36 0.58 0.88)
  (shaft-density 0.92)
  (exposure -0.22))

;; Continuous unbroken C2 Catmull-Rom Plan-Séquence camera rail:
;; Carefully framed so AEGIS-01, its 6-DOF ceramic grasp, walking humanoids, DSM trusses,
;; and glowing amber AVSEC_STERILE curtain remain hero-framed with zero mast/pedestrian occlusion!
;; (kf time_s cam_x cam_y cam_z look_x look_y look_z fov_deg dof_aperture)
(defcamera-rail
  (kf  0.0   2.2  2.20   5.0    6.4  0.88   8.6   54.0  0.006)
  (kf  4.2   4.4  1.65   7.2    7.2  0.98  10.8   50.0  0.008)
  (kf  7.8   9.2  1.48   9.4    7.5  1.02  11.1   42.0  0.012)
  (kf 10.6   9.4  1.72   7.4    9.8  0.96   9.8   48.0  0.009)
  (kf 14.5  11.0  2.28   6.2   15.4  1.50   9.2   54.0  0.007)
  (kf 18.2  15.8  2.65   6.2   20.0  1.78   9.2   54.0  0.006)
  (kf 21.4  19.2  2.35   5.8   22.5  1.72   9.2   52.0  0.006)
  (kf 24.0  18.4  2.85   4.8   22.7  1.76   9.4   56.0  0.005))
