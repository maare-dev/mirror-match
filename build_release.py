"""Build a one-file release on the current operating system."""

from pathlib import Path
import importlib.util
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
NAME = "MirrorMatch"


def main() -> None:
    try:
        import PyInstaller  # noqa: F401
    except ImportError as exc:
        raise SystemExit("Install PyInstaller: python -m pip install pyinstaller") from exc
    try:
        import torch
    except ImportError as exc:
        raise SystemExit("Install the project dependencies before building.") from exc
    if torch.version.cuda is not None:
        raise SystemExit("Build with a CPU-only PyTorch environment to avoid bundling CUDA libraries.")

    command = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--onefile",
        "--name", NAME,
        "--distpath", str(DIST),
        "--workpath", str(ROOT / "build" / "pyinstaller"),
        "--specpath", str(ROOT / "build"),
        "--collect-all", "ultralytics",
        "--collect-binaries", "torchvision",
        "--add-data", f"{ROOT / 'yolo26s-pose.pt'}:.",
        "--add-data", f"{ROOT / 'assets'}:assets",
    ]
    vision_spec = importlib.util.find_spec("torchvision")
    if vision_spec is None or vision_spec.submodule_search_locations is None:
        raise SystemExit("Install torchvision before building.")
    vision_dir = Path(next(iter(vision_spec.submodule_search_locations)))
    native_extensions = [
        path for path in vision_dir.iterdir()
        if path.name.startswith(("_C", "image"))
        and path.suffix in {".so", ".pyd", ".dll", ".dylib"}
    ]
    if not native_extensions:
        raise SystemExit("Could not find the native torchvision extension.")
    for path in native_extensions:
        command.extend(("--add-binary", f"{path}:torchvision"))
    command.append(str(ROOT / "release.py"))
    subprocess.run(command, cwd=ROOT, check=True)

    if sys.platform.startswith("linux"):
        launcher = DIST / f"{NAME}.desktop"
        executable = DIST / NAME
        launcher.write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Mirror Match\n"
            f"Exec={executable}\n"
            "Terminal=false\n"
            "Categories=Game;\n",
            encoding="utf-8",
        )
        launcher.chmod(0o755)
    elif sys.platform == "darwin":
        launcher_script = """
on run
    set appPath to POSIX path of (path to me)
    set binaryPath to appPath & "../MirrorMatch"
    do shell script (quoted form of binaryPath & " >/dev/null 2>&1 &")
end run
"""
        subprocess.run(
            ["osacompile", "-o", str(DIST / f"{NAME}.app"), "-e", launcher_script],
            check=True,
        )


if __name__ == "__main__":
    main()
