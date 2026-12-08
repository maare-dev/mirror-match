from current_camera import CURRENT_CAMERA

from menu import *
from loop import *
import graphics

def exit_correctly(cap):
    cap.release()
    graphics.clear()

def main():
    cap = cv2.VideoCapture(CURRENT_CAMERA)
    _, _ = cap.read()
    x = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    y = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    graphics.init(graphics.TITLE, x, y)
    menu()
    loop(cap)
    exit_correctly(cap)

if __name__ == "__main__":
    main()
