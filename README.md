# kelvaroq-build

Source of Kelvaroq 0.3.1-test.46 (GPL-3.0-or-later, see `engine/NOTICE` and `launcher/NOTICE`) with a
GitHub Actions workflow that builds the Windows x64 package and publishes it as a GitHub Release.

Changes from the source archive:

- The tester-build binding ("activation") was removed: no `KELVAROQ_PC_BIND` / `TESTER` code paths,
  no tester manifest in the desktop launcher or installer, and packaging no longer requires a
  tester-build key for `-test.` versions.

## Layout

| Folder | What |
| --- | --- |
| `engine/` | The engine (Rust workspace, toolchain 1.98.1) |
| `launcher/` | Launcher, desktop app (C#), setup and packaging scripts |
| `vendor/engine-native/` | Prebuilt third-party runtime files the package ships (NVIDIA DLSS/Streamline, AMD FidelityFX, Intel XeSS, D3D12 Agility SDK, SDL3, MFG Unlocker), under their own licences |
| `ci/` | Helper used by the workflow to assemble the engine folder |
| `benchmarks/` | Benchmark results of earlier test builds |

## Release

Every push to `main` (or a manual run of **Build and release**) builds on `windows-latest` and
creates or updates the release `v<version>` with the portable zip, the installer (when Inno Setup
is available) and `SHA256SUMS.txt`. The version comes from `launcher/Cargo.toml`.
