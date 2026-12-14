//! Deterministic math primitives, FNV-1a bit-exact hashing, swept-capsule geometry & 3D OBVHS-style BVH.

#[derive(Clone, Copy)]
pub struct Rng(u64);

impl Rng {
    pub const fn new(seed: u64) -> Self {
        Self(seed)
    }
    #[inline]
    pub fn next_u64(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9e37_79b9_7f4a_7c15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
        z ^ (z >> 31)
    }
    #[inline]
    pub fn f64(&mut self) -> f64 {
        ((self.next_u64() >> 11) as f64) * (1.0 / ((1u64 << 53) as f64))
    }
    #[inline]
    pub fn range(&mut self, lo: f64, hi: f64) -> f64 {
        lo + (hi - lo) * self.f64()
    }
    #[inline]
    pub fn usize_range(&mut self, lo: usize, hi: usize) -> usize {
        if hi <= lo {
            return lo;
        }
        lo + (self.next_u64() as usize % (hi - lo))
    }
}

pub fn fnv1a_u64(vals: &[u64]) -> u64 {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    for &v in vals {
        for b in v.to_le_bytes() {
            h ^= b as u64;
            h = h.wrapping_mul(0x0000_0100_0000_01b3);
        }
    }
    h
}

pub fn canon_f64_bits(v: f64) -> u64 {
    if v == 0.0 { 0u64 } else { v.to_bits() }
}

#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Vec2 {
    pub x: f64,
    pub y: f64,
}

