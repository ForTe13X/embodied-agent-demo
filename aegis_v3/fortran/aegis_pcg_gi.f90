! ============================================================================
! AEGIS-EMBODIED v3.0 — Real Fortran 2018 Multi-Bounce Global Illumination,
! 3D 6-Lobe Ambient Cube Baker & 6x512x512 Seamless Cinema PBR Texture Atlas
!
! Compiled cleanly by GCC 16.2 gfortran with:
!   -O3 -march=native -funroll-loops -fno-math-errno -Wall -Wextra -Werror
! ============================================================================
module aegis_fortran_pcg_gi
  use, intrinsic :: iso_c_binding
  implicit none
  private
  public :: aegis_f90_version
  public :: aegis_f90_bake_radiosity_5b
  public :: aegis_f90_bake_ambient_cubes
  public :: aegis_f90_synth_pbr_tex

contains

  integer(c_int) function aegis_f90_version() bind(C, name="aegis_f90_version")
    aegis_f90_version = 20261214_c_int
  end function aegis_f90_version

  ! 1. Exact energy-conserving 5-bounce progressive diffuse radiosity (N patches)
  subroutine aegis_f90_bake_radiosity_5b( &
      n, n_bounces, pos, nrm, area, albedo, direct, &
      out_bounce, out_bounce_energy) &
      bind(C, name="aegis_f90_bake_radiosity_5b")
    integer(c_int), value :: n, n_bounces
    real(c_double), intent(in) :: pos(n, 3), nrm(n, 3), area(n)
    real(c_double), intent(in) :: albedo(n, 3), direct(n, 3)
    real(c_double), intent(out) :: out_bounce(n, 3)
    real(c_double), intent(out) :: out_bounce_energy(n_bounces)

    real(c_double), parameter :: PI_D = 3.14159265358979323846d0
    real(c_double), allocatable :: ff(:, :), rad(:, :), nxt(:, :)
    integer :: i, j, b
    real(c_double) :: px, py, pz, nx, ny, nz
    real(c_double) :: dx, dy, dz, r2, inv_r, ci, cj, fval, rsum, inv_s
    real(c_double) :: inc_r, inc_g, inc_b, e_b

    allocate(ff(n, n), rad(n, 3), nxt(n, 3))
    do i = 1, n
      px = pos(i, 1); py = pos(i, 2); pz = pos(i, 3)
      nx = nrm(i, 1); ny = nrm(i, 2); nz = nrm(i, 3)
      rsum = 0.0d0
      do j = 1, n
        if (i == j) then
          ff(j, i) = 0.0d0
          cycle
        end if
        dx = pos(j, 1) - px; dy = pos(j, 2) - py; dz = pos(j, 3) - pz
        r2 = dx * dx + dy * dy + dz * dz + 0.18d0
        inv_r = 1.0d0 / sqrt(r2)
        ci = (dx * nx + dy * ny + dz * nz) * inv_r
        if (ci <= 0.0d0) then
          ff(j, i) = 0.0d0
          cycle
        end if
        cj = -(dx * nrm(j, 1) + dy * nrm(j, 2) + dz * nrm(j, 3)) * inv_r
        if (cj <= 0.0d0) then
          ff(j, i) = 0.0d0
          cycle
        end if
        fval = (ci * cj * area(j)) / (PI_D * r2 + area(j))
        ff(j, i) = fval
        rsum = rsum + fval
      end do
      if (rsum > 1.0d0) then
        inv_s = 1.0d0 / rsum
        do j = 1, n
          ff(j, i) = ff(j, i) * inv_s
        end do
      end if
    end do

    do i = 1, n
      rad(i, 1) = direct(i, 1); rad(i, 2) = direct(i, 2); rad(i, 3) = direct(i, 3)
      out_bounce(i, 1) = 0.0d0; out_bounce(i, 2) = 0.0d0; out_bounce(i, 3) = 0.0d0
    end do

    do b = 1, n_bounces
      e_b = 0.0d0
      do i = 1, n
        inc_r = 0.0d0; inc_g = 0.0d0; inc_b = 0.0d0
        do j = 1, n
          fval = ff(j, i)
          inc_r = inc_r + fval * rad(j, 1)
          inc_g = inc_g + fval * rad(j, 2)
          inc_b = inc_b + fval * rad(j, 3)
        end do
        nxt(i, 1) = inc_r * albedo(i, 1)
        nxt(i, 2) = inc_g * albedo(i, 2)
        nxt(i, 3) = inc_b * albedo(i, 3)
        out_bounce(i, 1) = out_bounce(i, 1) + nxt(i, 1)
        out_bounce(i, 2) = out_bounce(i, 2) + nxt(i, 2)
        out_bounce(i, 3) = out_bounce(i, 3) + nxt(i, 3)
        e_b = e_b + (nxt(i, 1) + nxt(i, 2) + nxt(i, 3)) * area(i) / 3.0d0
      end do
      out_bounce_energy(b) = e_b
      do i = 1, n
        rad(i, 1) = nxt(i, 1); rad(i, 2) = nxt(i, 2); rad(i, 3) = nxt(i, 3)
      end do
    end do
    deallocate(ff, rad, nxt)
  end subroutine aegis_f90_bake_radiosity_5b

  ! 2. Branchless 3D 6-Lobe Ambient Cube Volume Baker -> out_cubes(4, 6, n_probes) (GPU vec4 aligned!)
  subroutine aegis_f90_bake_ambient_cubes( &
      n_probes, n_patches, probe_pos, patch_pos, patch_nrm, patch_area, &
      patch_total_rad, out_cubes) &
      bind(C, name="aegis_f90_bake_ambient_cubes")
    integer(c_int), value :: n_probes, n_patches
    real(c_double), intent(in) :: probe_pos(n_probes, 3)
    real(c_double), intent(in) :: patch_pos(n_patches, 3), patch_nrm(n_patches, 3)
    real(c_double), intent(in) :: patch_area(n_patches), patch_total_rad(n_patches, 3)
    real(c_float), intent(out) :: out_cubes(4, 6, n_probes)

    real(c_double), parameter :: PI_D = 3.14159265358979323846d0
    integer :: p, j
    real(c_double) :: px, py, pz, dx, dy, dz, r2, inv_r, ux, uy, uz, cj, w
    real(c_double) :: rr, rg, rb, pxw, nxw, pyw, nyw, pzw, nzw
    real(c_double) :: c1r, c1g, c1b, c2r, c2g, c2b, c3r, c3g, c3b
    real(c_double) :: c4r, c4g, c4b, c5r, c5g, c5b, c6r, c6g, c6b

    do p = 1, n_probes
      px = probe_pos(p, 1); py = probe_pos(p, 2); pz = probe_pos(p, 3)
      c1r = 0.0d0; c1g = 0.0d0; c1b = 0.0d0
      c2r = 0.0d0; c2g = 0.0d0; c2b = 0.0d0
      c3r = 0.0d0; c3g = 0.0d0; c3b = 0.0d0
      c4r = 0.0d0; c4g = 0.0d0; c4b = 0.0d0
      c5r = 0.0d0; c5g = 0.0d0; c5b = 0.0d0
      c6r = 0.0d0; c6g = 0.0d0; c6b = 0.0d0
      do j = 1, n_patches
        dx = patch_pos(j, 1) - px; dy = patch_pos(j, 2) - py; dz = patch_pos(j, 3) - pz
        r2 = dx * dx + dy * dy + dz * dz + 0.28d0
        inv_r = 1.0d0 / sqrt(r2)
        ux = dx * inv_r; uy = dy * inv_r; uz = dz * inv_r
        cj = max(0.0d0, -(ux * patch_nrm(j, 1) + uy * patch_nrm(j, 2) + uz * patch_nrm(j, 3)))
        w = (cj * patch_area(j)) / (PI_D * r2 + patch_area(j))
        rr = patch_total_rad(j, 1) * w; rg = patch_total_rad(j, 2) * w; rb = patch_total_rad(j, 3) * w
        pxw = max(0.0d0, ux); nxw = max(0.0d0, -ux)
        pyw = max(0.0d0, uy); nyw = max(0.0d0, -uy)
        pzw = max(0.0d0, uz); nzw = max(0.0d0, -uz)
        c1r = c1r + rr * pxw; c1g = c1g + rg * pxw; c1b = c1b + rb * pxw
        c2r = c2r + rr * nxw; c2g = c2g + rg * nxw; c2b = c2b + rb * nxw
        c3r = c3r + rr * pyw; c3g = c3g + rg * pyw; c3b = c3b + rb * pyw
        c4r = c4r + rr * nyw; c4g = c4g + rg * nyw; c4b = c4b + rb * nyw
        c5r = c5r + rr * pzw; c5g = c5g + rg * pzw; c5b = c5b + rb * pzw
        c6r = c6r + rr * nzw; c6g = c6g + rg * nzw; c6b = c6b + rb * nzw
      end do
      out_cubes(1, 1, p) = real(c1r, c_float); out_cubes(2, 1, p) = real(c1g, c_float); out_cubes(3, 1, p) = real(c1b, c_float); out_cubes(4, 1, p) = 0.0_c_float
      out_cubes(1, 2, p) = real(c2r, c_float); out_cubes(2, 2, p) = real(c2g, c_float); out_cubes(3, 2, p) = real(c2b, c_float); out_cubes(4, 2, p) = 0.0_c_float
      out_cubes(1, 3, p) = real(c3r, c_float); out_cubes(2, 3, p) = real(c3g, c_float); out_cubes(3, 3, p) = real(c3b, c_float); out_cubes(4, 3, p) = 0.0_c_float
      out_cubes(1, 4, p) = real(c4r, c_float); out_cubes(2, 4, p) = real(c4g, c_float); out_cubes(3, 4, p) = real(c4b, c_float); out_cubes(4, 4, p) = 0.0_c_float
      out_cubes(1, 5, p) = real(c5r, c_float); out_cubes(2, 5, p) = real(c5g, c_float); out_cubes(3, 5, p) = real(c5b, c_float); out_cubes(4, 5, p) = 0.0_c_float
      out_cubes(1, 6, p) = real(c6r, c_float); out_cubes(2, 6, p) = real(c6g, c_float); out_cubes(3, 6, p) = real(c6b, c_float); out_cubes(4, 6, p) = 0.0_c_float
    end do
  end subroutine aegis_f90_bake_ambient_cubes

  pure real(c_float) function hash2_p(ix, iy, seed)
    integer, intent(in) :: ix, iy, seed
    integer(c_int64_t) :: h
    h = ieor(int(ix, c_int64_t) * 374761393_c_int64_t, &
             ieor(int(iy, c_int64_t) * 668265263_c_int64_t, int(seed, c_int64_t) * 1442695041_c_int64_t))
    h = iand(h, 4294967295_c_int64_t)
    h = ieor(h, ishft(h, -13))
    h = iand(h * 1274126177_c_int64_t, 4294967295_c_int64_t)
    h = ieor(h, ishft(h, -16))
    hash2_p = real(iand(h, 16777215_c_int64_t), c_float) / 16777215.0_c_float
  end function hash2_p

  pure real(c_float) function vnoise_tile(u, v, period, seed)
    real(c_float), intent(in) :: u, v
    integer, intent(in) :: period, seed
    real(c_float) :: x, y, fx, fy, ux, uy, a, b, c, d
    integer :: ix, iy, ix0, iy0, ix1, iy1
    x = u * real(period, c_float); y = v * real(period, c_float)
    ix = floor(x); iy = floor(y)
    fx = x - real(ix, c_float); fy = y - real(iy, c_float)
    ux = fx * fx * (3.0_c_float - 2.0_c_float * fx)
    uy = fy * fy * (3.0_c_float - 2.0_c_float * fy)
    ix0 = modulo(ix, period); ix1 = modulo(ix + 1, period)
    iy0 = modulo(iy, period); iy1 = modulo(iy + 1, period)
    a = hash2_p(ix0, iy0, seed); b = hash2_p(ix1, iy0, seed)
    c = hash2_p(ix0, iy1, seed); d = hash2_p(ix1, iy1, seed)
    vnoise_tile = (a + (b - a) * ux) * (1.0_c_float - uy) + (c + (d - c) * ux) * uy
  end function vnoise_tile

  pure real(c_float) function fbm_tile(u, v, base_p, octaves, seed)
    real(c_float), intent(in) :: u, v
    integer, intent(in) :: base_p, octaves, seed
    real(c_float) :: acc, amp, norm
    integer :: o, p
    acc = 0.0_c_float; amp = 0.52_c_float; norm = 0.0_c_float; p = base_p
    do o = 1, octaves
      acc = acc + amp * vnoise_tile(u, v, p, seed + o * 31)
      norm = norm + amp
      p = p * 2
      amp = amp * 0.50_c_float
    end do
    fbm_tile = acc / max(norm, 1.0e-5_c_float)
  end function fbm_tile

  ! 3. Seamless 512x512 Cinema Architectural / Robotics / Character PBR + Sobel Normal Synthesizer
  !    Packs two RGBA8/f32 vec4s per texel:
  !      out_albedo_rough(4, sz, sz) = [albedo_r, albedo_g, albedo_b, roughness]
  !      out_normal_ao(4, sz, sz)    = [nx, ny, nz, micro_ao]
  !    kind:
  !      0 = Changi Polished Terrazzo + Brass Expansion Strips + Micro-Aggregate Flecks
  !      1 = Warm Japanese/French Konbini Oak Wood Planks & Shelf Grain
  !      2 = Anodized Brushed Titanium / Dark Steel Truss & Robot Chassis Armor
  !      3 = Tailored Woven Character Wool/Twill Fabric + Subtle Weave Relief
  !      4 = Weathered Brushed Concrete Ramp with Anti-Slip Traction Grooves
  !      5 = Architectural Warm Plaster / Acoustic Tile Wall with Subtle Mineral Texture
  subroutine aegis_f90_synth_pbr_tex(sz, kind, out_albedo_rough, out_normal_ao) &
      bind(C, name="aegis_f90_synth_pbr_tex")
    integer(c_int), value :: sz, kind
    real(c_float), intent(out) :: out_albedo_rough(4, sz, sz)
    real(c_float), intent(out) :: out_normal_ao(4, sz, sz)

    real(c_float), allocatable :: hmap(:, :)
    integer :: x, y, xm, xp, ym, yp, tx, ty
    real(c_float) :: inv_sz, u, v, n_low, n_mid, n_hi, n_grit, w1, w2
    real(c_float) :: hval, r, g, b, rough, ao, brass, fleck, seam, fiber, knot
    real(c_float) :: brush, groove, warp, weft, panel_e, gx, gy, bump_s, inv_len
    real(c_float) :: fu, fv, edge_d

    allocate(hmap(sz, sz))
    inv_sz = 1.0_c_float / real(sz, c_float)

    do y = 1, sz
      v = real(y - 1, c_float) * inv_sz
      do x = 1, sz
        u = real(x - 1, c_float) * inv_sz

        if (kind == 0) then
          ! 0: Changi Gate A3 Polished Warm Stone Terrazzo with fine marble aggregate & brass inlays!
          fu = modulo(u * 2.0_c_float, 1.0_c_float)
          fv = modulo(v * 2.0_c_float, 1.0_c_float)
          edge_d = min(min(fu, 1.0_c_float - fu), min(fv, 1.0_c_float - fv))
          brass = max(0.0_c_float, min(1.0_c_float, (0.010_c_float - edge_d) / 0.004_c_float))
          n_low = fbm_tile(u, v, 4, 4, 101)
          n_mid = vnoise_tile(u, v, 32, 211)
          fleck = vnoise_tile(u, v, 96, 307)
          n_grit = vnoise_tile(u, v, 192, 401)
          hval = 0.50_c_float + 0.04_c_float * (n_low - 0.5_c_float) + 0.05_c_float * (fleck - 0.5_c_float) - 0.14_c_float * brass
          ! Warm Singapore limestone-terrazzo cream/taupe with fine quartz/basalt flecks
          r = 0.62_c_float * (0.86_c_float + 0.20_c_float * n_low) + 0.14_c_float * (fleck - 0.5_c_float)
          g = 0.58_c_float * (0.86_c_float + 0.18_c_float * n_low) + 0.12_c_float * (fleck - 0.5_c_float)
          b = 0.51_c_float * (0.85_c_float + 0.16_c_float * n_low) + 0.09_c_float * (n_grit - 0.5_c_float)
          if (fleck > 0.78_c_float) then
            r = r * 0.74_c_float; g = g * 0.74_c_float; b = b * 0.76_c_float
          else if (fleck < 0.16_c_float) then
            r = min(0.88_c_float, r + 0.12_c_float); g = min(0.85_c_float, g + 0.11_c_float); b = min(0.78_c_float, b + 0.09_c_float)
          end if
          ! Recessed brushed brass inlay strips!
          r = r * (1.0_c_float - brass) + 0.72_c_float * brass
          g = g * (1.0_c_float - brass) + 0.56_c_float * brass
          b = b * (1.0_c_float - brass) + 0.24_c_float * brass
          rough = (0.14_c_float + 0.10_c_float * n_mid) * (1.0_c_float - brass) + 0.26_c_float * brass
          ao = 0.96_c_float - 0.22_c_float * brass

        else if (kind == 1) then
          ! 1: Warm Konbini Natural Oak Wood Planks & Shelves
          tx = floor(u * 4.0_c_float)
          fu = u * 4.0_c_float - real(tx, c_float)
          seam = max(0.0_c_float, min(1.0_c_float, (0.024_c_float - min(fu, 1.0_c_float - fu)) / 0.010_c_float))
          n_low = fbm_tile(u, v, 4, 3, 503)
          knot  = fbm_tile(u, v, 8, 3, 601)
          fiber = 0.5_c_float + 0.5_c_float * sin(6.283185_c_float * (u * 28.0_c_float + 1.6_c_float * knot))
          n_hi  = vnoise_tile(u * 4.0_c_float, v * 0.5_c_float, 64, 709)
          hval = 0.55_c_float + 0.12_c_float * (fiber - 0.5_c_float) + 0.08_c_float * (n_hi - 0.5_c_float) - 0.34_c_float * seam
          r = (0.46_c_float + 0.14_c_float * fiber) * (0.82_c_float + 0.28_c_float * n_low) * (1.0_c_float - 0.72_c_float * seam)
          g = (0.31_c_float + 0.10_c_float * fiber) * (0.80_c_float + 0.26_c_float * n_low) * (1.0_c_float - 0.72_c_float * seam)
          b = (0.17_c_float + 0.06_c_float * fiber) * (0.78_c_float + 0.24_c_float * n_low) * (1.0_c_float - 0.72_c_float * seam)
          rough = 0.44_c_float + 0.18_c_float * (1.0_c_float - fiber) + 0.30_c_float * seam
          ao = 0.94_c_float - 0.45_c_float * seam

        else if (kind == 2) then
          ! 2: Brushed Anodized Titanium / Industrial Steel Truss & Robot Chassis
          brush = fbm_tile(u * 0.5_c_float, v * 8.0_c_float, 8, 3, 811)
          n_mid = fbm_tile(u, v, 16, 3, 907)
          n_grit = vnoise_tile(u, v, 128, 991)
          fu = modulo(u * 2.0_c_float, 1.0_c_float)
          fv = modulo(v * 2.0_c_float, 1.0_c_float)
          panel_e = max(0.0_c_float, min(1.0_c_float, (0.016_c_float - min(min(fu, 1.0_c_float - fu), min(fv, 1.0_c_float - fv))) / 0.008_c_float))
          hval = 0.52_c_float + 0.09_c_float * (brush - 0.5_c_float) + 0.05_c_float * (n_grit - 0.5_c_float) - 0.26_c_float * panel_e
          r = (0.30_c_float + 0.12_c_float * brush) * (0.86_c_float + 0.22_c_float * n_mid) * (1.0_c_float - 0.58_c_float * panel_e)
          g = (0.33_c_float + 0.12_c_float * brush) * (0.86_c_float + 0.22_c_float * n_mid) * (1.0_c_float - 0.58_c_float * panel_e)
          b = (0.37_c_float + 0.13_c_float * brush) * (0.86_c_float + 0.22_c_float * n_mid) * (1.0_c_float - 0.58_c_float * panel_e)
          rough = 0.26_c_float + 0.22_c_float * (1.0_c_float - brush) + 0.24_c_float * panel_e
          ao = 0.96_c_float - 0.42_c_float * panel_e

        else if (kind == 3) then
          ! 3: Tailored Woven Character Wool/Twill Fabric (neutral tintable albedo + crisp weave normals!)
          warp = 0.5_c_float + 0.5_c_float * sin(6.283185_c_float * (u * 96.0_c_float + v * 16.0_c_float))
          weft = 0.5_c_float + 0.5_c_float * sin(6.283185_c_float * (v * 96.0_c_float - u * 16.0_c_float))
          n_low = fbm_tile(u, v, 4, 4, 1103)
          n_grit = vnoise_tile(u, v, 160, 1201)
          hval = 0.50_c_float + 0.18_c_float * (n_low - 0.5_c_float) + 0.08_c_float * (warp * weft - 0.25_c_float)
          r = 0.86_c_float + 0.14_c_float * (n_low - 0.5_c_float) + 0.05_c_float * (warp - 0.5_c_float)
          g = 0.86_c_float + 0.14_c_float * (n_low - 0.5_c_float) + 0.05_c_float * (weft - 0.5_c_float)
          b = 0.86_c_float + 0.14_c_float * (n_low - 0.5_c_float) + 0.04_c_float * (n_grit - 0.5_c_float)
          rough = 0.82_c_float + 0.10_c_float * (1.0_c_float - warp * weft)
          ao = 0.84_c_float + 0.22_c_float * (n_low - 0.5_c_float)

        else if (kind == 4) then
          ! 4: Weathered Industrial Brushed Concrete Ramp with Anti-Slip Traction Grooves
          w1 = fbm_tile(u, v, 4, 3, 1301) - 0.5_c_float
          w2 = fbm_tile(u + 0.31_c_float, v + 0.57_c_float, 4, 3, 1409) - 0.5_c_float
          n_low = fbm_tile(u + 0.04_c_float * w1, v + 0.04_c_float * w2, 4, 4, 1511)
          n_mid = fbm_tile(u, v, 16, 3, 1601)
          n_grit = 0.55_c_float * vnoise_tile(u, v, 128, 1709) + 0.45_c_float * vnoise_tile(u, v, 256, 1801)
          groove = max(0.0_c_float, min(1.0_c_float, (0.14_c_float - modulo(u * 24.0_c_float, 1.0_c_float)) / 0.06_c_float))
          hval = 0.55_c_float + 0.14_c_float * (n_low - 0.5_c_float) + 0.14_c_float * (n_grit - 0.5_c_float) - 0.24_c_float * groove
          r = 0.42_c_float * (0.76_c_float + 0.42_c_float * n_low) + 0.07_c_float * (n_grit - 0.5_c_float) - 0.09_c_float * groove
          g = 0.41_c_float * (0.76_c_float + 0.42_c_float * n_low) + 0.07_c_float * (n_grit - 0.5_c_float) - 0.09_c_float * groove
          b = 0.39_c_float * (0.76_c_float + 0.40_c_float * n_low) + 0.06_c_float * (n_grit - 0.5_c_float) - 0.08_c_float * groove
          rough = min(0.96_c_float, max(0.42_c_float, 0.74_c_float + 0.16_c_float * (n_mid - 0.5_c_float) + 0.14_c_float * groove))
          ao = min(1.0_c_float, max(0.35_c_float, 0.88_c_float - 0.38_c_float * groove + 0.18_c_float * (hval - 0.5_c_float)))

        else
          ! 5: Warm Architectural Plaster / Acoustic Architectural Panel Wall
          ty = floor(v * 4.0_c_float)
          fu = modulo(u * 2.0_c_float, 1.0_c_float)
          fv = v * 4.0_c_float - real(ty, c_float)
          edge_d = min(min(fu, 1.0_c_float - fu), min(fv, 1.0_c_float - fv))
          seam = max(0.0_c_float, min(1.0_c_float, (0.012_c_float - edge_d) / 0.005_c_float))
          n_low = fbm_tile(u, v, 4, 4, 1901)
          n_mid = fbm_tile(u, v, 16, 3, 2003)
          n_grit = vnoise_tile(u, v, 160, 2111)
          hval = 0.52_c_float + 0.10_c_float * (n_low - 0.5_c_float) + 0.10_c_float * (n_grit - 0.5_c_float) - 0.22_c_float * seam
          r = 0.66_c_float * (0.84_c_float + 0.26_c_float * n_low) + 0.04_c_float * (n_mid - 0.5_c_float)
          g = 0.62_c_float * (0.84_c_float + 0.24_c_float * n_low) + 0.04_c_float * (n_mid - 0.5_c_float)
          b = 0.55_c_float * (0.82_c_float + 0.22_c_float * n_low) + 0.03_c_float * (n_mid - 0.5_c_float)
          r = r * (1.0_c_float - 0.45_c_float * seam)
          g = g * (1.0_c_float - 0.45_c_float * seam)
          b = b * (1.0_c_float - 0.45_c_float * seam)
          rough = 0.72_c_float + 0.14_c_float * (n_grit - 0.5_c_float)
          ao = 0.94_c_float - 0.34_c_float * seam
        end if

        hmap(x, y) = hval
        out_albedo_rough(1, x, y) = min(1.0_c_float, max(0.01_c_float, r))
        out_albedo_rough(2, x, y) = min(1.0_c_float, max(0.01_c_float, g))
        out_albedo_rough(3, x, y) = min(1.0_c_float, max(0.01_c_float, b))
        out_albedo_rough(4, x, y) = min(0.98_c_float, max(0.04_c_float, rough))
        out_normal_ao(4, x, y)    = min(1.0_c_float, max(0.25_c_float, ao))
      end do
    end do

    ! Seamless 3x3 Sobel tangent-space micro-normal map extraction
    if (kind == 0) then
      bump_s = 1.2_c_float
    else if (kind == 1) then
      bump_s = 2.0_c_float
    else if (kind == 2) then
      bump_s = 1.8_c_float
    else if (kind == 3) then
      bump_s = 1.4_c_float
    else if (kind == 4) then
      bump_s = 2.2_c_float
    else
      bump_s = 1.5_c_float
    end if

    do y = 1, sz
      ym = modulo(y - 2, sz) + 1
      yp = modulo(y, sz) + 1
      do x = 1, sz
        xm = modulo(x - 2, sz) + 1
        xp = modulo(x, sz) + 1
        gx = (hmap(xp, ym) + 2.0_c_float * hmap(xp, y) + hmap(xp, yp)) &
           - (hmap(xm, ym) + 2.0_c_float * hmap(xm, y) + hmap(xm, yp))
        gy = (hmap(xm, yp) + 2.0_c_float * hmap(x, yp) + hmap(xp, yp)) &
           - (hmap(xm, ym) + 2.0_c_float * hmap(x, ym) + hmap(xp, ym))
        gx = -gx * bump_s
        gy = -gy * bump_s
        inv_len = 1.0_c_float / sqrt(gx * gx + gy * gy + 1.0_c_float)
        out_normal_ao(1, x, y) = gx * inv_len
        out_normal_ao(2, x, y) = gy * inv_len
        out_normal_ao(3, x, y) = inv_len
      end do
    end do

    deallocate(hmap)
  end subroutine aegis_f90_synth_pbr_tex

end module aegis_fortran_pcg_gi
