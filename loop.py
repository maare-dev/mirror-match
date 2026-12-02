from poses import POSES
from pathlib import Path
import cv2
import numpy as np
from pose_math import how_close
import graphics
from ultralytics import YOLO
import random
from memory import PlayerInfo

def loop():
    p1 = PlayerInfo()
    p2 = PlayerInfo()
    model_path = Path(__file__).parent / "yolo26s-pose.pt"
    model = YOLO(model_path)
    current_pose = random.choice(list(POSES.keys()))
    cap = cv2.VideoCapture(0)
    frames = 0
    while cap:
        success, frame = cap.read()
        if not success:
            return
        results = model(frame, verbose=False)
        if frames % 150 == 0:
            frames = 0
            current_pose = random.choice(list(POSES.keys()))
        for result in results:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                p1.pose = result.keypoints.data[0].cpu().numpy()
                if p1.pose.shape[0] == 17:
                    score = how_close(p1.pose, POSES[current_pose])
                    p1.percent = int(score * 100)
        graphics.update(p1, p2, current_pose)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            return
        frames += 1
    graphics.clear()