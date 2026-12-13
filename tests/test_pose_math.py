import sys
from pathlib import Path

# this is to get access to parent directory files
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
import numpy as np
from ultralytics import YOLO
from pose_math import how_close
from current_camera import CURRENT_CAMERA

# this is pose for testing pose_math.py
_SOLDIER_POSE = np.array(
    [
        [0.0, -3.5, 1.0],
        [-0.2, -3.7, 1.0],
        [0.2, -3.7, 1.0],
        [-0.4, -3.5, 1.0],
        [0.4, -3.5, 1.0],
        [-1.0, -2.5, 1.0],
        [1.0, -2.5, 1.0],
        [-1.1, -1.2, 1.0],
        [1.1, -1.2, 1.0],
        [-1.0, 0.1, 1.0],
        [1.0, 0.1, 1.0],
        [-0.6, 0.0, 1.0],
        [0.6, 0.0, 1.0],
        [-0.5, 2.0, 1.0],
        [0.5, 2.0, 1.0],
        [-0.4, 4.0, 1.0],
        [0.4, 4.0, 1.0],
    ],
    dtype=np.float32,
)

def _main():
    """
    main scene for test_pose_math.py

    visualizing pose and counts percent
    """
    model_path = Path(__file__).parent / ".." / "yolo26s-pose.pt"
    model = YOLO(model_path)

    cap = cv2.VideoCapture(CURRENT_CAMERA)

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        results = model(frame, verbose=False)

        for result in results:
            annotated_frame = result.plot()
            percent = 0

            if result.keypoints is not None and len(result.keypoints.data) > 0:
                kpts = result.keypoints.data[0].cpu().numpy()
                if kpts.shape[0] == 17:
                    score = how_close(kpts, _SOLDIER_POSE)
                    percent = int(score * 100)

            cv2.putText(
                annotated_frame,
                f"{percent}%",
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.5,
                (0, 255, 0),
                3,
            )
            cv2.imshow("YOLO Pose", annotated_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    _main()
