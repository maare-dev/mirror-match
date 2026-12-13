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

def _exit_correctly(cap):
    cap.release()
    graphics.clear()

def _get_video_capture():
    cap = None
    match platform.system():
        case "Windows": cap = cv2.VideoCapture(CURRENT_CAMERA, cv2.CAP_DSHOW)
        case "Linux": cap = cv2.VideoCapture(CURRENT_CAMERA, cv2.CAP_V4L2)
        case _: cap = cv2.VideoCapture(CURRENT_CAMERA)
    return cap

def main():
    cap = _get_video_capture()
    _, _ = cap.read()
    x = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    y = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    graphics.init(graphics.DEFAULT_TITLE, x, y)

    menu_scene.run()
    result_left, result_right = game_scene.run(cap)
    ending_scene.run(result_left, result_right)

    _exit_correctly(cap)

if __name__ == "__main__":
    main()
