import graphics
import cv2

_exit_pressed = False
def _end_mouse_callback(event, x, y, flags, param):
    global _exit_pressed
    if event == cv2.EVENT_LBUTTONUP:
        _exit_pressed = True
def run(r_left, r_right):
    global _exit_pressed
    cv2.setMouseCallback(graphics._WIN_TITLE, _end_mouse_callback)
    _exit_pressed = False
    while not _exit_pressed:
        graphics.ending_draw(r_left, r_right)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            _exit_pressed = True