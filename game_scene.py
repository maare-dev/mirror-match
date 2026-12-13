from typing import Any

from poses import POSES
from pathlib import Path
import cv2
import numpy as np
from pose_math import how_close
import graphics
from ultralytics import YOLO
import random
from memory import PlayerInfo
from current_camera import CURRENT_CAMERA
import sounds
import random
import config

# list of background musics
_BACKGROUNDS = ["assets/first_bg.mp3",
               "assets/second_bg.mp3",
               "assets/third_bg.mp3", ]

def _r(*args) -> tuple[Any, ...]:
    """
    private function for correct returning result

    pauses background music

    returns what was given
    """
    sounds.pause()
    return args

def run(cap: cv2.VideoCapture) -> None:
    """
    game scene

    args - current video capture

    returns game scores
    """
    p1 = PlayerInfo()
    p2 = PlayerInfo()
    p2.side = 1
    model_path = Path(__file__).parent / "yolo26s-pose.pt"
    model = YOLO(model_path)
    current_pose = random.choice(list(POSES.keys()))
    frames = 0
    refresh_rate = 60
    sounds.init()
    sounds.set_background_music(random.choice(_BACKGROUNDS))
    while cap:
        peoples = 0
        success, frame = cap.read()
        frame = cv2.flip(frame, 1)
        if not success:
            return _r(p2.result, p1.result)
        half_image = frame.shape[1]//2
        frame_l = frame[:, half_image:]
        frame_r = frame[:, :half_image]
        result_l = model(frame_l, verbose=False)
        result_r = model(frame_r, verbose=False)
        if refresh_rate > 0 and frames > 0:
            if frames % refresh_rate == 0:
                if p1.percent >= p2.percent:
                    p1.result += 1
                    graphics.who_earn_score('right')
                if p1.percent <= p2.percent:
                    p2.result += 1
                    graphics.who_earn_score('left')
                refresh_rate -= 1
                frames = 1
                current_pose = random.choice(list(POSES.keys()))
        elif frames == 0:
            frames = 1
        else:
            return _r(p2.result, p1.result)
        for result in result_l:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                p1.pose = result.keypoints.data[0].cpu().numpy()
                if p1.pose is not None and len(p1.pose.landmark if hasattr(p1.pose, "landmark") else p1.pose) > 12:
                    peoples += 1
                    p1.pose[:, 0] += half_image
                    if p1.pose.shape[0] == 17:
                        score_l = how_close(p1.pose, POSES[current_pose])
        for result in result_r:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                p2.pose = result.keypoints.data[0].cpu().numpy()
                if p2.pose is not None and len(p2.pose.landmark if hasattr(p2.pose, "landmark") else p2.pose) > 12:
                    peoples += 1
                    if p2.pose.shape[0] == 17:
                        score_r = how_close(p2.pose, POSES[current_pose])
        graphics._WINDOW = frame
        if config.DEBUG == True:
            print(peoples)
        if peoples == 2:
            frames += 1
            p1.percent = int(score_l * 100)
            p2.percent = int(score_r * 100)
        graphics.game_draw(p1, p2, current_pose, peoples)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            return _r(p2.result, p1.result)
    return _r(p2.result, p1.result)
