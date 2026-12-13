import graphics
import cv2

_play_pressed = False
def _mouse_callback(event, x, y, flags, param):
    global _play_pressed
    if event == cv2.EVENT_LBUTTONUP:
        _play_pressed = True
def run():
    global _play_pressed
    cv2.setMouseCallback(graphics._WIN_TITLE, _mouse_callback)
    _play_pressed = False
    while not _play_pressed:
        graphics.menu_draw()
        cv2.waitKey(1)