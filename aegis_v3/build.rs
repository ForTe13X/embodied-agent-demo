//! Compiles GCC Fortran 2018 GI + 6x512x512 Seamless Architectural/Character PBR Atlas
//! into a native shared library (`aegis_pcg_gi.dll` / `libaegis_pcg_gi.so` / `libaegis_pcg_gi.dylib`)
//! with strict `-O3 -march=native -funroll-loops -Wall -Wextra -Werror`.

use std::path::PathBuf;
use std::process::Command;

fn main() {
    println!("cargo:rerun-if-changed=fortran/aegis_pcg_gi.f90");
    println!("cargo:rerun-if-env-changed=GFORTRAN");
    let manifest_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let src = manifest_dir.join("fortran").join("aegis_pcg_gi.f90");
    let lib_name = if cfg!(windows) {
        "aegis_pcg_gi.dll"
    } else if cfg!(target_os = "macos") {
        "libaegis_pcg_gi.dylib"
    } else {
        "libaegis_pcg_gi.so"
    };
    let out_lib = manifest_dir.join(lib_name);

    let gf = std::env::var_os("GFORTRAN")
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("gfortran"));

    let mut cmd = Command::new(&gf);
    cmd.args([
        "-O3",
        "-march=native",
        "-funroll-loops",
        "-fno-math-errno",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-shared",
    ]);
    if cfg!(windows) {
        cmd.arg("-static");
    } else {
        cmd.arg("-fPIC");
    }
    let status = cmd
        .arg(&src)
        .arg("-o")
        .arg(&out_lib)
        .status()
        .expect("Failed to spawn gfortran — ensure GCC Fortran is on PATH or set GFORTRAN=/path/to/gfortran");
    assert!(status.success(), "Fortran 2018 compilation failed!");
    println!(
        "cargo:warning=AEGIS-V3: compiled Fortran 2018 GI+PBR library -> {}",
        out_lib.display()
    );
}
