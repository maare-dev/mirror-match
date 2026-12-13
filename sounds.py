import os
import config
if config.DEBUG == False:
    os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
import pygame

def init() -> None:
    """
    initializes sound

    no arguments

    return void
    """
    pygame.mixer.init()

def set_background_music(path: str, volume: float = 0.3) -> None:
    """
    set background music

    args - path and volume

    returns void
    """
    pygame.mixer.music.load(path)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play(loops=-1)

def pause() -> None:
    """
    pauses background music
    """
    pygame.mixer.music.pause()

def unpause() -> None:
    """
    unpauses background music
    """
    pygame.mixer.music.unpause()

def load_sound(path: str, volume: float = 0.3) -> pygame.mixer.Sound:
    """
    load sound from path

    args - path and volume

    returns sound object
    """
    sound = pygame.mixer.Sound(path)
    sound.set_volume(volume)
    return sound

def play_sound(sound: pygame.mixer.Sound) -> None:
    """
    plays sound

    args - sound object
    """
    sound.play()
