import graphics
import cv2

_exit_pressed = False

def _end_mouse_callback(event, x, y, flags, param) -> None:
    """
    callback function for end mouse events

    this will be called when the mouse button is pressed

    sets _exit_pressed to False when the left mouse button is released
    """
    global _exit_pressed
    if event == cv2.EVENT_LBUTTONUP:
        _exit_pressed = True

def run(r_left: int, r_right: int) -> None:
    """
    ending scene

    LMB, ESC, Q to close

    returns void
    """
    global _exit_pressed
    cv2.setMouseCallback(graphics._WIN_TITLE, _end_mouse_callback)
    _exit_pressed = False
    while not _exit_pressed:
        graphics.ending_draw(r_left, r_right)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            _exit_pressed = True