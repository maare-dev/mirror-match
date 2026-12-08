import graphics
import cv2

def _mouse_callback(event, x, y, flags, param):
    global play_pressed
    if event == cv2.EVENT_LBUTTONUP:
        play_pressed = True
play_pressed = False
def menu():
    global play_pressed
    cv2.setMouseCallback(graphics._WIN_TITLE, _mouse_callback)
    play_pressed = False
    while not play_pressed:
        play_pressed = graphics.menu_update()
        cv2.waitKey(1)