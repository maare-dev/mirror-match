from pathlib import Path
import cv2
from ultralytics import YOLO

from menu import *
from loop import *
import graphics

def exit_correctly():
    graphics.clear()

def window_scale():
    cap = cv2.VideoCapture(0)
    success, frame = cap.read()
    return frame.shape

def main():
    x, y = window_scale()[0], window_scale()[1]
    graphics.init(graphics.TITLE, x, y)
    menu()
    loop()
    exit_correctly()

if __name__ == "__main__":
    main()
