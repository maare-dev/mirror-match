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
    p1.pose = POSES[random.choice(list(POSES.keys()))]
    cap = cv2.VideoCapture(0)
    while cap:
        success, frame = cap.read()
        if not success:
            return
        results = model(frame, verbose=False)
        for result in results:
            if result.keypoints is not None and len(result.keypoints.data) > 0:
                kpts = result.keypoints.data[0].cpu().numpy()
                if kpts.shape[0] == 17:
                    score = how_close(kpts, p1.pose)
                    p1.percent = int(score * 100)
        graphics.update(p1, p2, p1.pose)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            return
    graphics.clear()