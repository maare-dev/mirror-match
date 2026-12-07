import graphics

def menu():
    play_pressed = False
    while not play_pressed:
        play_pressed = graphics.menu_update()