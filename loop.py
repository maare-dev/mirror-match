from poses import POSES
from pathlib import Path
import cv2
import numpy as np
from pose_math import how_close
from ultralytics import YOLO
import random

def generate_pose(tic, pose_name, pose):
    if tic % 90 == 0:
        pose_name = random.choice(list(POSES.keys()))
        pose = POSES[pose_name]
    return pose_name, pose

def loop(poses):
    current_pose_name, current_pose = poses
    success, frame = cap.read()
    if not success:
        return current_pose_name, current_pose

    results = model(frame, verbose=False)

    for result in results:
        annotated_frame = result.plot()
        percent = 0

        if result.keypoints is not None and len(result.keypoints.data) > 0:
            kpts = result.keypoints.data[0].cpu().numpy()
            if kpts.shape[0] == 17:
                score = how_close(kpts, current_pose)
                percent = int(score * 100)

        cv2.putText(
            annotated_frame,
            f"Current pose: {current_pose_name}\n Accuracy: {percent}%",
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 255, 0),
            3,
        )
        cv2.imshow("YOLO Pose", annotated_frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q") or key == 27:
        return current_pose_name, current_pose
    return current_pose_name, current_pose

model_path = Path(__file__).parent / "yolo26s-pose.pt"
model = YOLO(model_path)
cap = cv2.VideoCapture(0)
frame = 0
prev_pose_name = random.choice(list(POSES.keys()))
prev_pose = POSES[prev_pose_name]
while cap.isOpened():
    prev_pose_name, prev_pose = loop(generate_pose(frame, prev_pose_name, prev_pose))
    frame += 1

cap.release()
cv2.destroyAllWindows()




"""

<- тут переменные
init graphics - создать окно
loop:
    input - ввод с камеры
    logic
    graphics
    late input - обрабарываем клавиши
exit

"""