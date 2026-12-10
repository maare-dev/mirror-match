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

def loop(cap):
    p1 = PlayerInfo()
    p2 = PlayerInfo()
    p2.side = 1
    model_path = Path(__file__).parent / "yolo26s-pose.pt"
    model = YOLO(model_path)
    current_pose = random.choice(list(POSES.keys()))
    frames = 0
    refresh_rate = 60
    while cap:
        peoples = 0
        success, frame = cap.read()
        frame = cv2.flip(frame, 1)
        if not success:
            return p2.result, p1.result
        half_image = frame.shape[1]//2
        frame_l = frame[:, half_image:]
        frame_r = frame[:, :half_image]
        result_l = model(frame_l, verbose=False)
        result_r = model(frame_r, verbose=False)
        if refresh_rate > 0 and frames > 0:
            if frames % refresh_rate == 0:
                if p1.percent >= p2.percent:
                    p1.result += 1
                    graphics.who_earn_score('left')
                if p1.percent <= p2.percent:
                    p2.result += 1
                    graphics.who_earn_score('right')
                refresh_rate -= 1
                frames = 1
                current_pose = random.choice(list(POSES.keys()))
        elif frames == 0:
            frames = 1
        else:
            return p2.result, p1.result
        for result in result_l:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                peoples += 1
                p1.pose = result.keypoints.data[0].cpu().numpy()
                p1.pose[:, 0] += half_image
                if p1.pose.shape[0] == 17:
                    score_l = how_close(p1.pose, POSES[current_pose])
        for result in result_r:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                peoples += 1
                p2.pose = result.keypoints.data[0].cpu().numpy()
                if p2.pose.shape[0] == 17:
                    score_r = how_close(p2.pose, POSES[current_pose])
        graphics._WINDOW = frame
        print(peoples)
        if peoples == 2:
            frames += 1
            p1.percent = int(score_l * 100)
            p2.percent = int(score_r * 100)
        graphics.update(p1, p2, current_pose, peoples)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            return p2.result, p1.result
    graphics.clear()