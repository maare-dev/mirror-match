from pathlib import Path
import random
from typing import Any

import config
import cv2
import graphics
import torch
from memory import PlayerInfo
from pose_math import how_close
from poses import POSES
import sounds
from ultralytics import YOLO

# list of background musics
_BACKGROUNDS = [
    str(Path(__file__).parent / "assets" / "first_bg.mp3"),
    str(Path(__file__).parent / "assets" / "second_bg.mp3"),
    str(Path(__file__).parent / "assets" / "third_bg.mp3"),
]


def _r(*args) -> tuple[Any, ...]:
    """
    private function for correct returning result

    pauses background music

    returns what was given
    """
    sounds.pause()
    return args


def run(cap: cv2.VideoCapture, device: str = "cpu") -> tuple[int, int]:
    """
    game scene

    args - current video capture and inference device

    returns game scores
    """
    p1 = PlayerInfo()
    p1.side = 0
    p2 = PlayerInfo()
    p2.side = 1

    model_path = Path(__file__).parent / "yolo26s-pose.pt"
    model = YOLO(model_path)
    if device == "auto":
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
    if device.startswith("cuda") and not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable. Check the NVIDIA driver and PyTorch installation.")
    model.to(device)

    current_pose = random.choice(list(POSES.keys()))
    frames = 0
    refresh_rate = 60

    sounds.init()
    sounds.set_background_music(random.choice(_BACKGROUNDS))

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            return _r(p2.result, p1.result)

        frame = cv2.flip(frame, 1)
        half_image = frame.shape[1] // 2

        frame_l = frame[:, half_image:]
        frame_r = frame[:, :half_image]

        result_l = model(frame_l, verbose=False)
        result_r = model(frame_r, verbose=False)

        peoples = 0
        score_l = 0.0
        score_r = 0.0
        p1.pose = None
        p2.pose = None

        for result in result_l:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                keypoints = result.keypoints.data[0].cpu().numpy()
                if keypoints is not None and keypoints.shape[0] == 17:
                    keypoints[:, 0] += half_image
                    p1.pose = keypoints
                    peoples += 1
                    score_l = how_close(p1.pose, POSES[current_pose])

        for result in result_r:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                keypoints = result.keypoints.data[0].cpu().numpy()
                if keypoints is not None and keypoints.shape[0] == 17:
                    p2.pose = keypoints
                    peoples += 1
                    score_r = how_close(p2.pose, POSES[current_pose])

        graphics._WINDOW = frame
        if config.DEBUG:
            print(peoples)

        if peoples == 2:
            p1.percent = int(score_l * 100)
            p2.percent = int(score_r * 100)
            frames += 1

            if refresh_rate > 0:
                if frames >= refresh_rate:
                    if p1.percent >= p2.percent:
                        p1.result += 1
                        graphics.who_earn_score("right")
                    if p1.percent <= p2.percent:
                        p2.result += 1
                        graphics.who_earn_score("left")

                    refresh_rate -= 1
                    frames = 0
                    current_pose = random.choice(list(POSES.keys()))
            else:
                return _r(p2.result, p1.result)

        graphics.game_draw(p1, p2, current_pose, peoples)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            return _r(p2.result, p1.result)

    return _r(p2.result, p1.result)
