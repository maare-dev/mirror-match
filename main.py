import os
import platform
import config
if config.DEBUG == False and platform.system() == "Linux":
    os.environ["XDG_SESSION_TYPE"] = "x11"
    os.environ["QT_QPA_PLATFORM"] = "xcb"
from menu_scene import *
from game_scene import *
import graphics
from ending_scene import *
from current_camera import CURRENT_CAMERA

def exit_correctly(cap):
    cap.release()
    graphics.clear()

def main():
    system = platform.system()
    if system == "Windows":
        cap = cv2.VideoCapture(CURRENT_CAMERA, cv2.CAP_DSHOW)
    elif system == "Linux":
        cap = cv2.VideoCapture(CURRENT_CAMERA, cv2.CAP_V4L2)
    else:
        cap = cv2.VideoCapture(CURRENT_CAMERA)
    _, _ = cap.read()
    x = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    y = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    graphics.init(graphics.TITLE, x, y)
    menu()
    r_left, r_right = loop(cap)
    ending(r_left, r_right)
    exit_correctly(cap)

if __name__ == "__main__":
    main()
