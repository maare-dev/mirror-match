import numpy as np


def how_close(pose1: np.ndarray, pose2: np.ndarray) -> float:
    """
    function to count how close the two poses

    args - 2 poses in YOLO/COCO format

    returns float value in range [0, 1]
    """
    good = []
    for i in range(17):
        if pose1[i][2] >= 0.5 and pose2[i][2] >= 0.5:
            good.append(i)

    if len(good) < 4:
        return 0

    if 11 in good and 12 in good:
        c1 = (pose1[11][:2] + pose1[12][:2]) / 2
        c2 = (pose2[11][:2] + pose2[12][:2]) / 2
    else:
        c1 = np.mean(pose1[good, :2], axis=0)
        c2 = np.mean(pose2[good, :2], axis=0)

    p1 = (pose1[good, :2] - c1).flatten()
    p2 = (pose2[good, :2] - c2).flatten()

    cos = np.dot(p1, p2) / (np.linalg.norm(p1) * np.linalg.norm(p2) + 1e-6)
    return ((cos + 1) / 2) ** 6
