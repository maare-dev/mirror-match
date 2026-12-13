import graphics
import cv2

_play_pressed = False

def _mouse_callback(event, x, y, flags, param) -> None:
    """
    callback function for end mouse events

    this will be called when the mouse button is pressed

    sets _play_pressed to False when the left mouse button is released
    """
    global _play_pressed
    if event == cv2.EVENT_LBUTTONUP:
        _play_pressed = True
def run() -> None:
    """
    menu scene

    LMB to play

    returns void
    """
    global _play_pressed
    cv2.setMouseCallback(graphics._WIN_TITLE, _mouse_callback)
    _play_pressed = False
    while not _play_pressed:
        graphics.menu_draw()
        cv2.waitKey(1)