import argparse
import os
import platform
import config
if config.DEBUG == False and platform.system() == "Linux":
    os.environ["XDG_SESSION_TYPE"] = "x11"
    os.environ["QT_QPA_PLATFORM"] = "xcb"
import menu_scene
import game_scene
import ending_scene
import graphics
import cv2
from current_camera import CURRENT_CAMERA

def _exit_correctly(cap: cv2.VideoCapture) -> None:
    """
    function for exit the program

    clears memory

    args - current video capture

    returns void
    """
    cap.release()
    graphics.clear()

def _get_video_capture(camera: int = CURRENT_CAMERA) -> cv2.VideoCapture:
    """
    function for get video capture

    opens video capture with special driver depending on the platform

    returns video capture
    """
    cap = None
    match platform.system():
        case "Windows": cap = cv2.VideoCapture(camera, cv2.CAP_DSHOW)
        case "Linux": cap = cv2.VideoCapture(camera, cv2.CAP_V4L2)
        case _: cap = cv2.VideoCapture(camera)
    return cap

def main(camera: int = CURRENT_CAMERA, device: str = "cpu"):
    """
    main function, program entry point

    controls the game scenes and runs them

    returns correctly

    camera - camera index
    device - inference device: cpu, cuda:0, or auto
    """
    cap = _get_video_capture(camera)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open camera {camera}")
    success, _ = cap.read()
    if not success:
        cap.release()
        raise RuntimeError(f"Could not read a frame from camera {camera}")
    x = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    y = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    graphics.init(graphics.DEFAULT_TITLE, x, y)

    menu_scene.run()
    result_left, result_right = game_scene.run(cap, device=device)
    ending_scene.run(result_left, result_right)

    _exit_correctly(cap)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mirror Match")
    parser.add_argument("--camera", type=int, default=CURRENT_CAMERA)
    parser.add_argument("--device", default="cpu", help="cpu, cuda:0, or auto")
    args = parser.parse_args()
    main(camera=args.camera, device=args.device)
