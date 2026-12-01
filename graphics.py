import cv2
import numpy as np
from memory import *

WINDOW = None
TITLE = "Mirror Match"

def init(title, width, height):
    WINDOW = np.zeros((height, width, 3), np.uint8)
    cv2.imshow(title, WINDOW)

def update(p1: PlayerInfo, p2: PlayerInfo, pose):
    pass

def clear():
    cv2.destroyAllWindows()