"""Assemble the engine's release folder that launcher/scripts/package_windows.py --engine-dir expects.

    python ci/assemble_engine.py OUT_DIR

Takes the freshly built engine (engine/target/x86_64-pc-windows-msvc/release/kelvaroq-engine.exe and
kelvaroq-watch.exe, plus engine/target/shader-replace), the third-party runtime files kept in
vendor/engine-native (DLSS/Streamline, FSR, XeSS, Agility SDK, SDL3, MFG Unlocker), the engine's
manifests and licence texts, writes SHA256.txt and source.zip (the engine's corresponding source).
"""

import hashlib
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine"
VENDOR = ROOT / "vendor" / "engine-native"
RELEASE = ENGINE / "target" / "x86_64-pc-windows-msvc" / "release"
SHADERS = ENGINE / "target" / "shader-replace"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1]).resolve()
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(VENDOR, out)

    for name in ("kelvaroq-engine.exe", "kelvaroq-watch.exe"):
        src = RELEASE / name
        if not src.is_file():
            sys.exit(f"missing engine build output: {src}")
        shutil.copy2(src, out / name)

    if not SHADERS.is_dir() or not any(SHADERS.glob("*.dxil")):
        sys.exit(f"no replacement shaders in {SHADERS}")
    shutil.copytree(SHADERS, out / "shader-replace")

    (out / "manifest").mkdir(exist_ok=True)
    for kvm in sorted((ENGINE / "manifest").glob("*.kvm")):
        shutil.copy2(kvm, out / "manifest" / kvm.name)

    for name in ("LICENSE", "NOTICE", "THIRD_PARTY.md"):
        shutil.copy2(ENGINE / name, out / name)
    shutil.copytree(ENGINE / "licenses", out / "licenses")

    pinned = ["kelvaroq-engine.exe", "kelvaroq-watch.exe", "SDL3.dll", "LICENSE-SDL3.txt"]
    pinned += ["manifest/" + p.name for p in sorted((out / "manifest").glob("*.kvm"))]
    lines = [f"{sha256(out / name)} *{name}" for name in pinned if (out / name).is_file()]
    (out / "SHA256.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    commit = os.environ.get("GITHUB_SHA", "")
    if len(commit) == 40:
        (out / "COMMIT.txt").write_text(commit + "\n", encoding="utf-8")

    with zipfile.ZipFile(out / "source.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(ENGINE.rglob("*")):
            rel = path.relative_to(ENGINE)
            if not path.is_file() or rel.parts[0] == "target":
                continue
            archive.write(path, "engine/" + rel.as_posix())

    print(f"engine folder ready: {out}")
    for line in lines:
        print("  " + line)


if __name__ == "__main__":
    main()
