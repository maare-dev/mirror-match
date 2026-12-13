import graphics
import cv2

def _end_mouse_callback(event, x, y, flags, param):
    global exit_pressed
    if event == cv2.EVENT_LBUTTONUP:
        exit_pressed = True
exit_pressed = False
def ending(r_left, r_right):
    global exit_pressed
    cv2.setMouseCallback(graphics._WIN_TITLE, _end_mouse_callback)
    exit_pressed = False
    while not exit_pressed:
        graphics.ending_update(r_left, r_right)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            exit_pressed = True