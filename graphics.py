import cv2
import numpy as np

from memory import *
from view_pose import draw_pose_img
import big_texts

_WINDOW = None
_WIN_TITLE = ""
TITLE = "Mirror Match"
LEFT_PLAYER_COLOR = (255, 0, 0)
RIGHT_PLAYER_COLOR = (0, 0, 255)
LINE_COLOR = (0, 0, 0)

POSE_CONNECTIONS = [
    (5, 6), (5, 11), (6, 12), (11, 12),
    (5, 7), (7, 9),
    (6, 8), (8, 10),
    (11, 13), (13, 15),
    (12, 14), (14, 16),
]

def init(title, width, height):
    global _WINDOW, _WIN_TITLE
    _WIN_TITLE = title
    _WINDOW = np.zeros((height, width, 3), np.uint8)
    cv2.imshow(title, _WINDOW)

# ---=== AI CODE START ===---

def _overlay_image(bg, fg, center_x, center_y, scale=1.0, angle=0):
    """
    bg: фоновое изображение (BGR)
    fg: вставляемое изображение (BGR или BGRA с прозрачностью)
    center_x, center_y: координаты центра вставки на фоне
    scale: коэффициент масштабирования (1.0 = исходный размер)
    angle: угол поворота в градусах (против часовой стрелки)
    """
    # 1. Добавляем альфа-канал, если его нет (чтобы углы при повороте стали прозрачными)
    if fg.shape[2] == 3:
        fg = cv2.cvtColor(fg, cv2.COLOR_BGR2BGRA)

    h, w = fg.shape[:2]

    # 2. Получаем матрицу поворота и масштабирования вокруг центра картинки
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)

    # 3. Вычисляем новые габариты рамки, чтобы повернутая картинка не обрезалась
    cos = np.abs(M[0, 0])
    sin = np.abs(M[0, 1])
    new_w = int((h * sin) + (w * cos))
    new_h = int((h * cos) + (w * sin))

    # Сдвигаем центр преобразования в центр новой рамки
    M[0, 2] += (new_w / 2) - (w / 2)
    M[1, 2] += (new_h / 2) - (h / 2)

    # Применяем поворот и масштаб (пустые края заполняются прозрачным цветом (0,0,0,0))
    rotated = cv2.warpAffine(
        fg,
        M,
        (new_w, new_h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )

    # 4. Вычисляем координаты вставки на фоне и обрезаем, если выходим за края фона
    x1, y1 = int(center_x - new_w / 2), int(center_y - new_h / 2)
    x2, y2 = x1 + new_w, y1 + new_h

    bg_h, bg_w = bg.shape[:2]
    fg_x1, fg_y1 = max(0, -x1), max(0, -y1)
    fg_x2, fg_y2 = new_w - max(0, x2 - bg_w), new_h - max(0, y2 - bg_h)

    bg_x1, bg_y1 = max(0, x1), max(0, y1)
    bg_x2, bg_y2 = min(bg_w, x2), min(bg_h, y2)

    # Если картинка полностью за пределами фона — ничего не делаем
    if bg_x1 >= bg_x2 or bg_y1 >= bg_y2:
        return bg

    # 5. Смешиваем слои по альфа-каналу (альфа-блендинг)
    fg_crop = rotated[fg_y1:fg_y2, fg_x1:fg_x2]
    bg_crop = bg[bg_y1:bg_y2, bg_x1:bg_x2]

    alpha = fg_crop[:, :, 3:4] / 255.0
    bg[bg_y1:bg_y2, bg_x1:bg_x2] = (
        fg_crop[:, :, :3] * alpha + bg_crop * (1 - alpha)
    ).astype(np.uint8)

    return bg

def _get_point_px(landmark, x_offset, area_w, area_h):
    """Переводит ключевую точку в пиксели экрана."""
    x = landmark.x if hasattr(landmark, "x") else landmark[0]
    y = landmark.y if hasattr(landmark, "y") else landmark[1]
    vis = getattr(landmark, "visibility", 1.0)

    if vis < 0.5:
        return None

    # Если координаты нормализованы (0.0 .. 1.0)
    if 0.0 <= x <= 1.0 and 0.0 <= y <= 1.0:
        return (int(x_offset + x * area_w), int(y * area_h))

    # Если координаты уже переданы в пикселях
    return (int(x), int(y))

def _draw_player_skeleton(img, player: PlayerInfo, color, x_offset, area_w, area_h):
    """Отрисовывает скелет игрока."""
    if player.pose is None:
        return

    landmarks = player.pose.landmark if hasattr(player.pose, "landmark") else player.pose
    if len(landmarks) == 0:
        return

    # Линии костей
    for start_idx, end_idx in POSE_CONNECTIONS:
        if start_idx < len(landmarks) and end_idx < len(landmarks):
            pt1 = _get_point_px(landmarks[start_idx], x_offset, area_w, area_h)
            pt2 = _get_point_px(landmarks[end_idx], x_offset, area_w, area_h)
            if pt1 and pt2:
                cv2.line(img, pt1, pt2, color, 4)

    # Суставы
    for idx in range(11, min(29, len(landmarks))):
        pt = _get_point_px(landmarks[idx], x_offset, area_w, area_h)
        if pt:
            cv2.circle(img, pt, 6, color, -1)

    # Голова (по точке носа)
    nose = _get_point_px(landmarks[0], x_offset, area_w, area_h)
    if nose:
        cv2.circle(img, nose, 18, color, 3)

# ---=== AI CODE END ===---

def ending_update(r_left, r_right):
    cv2.putText(_WINDOW, big_texts.ENDING_TEXT(r_left, r_right), (0, 20), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    cv2.imshow(_WIN_TITLE, _WINDOW)
    _WINDOW.fill(255)

def menu_update():
    cv2.putText(_WINDOW, big_texts.TUTORIAL_TEXT, (0, 20), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    cv2.imshow(_WIN_TITLE, _WINDOW)
    _WINDOW.fill(255)

def update(p1: PlayerInfo, p2: PlayerInfo, pose_name):
    h, w, c = _WINDOW.shape
    half_w = w // 2
    cv2.line(_WINDOW, (w // 2, 0), (w // 2, h), LINE_COLOR, 2)
    pose_img = draw_pose_img(pose_name)
    pose_h, pose_w, pose_c = pose_img.shape
    target_pose_w = w//4
    pose_scale = target_pose_w / pose_w
    _overlay_image(_WINDOW, pose_img, w // 2, pose_h // 2 * pose_scale, pose_scale)

    if p1.side == p2.side:
        cv2.putText(_WINDOW, "YOU ARE IN ONE SIDE! CANNOT CONTINUE THE GAME", (10, h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
    else:
        left_p = p2 if p1.side == 0 else p1
        right_p = p1 if p1.side == 0 else p2

        # Отрисовка скелетов в левой и правой половинах экрана
        _draw_player_skeleton(_WINDOW, left_p, LEFT_PLAYER_COLOR, 0, half_w, h)
        _draw_player_skeleton(_WINDOW, right_p, RIGHT_PLAYER_COLOR, half_w, half_w, h)

        # Вывод процента совпадения и общего счета
        cv2.putText(_WINDOW, f"Match: {left_p.percent}%", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, LEFT_PLAYER_COLOR, 2)
        cv2.putText(_WINDOW, f"Score: {left_p.result}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.9, LEFT_PLAYER_COLOR, 2)

        cv2.putText(_WINDOW, f"Match: {right_p.percent}%", (half_w + 20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                    RIGHT_PLAYER_COLOR, 2)
        cv2.putText(_WINDOW, f"Score: {right_p.result}", (half_w + 20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                    RIGHT_PLAYER_COLOR, 2)

    cv2.imshow(_WIN_TITLE, _WINDOW)
    _WINDOW.fill(255)

def clear():
    cv2.destroyAllWindows()
