import os
import config
if config.DEBUG == False:
    os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
import pygame

def init(): pygame.mixer.init()

def set_background_music(path, volume = 0.3):
    pygame.mixer.music.load(path)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play(loops=-1)

def pause(): pygame.mixer.music.pause()

def unpause(): pygame.mixer.music.unpause()

def load_sound(path, volume = 0.3):
    sound = pygame.mixer.Sound(path)
    sound.set_volume(volume)
    return sound

def play_sound(sound): sound.play()
