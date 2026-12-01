from pathlib import Path
import cv2
from ultralytics import YOLO

from menu import *
from loop import *
import graphics

def exit_correctly():
    graphics.clear()

def main():
    graphics.init(graphics.TITLE, 100, 100)
    menu()
    loop()
    exit_correctly()

if __name__ == "__main__":
    main()
