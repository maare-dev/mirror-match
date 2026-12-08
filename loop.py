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

def loop():
    p1 = PlayerInfo()
    p2 = PlayerInfo()
    p2.side = 1
    model_path = Path(__file__).parent / "yolo26s-pose.pt"
    model = YOLO(model_path)
    current_pose = random.choice(list(POSES.keys()))
    cap = cv2.VideoCapture(CURRENT_CAMERA)
    frames = 0
    refresh_rate = 60
    while cap:
        success, frame = cap.read()
        frame = cv2.flip(frame, 1)
        if not success:
            return
        half_image = frame.shape[1]//2
        frame_l = frame[:, half_image:]
        frame_r = frame[:, :half_image]
        result_l = model(frame_l, verbose=False)
        result_r = model(frame_r, verbose=False)
        if refresh_rate > 0 and frames > 0:
            if frames % refresh_rate == 0:
                if p1.percent >= p2.percent:
                    p1.result += 1
                if p1.percent <= p2.percent:
                    p2.result += 1
                refresh_rate -= 1
                frames = 1
                current_pose = random.choice(list(POSES.keys()))
        elif frames == 0:
            frames = 1
        else:
            print(p1.result, p2.result)
            return
        for result in result_l:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                p1.pose = result.keypoints.data[0].cpu().numpy()
                p1.pose[:, 0] += half_image
                if p1.pose.shape[0] == 17:
                    score = how_close(p1.pose, POSES[current_pose])
                    p1.percent = int(score * 100)
        for result in result_r:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                p2.pose = result.keypoints.data[0].cpu().numpy()
                if p2.pose.shape[0] == 17:
                    score = how_close(p2.pose, POSES[current_pose])
                    p2.percent = int(score * 100)
        graphics._WINDOW = frame
        graphics.update(p1, p2, current_pose)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            return
        frames += 1
    graphics.clear()