impl Vec2 {
    pub const ZERO: Self = Self { x: 0.0, y: 0.0 };
    #[inline]
    pub const fn new(x: f64, y: f64) -> Self {
        Self { x, y }
    }
    #[inline]
    pub fn add(self, o: Self) -> Self {
        Self::new(self.x + o.x, self.y + o.y)
    }
    #[inline]
    pub fn sub(self, o: Self) -> Self {
        Self::new(self.x - o.x, self.y - o.y)
    }
    #[inline]
    pub fn scale(self, s: f64) -> Self {
        Self::new(self.x * s, self.y * s)
    }
    #[inline]
    pub fn dot(self, o: Self) -> f64 {
        self.x * o.x + self.y * o.y
    }
    #[inline]
    pub fn len_sq(self) -> f64 {
        self.dot(self)
    }
    #[inline]
    pub fn len(self) -> f64 {
        self.len_sq().sqrt()
    }
    #[inline]
    pub fn dist(self, o: Self) -> f64 {
        self.sub(o).len()
    }
    #[inline]
    pub fn normalize_or(self, fb: Self) -> Self {
        let l = self.len();
        if l > 1e-12 { self.scale(1.0 / l) } else { fb }
    }
    #[inline]
    pub fn is_finite(self) -> bool {
        self.x.is_finite() && self.y.is_finite()
    }
    #[inline]
    pub fn clamp_len(self, max_l: f64) -> Self {
        let l = self.len();
        if l > max_l && l > 1e-12 {
            self.scale(max_l / l)
        } else {
            self
        }
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Aabb2 {
    pub min: Vec2,
    pub max: Vec2,
}

impl Aabb2 {
    pub const fn new(min_x: f64, min_y: f64, max_x: f64, max_y: f64) -> Self {
        Self {
            min: Vec2::new(min_x, min_y),
            max: Vec2::new(max_x, max_y),
        }
    }

    /// Signed distance from point `p` to AABB (negative inside, positive outside) + outward unit normal.
    pub fn signed_distance_and_normal(&self, p: Vec2) -> (f64, Vec2) {
        let cx = p.x.clamp(self.min.x, self.max.x);
        let cy = p.y.clamp(self.min.y, self.max.y);
        let dx = p.x - cx;
        let dy = p.y - cy;
        let out_d = dx.hypot(dy);
        if out_d > 1e-12 {
            (out_d, Vec2::new(dx / out_d, dy / out_d))
        } else {
            // Inside box: find nearest face
            let dl = p.x - self.min.x;
            let dr = self.max.x - p.x;
            let db = p.y - self.min.y;
            let dt = self.max.y - p.y;
            let m = dl.min(dr).min(db).min(dt);
            if (m - dl).abs() < 1e-12 {
                (-dl, Vec2::new(-1.0, 0.0))
            } else if (m - dr).abs() < 1e-12 {
                (-dr, Vec2::new(1.0, 0.0))
            } else if (m - db).abs() < 1e-12 {
                (-db, Vec2::new(0.0, -1.0))
            } else {
                (-dt, Vec2::new(0.0, 1.0))
            }
        }
    }

    pub fn contains_circle(&self, p: Vec2, radius: f64) -> bool {
        let (sd, _) = self.signed_distance_and_normal(p);
        sd < radius
    }

    /// Continuous swept-capsule (segment p0->p1 with radius `r`) intersection against AABB.
    pub fn swept_capsule_intersects(&self, p0: Vec2, p1: Vec2, r: f64) -> bool {
        // Exact slab test against Minkowski-expanded AABB, followed by corner circle refinement.
        let lo = [self.min.x - r, self.min.y - r];
        let hi = [self.max.x + r, self.max.y + r];
        let p0a = [p0.x, p0.y];
        let d = [p1.x - p0.x, p1.y - p0.y];
        let mut tmin = 0.0_f64;
        let mut tmax = 1.0_f64;
        for k in 0..2 {
            if d[k].abs() < 1e-12 {
                if p0a[k] < lo[k] || p0a[k] > hi[k] {
                    return false;
                }
            } else {
                let inv = 1.0 / d[k];
                let t1 = (lo[k] - p0a[k]) * inv;
                let t2 = (hi[k] - p0a[k]) * inv;
                tmin = tmin.max(t1.min(t2));
                tmax = tmax.min(t1.max(t2));
                if tmax < tmin {
                    return false;
                }
            }
        }
        // Sample exact distance at midpoint & endpoints of overlap interval to eliminate rounded-corner false positives
        let t_mid = 0.5 * (tmin + tmax);
        for &t in &[tmin, t_mid, tmax] {
            let pt = Vec2::new(p0.x + d[0] * t, p0.y + d[1] * t);
            if self.signed_distance_and_normal(pt).0 < r {
                return true;
            }
        }
        false
    }

    pub fn ray_hit_2d(&self, orig: Vec2, dir: Vec2, max_t: f64) -> Option<f64> {
        let p0 = [orig.x, orig.y];
        let da = [dir.x, dir.y];
        let lo = [self.min.x, self.min.y];
        let hi = [self.max.x, self.max.y];
        let mut tmin = 0.0_f64;
        let mut tmax = max_t;
        for k in 0..2 {
            if da[k].abs() < 1e-12 {
                if p0[k] < lo[k] || p0[k] > hi[k] {
                    return None;
                }
            } else {
                let inv = 1.0 / da[k];
                let t1 = (lo[k] - p0[k]) * inv;
                let t2 = (hi[k] - p0[k]) * inv;
                tmin = tmin.max(t1.min(t2));
                tmax = tmax.min(t1.max(t2));
                if tmax < tmin {
                    return None;
                }
            }
        }
        Some(tmin)
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Aabb3 {
    pub min: [f64; 3],
    pub max: [f64; 3],
}

impl Aabb3 {
    pub fn empty() -> Self {
        Self { min: [f64::INFINITY; 3], max: [f64::NEG_INFINITY; 3] }
    }
    pub fn grow(&mut self, o: &Self) {
        for k in 0..3 {
            self.min[k] = self.min[k].min(o.min[k]);
            self.max[k] = self.max[k].max(o.max[k]);
        }
    }
    #[inline]
    pub fn overlaps(&self, o: &Self) -> bool {
        self.min[0] < o.max[0]
            && self.max[0] > o.min[0]
            && self.min[1] < o.max[1]
            && self.max[1] > o.min[1]
            && self.min[2] < o.max[2]
            && self.max[2] > o.min[2]
    }
    #[inline]
    pub fn center(&self, axis: usize) -> f64 {
        0.5 * (self.min[axis] + self.max[axis])
    }
    #[inline]
    pub fn ray_hit(&self, orig: [f64; 3], inv_dir: [f64; 3], t_max: f64) -> Option<f64> {
        let mut tmin = 0.0_f64;
        let mut tmax = t_max;
        for k in 0..3 {
            let t1 = (self.min[k] - orig[k]) * inv_dir[k];
            let t2 = (self.max[k] - orig[k]) * inv_dir[k];
            tmin = tmin.max(t1.min(t2));
            tmax = tmax.min(t1.max(t2));
        }
        if tmax >= tmin { Some(tmin) } else { None }
    }
}

pub struct BvhNode {
    bounds: Aabb3,
    left: u32,
    right: u32,
    start: u32,
    count: u32,
}

pub struct Bvh3 {
    nodes: Vec<BvhNode>,
    indices: Vec<usize>,
}

impl Bvh3 {
    pub fn build(boxes: &[Aabb3]) -> Self {
        let mut indices: Vec<usize> = (0..boxes.len()).collect();
        let mut nodes = Vec::with_capacity(boxes.len() * 2);
        if !boxes.is_empty() {
            Self::build_rec(boxes, &mut indices, &mut nodes, 0, boxes.len());
        }
        Self { nodes, indices }
    }

    fn build_rec(
        boxes: &[Aabb3],
        indices: &mut [usize],
        nodes: &mut Vec<BvhNode>,
        start: usize,
        end: usize,
    ) -> u32 {
        let node_idx = nodes.len() as u32;
        let mut bounds = Aabb3::empty();
        for &id in &indices[start..end] {
            bounds.grow(&boxes[id]);
        }
        let count = end - start;
        nodes.push(BvhNode {
            bounds,
            left: 0,
            right: 0,
            start: start as u32,
            count: count as u32,
        });
        if count <= 4 {
            return node_idx;
        }
        let ext = [
            bounds.max[0] - bounds.min[0],
            bounds.max[1] - bounds.min[1],
            bounds.max[2] - bounds.min[2],
        ];
        let axis = if ext[0] >= ext[1] && ext[0] >= ext[2] {
            0
        } else if ext[1] >= ext[2] {
            1
        } else {
            2
        };
        let mid_c = 0.5 * (bounds.min[axis] + bounds.max[axis]);
        let mut mid = start;
        for i in start..end {
            if boxes[indices[i]].center(axis) < mid_c {
                indices.swap(i, mid);
                mid += 1;
            }
        }
        if mid == start || mid == end {
            mid = (start + end) / 2;
        }
        let left = Self::build_rec(boxes, indices, nodes, start, mid);
        let right = Self::build_rec(boxes, indices, nodes, mid, end);
        nodes[node_idx as usize].left = left;
        nodes[node_idx as usize].right = right;
        nodes[node_idx as usize].count = 0;
        node_idx
    }

    pub fn count_overlaps(&self, boxes: &[Aabb3]) -> usize {
        let mut count = 0usize;
        if self.nodes.is_empty() {
            return 0;
        }
        let mut stack = [0u32; 64];
        for i in 0..boxes.len() {
            let q = &boxes[i];
            let mut sp = 1usize;
            stack[0] = 0;
            while sp > 0 {
                sp -= 1;
                let n = &self.nodes[stack[sp] as usize];
                if !n.bounds.overlaps(q) {
                    continue;
                }
                if n.count > 0 {
                    let s = n.start as usize;
                    let e = s + n.count as usize;
                    for &id in &self.indices[s..e] {
                        if id > i && boxes[id].overlaps(q) {
                            count += 1;
                        }
                    }
                } else {
                    stack[sp] = n.left;
                    stack[sp + 1] = n.right;
                    sp += 2;
                }
            }
        }
        count
    }

    pub fn raycast(&self, boxes: &[Aabb3], orig: [f64; 3], dir: [f64; 3], max_t: f64) -> Option<(usize, f64)> {
        if self.nodes.is_empty() {
            return None;
        }
        let inv = [
            if dir[0].abs() > 1e-12 { 1.0 / dir[0] } else { 1e12 },
            if dir[1].abs() > 1e-12 { 1.0 / dir[1] } else { 1e12 },
            if dir[2].abs() > 1e-12 { 1.0 / dir[2] } else { 1e12 },
        ];
        let mut best_t = max_t;
        let mut best_id = None;
        let mut stack = [0u32; 64];
        let mut sp = 1usize;
        stack[0] = 0;
        while sp > 0 {
            sp -= 1;
            let n = &self.nodes[stack[sp] as usize];
            if n.bounds.ray_hit(orig, inv, best_t).is_none() {
                continue;
            }
            if n.count > 0 {
                let s = n.start as usize;
                let e = s + n.count as usize;
                for &id in &self.indices[s..e] {
                    if let Some(t) = boxes[id].ray_hit(orig, inv, best_t) {
                        best_t = t;
                        best_id = Some(id);
                    }
                }
            } else {
                stack[sp] = n.left;
                stack[sp + 1] = n.right;
                sp += 2;
            }
        }
        best_id.map(|id| (id, best_t))
    }
}
