import cv2
import numpy as np
from poses import POSES

# connection of YOLO/COCO pose
_SKELETON = [
    (0, 1), (0, 2), (1, 3), (2, 4),
    (5, 6), (5, 7), (7, 9), (6, 8), (8, 10),
    (5, 11), (6, 12), (11, 12),
    (11, 13), (13, 15), (12, 14), (14, 16),
]

def draw_pose_img(name: str) -> np.ndarray:
    """
    draws pose by name and returns image

    args - name

    returns image
    """
    if name not in POSES:
        print("pose not found")
    else:
        pose = POSES[name]
        img = np.zeros((500, 400, 3), dtype=np.uint8)
        scale = 45
        offset_x = 200
        offset_y = 260

        points = []
        for x, y, conf in pose:
            px = int(x * scale + offset_x)
            py = int(y * scale + offset_y)
            points.append((px, py, conf))

        for idx1, idx2 in _SKELETON:
            x1, y1, c1 = points[idx1]
            x2, y2, c2 = points[idx2]
            if c1 >= 0.5 and c2 >= 0.5:
                cv2.line(img, (x1, y1), (x2, y2), (0, 255, 0), 8)

        for i in range(len(points)):
            px, py, conf = points[i]
            if i == 0:
                cv2.circle(img, (px, py), 24, (0, 255, 0), -1)
                continue
            if conf >= 0.5:
                cv2.circle(img, (px, py), 4, (0, 255, 0), -1)

        return img
    return None

def _draw_pose(name: str) -> None:
    """
    visualizes pose by name

    args - name

    returns void
    """
    if name not in POSES:
        print("pose not found")
    else:
        img = draw_pose_img(name)
        if img is None:
            return
        cv2.putText(img, "press any key to exit", (20, 575), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
        cv2.putText(img, f"pose: {name}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)

        cv2.imshow("pose view", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

if __name__ == "__main__":
    print("available poses:", ", ".join(POSES.keys()))
    names = list(input("pose name: ").split())
    if names == ['all']:
        names = POSES
    for name in names:
        _draw_pose(name)
