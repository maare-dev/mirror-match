"""Entry point for the self-contained release executable."""

import argparse
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import traceback


def _self_command(*args: str) -> list[str]:
    if getattr(sys, "frozen", False):
        return [sys.executable, *args]
    return [sys.executable, str(Path(__file__).resolve()), *args]


def _child_environment(external_program: bool = False) -> dict[str, str]:
    env = os.environ.copy()
    if getattr(sys, "frozen", False):
        env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
        if external_program:
            for name in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
                original = env.get(f"{name}_ORIG")
                if original is None:
                    env.pop(name, None)
                else:
                    env[name] = original
    return env


def _error_log_path() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return base / "MirrorMatch" / "Cache" / "error.log"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / "MirrorMatch" / "error.log"
    base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    return base / "mirror-match" / "error.log"


def _launch_prompt_terminal() -> None:
    command = _self_command("--prompt")
    env = _child_environment(external_program=True)
    if sys.platform == "win32":
        subprocess.Popen(command, env=env, creationflags=subprocess.CREATE_NEW_CONSOLE)
    elif sys.platform == "darwin":
        script = """
on run argv
    set commandText to item 1 of argv
    tell application "Terminal"
        activate
        set runTab to do script commandText
        set runWindow to window of runTab
        repeat 50 times
            if busy of runTab then exit repeat
            delay 0.1
        end repeat
        repeat while busy of runTab
            delay 0.2
        end repeat
        close runWindow
    end tell
end run
"""
        shell_command = "exec " + shlex.join(command)
        subprocess.Popen(
            ["osascript", "-e", script, shell_command],
            env=env, start_new_session=True,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        terminals = (
            ("x-terminal-emulator", ["-T", "Mirror Match", "-e"]),
            ("gnome-terminal", ["--title=Mirror Match", "--"]),
            ("kgx", ["--"]),
            ("konsole", ["-e"]),
            ("xfce4-terminal", ["-x"]),
            ("mate-terminal", ["--"]),
            ("xterm", ["-T", "Mirror Match", "-e"]),
            ("alacritty", ["-e"]),
            ("kitty", ["--"]),
        )
        for name, options in terminals:
            executable = shutil.which(name)
            if executable:
                subprocess.Popen(
                    [executable, *options, *command],
                    env=env, start_new_session=True,
                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return
        raise RuntimeError("No supported terminal emulator was found.")


def _read_camera() -> int:
    while True:
        value = input("Camera number (usually 0): ").strip()
        if value.isdecimal():
            return int(value)
        print("Enter a non-negative integer.")


def _start_game(camera: int) -> None:
    command = _self_command("--game", "--camera", str(camera))
    options = {"env": _child_environment(), "stdin": subprocess.DEVNULL,
               "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if sys.platform == "win32":
        options["creationflags"] = subprocess.CREATE_NO_WINDOW
    else:
        options["start_new_session"] = True
    subprocess.Popen(command, **options)


def _run_game(camera: int) -> None:
    log_path = _error_log_path()
    log_path.unlink(missing_ok=True)
    try:
        from main import main as run_game
        run_game(camera)
    except Exception:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(traceback.format_exc(), encoding="utf-8")
        raise


def _check_bundle() -> None:
    from ultralytics import YOLO

    root = Path(__file__).resolve().parent
    model = root / "yolo26s-pose.pt"
    assets = [root / "assets" / f"{name}_bg.mp3"
              for name in ("first", "second", "third")]
    missing = [str(path) for path in (model, *assets) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing resources: " + ", ".join(missing))
    YOLO(model)
    print("Resources and model loaded successfully.")


def _check_game() -> None:
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    import cv2
    import numpy as np
    import game_scene

    cv2.imshow = lambda *args: None
    cv2.waitKey = lambda *args: -1

    class Capture:
        count = 0

        def isOpened(self):
            return True

        def read(self):
            self.count += 1
            if self.count <= 2:
                return True, np.zeros((480, 640, 3), dtype=np.uint8)
            return False, None

    game_scene.run(Capture())
    print("Game scene loaded and processed two frames successfully.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Mirror Match")
    parser.add_argument("--game", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--prompt", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--camera", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--check-bundle", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--check-game", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.check_bundle:
        _check_bundle()
    elif args.check_game:
        _check_game()
    elif args.game:
        _run_game(0 if args.camera is None else args.camera)
    elif args.prompt:
        try:
            camera = _read_camera()
        except EOFError:
            return
        _start_game(camera)
    else:
        _launch_prompt_terminal()


if __name__ == "__main__":
    main()
