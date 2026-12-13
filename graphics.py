import cv2
import numpy as np
from memory import *
from view_pose import draw_pose_img
import texts
import time

_WINDOW = None # current window frame
_WIN_TITLE = "" # title of current window, do not change
DEFAULT_TITLE = "Mirror Match" # default window title, use if you are normal
_NORMAL_LEFT_PLAYER_COLOR = (255, 0, 0) # normal color of left player
_NORMAL_RIGHT_PLAYER_COLOR = (0, 0, 255) # normal color of right player
_WIN_PLAYER_COLOR = (0, 255, 0) # color of left player when earns score
_LEFT_PLAYER_COLOR = _NORMAL_LEFT_PLAYER_COLOR # color of left player
_RIGHT_PLAYER_COLOR = _NORMAL_RIGHT_PLAYER_COLOR # color of right player
_LINE_COLOR = (0, 0, 0) # color of lines in all scenes
_MIN_CONFIDENCE = 0.5 # confidence for drawing player pose
_WIN_EFFECT_TIME = 1

_previous_time = 0
_time_left_of_win_effect = 0

# connections of keypoints in players pose
_POSE_CONNECTIONS = [
    (5, 6), (5, 11), (6, 12), (11, 12),
    (5, 7), (7, 9),
    (6, 8), (8, 10),
    (11, 13), (13, 15),
    (12, 14), (14, 16),
]

def init(title: str, width: int, height: int) -> None:
    """
    inits window

    args - title, width, height

    sets global variables of window

    returns void
    """
    global _WINDOW, _WIN_TITLE
    _WIN_TITLE = title
    _WINDOW = np.zeros((height, width, 3), np.uint8)
    cv2.imshow(title, _WINDOW)

# ---=== AI CODE START ===---

def _overlay_image(
        bg: np.ndarray,
        fg: np.ndarray,
        center_x: int,
        center_y: int,
        scale: float=1.0,
        angle: float=0) -> np.ndarray:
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

def _get_point_px(
        landmark,
        x_offset:
        float,
        area_w: float,
        area_h: float,
        min_conf: float=_MIN_CONFIDENCE) -> tuple[int, int] | None:
    """Переводит ключевую точку в пиксели экрана, отсеивая точки с низкой уверенностью."""
    if hasattr(landmark, "x"):
        x, y = landmark.x, landmark.y
        # В MediaPipe/YOLO уверенность может называться visibility, presence или score
        conf = getattr(landmark, "visibility", getattr(landmark, "score", 1.0))
    elif isinstance(landmark, dict):
        x, y = landmark["x"], landmark["y"]
        conf = landmark.get("visibility", landmark.get("score", landmark.get("conf", 1.0)))
    else:
        x, y = landmark[0], landmark[1]
        # Если в списке/кортеже больше 2 элементов (например [x, y, conf] или [x, y, z, vis])
        conf = landmark[-1] if len(landmark) > 2 else 1.0

    # Если уверенность ниже порога (или точка None) — не отрисовываем
    if conf is None or conf < min_conf:
        return None

    # Если координаты нормализованы (0.0 .. 1.0)
    if 0.0 <= x <= 1.0 and 0.0 <= y <= 1.0:
        return (int(x_offset + x * area_w), int(y * area_h))

    # Если координаты уже переданы в пикселях
    return (int(x), int(y))


def _draw_player_skeleton(
        img: np.ndarray,
        player: PlayerInfo,
        color,
        x_offset: float,
        area_w: float,
        area_h: float) -> bool:
    """Отрисовывает скелет игрока."""
    if player.pose is None:
        return False

    landmarks = player.pose.landmark if hasattr(player.pose, "landmark") else player.pose
    if len(landmarks) <= 12:
        return False

    # Проверяем наличие обеих точек таза (индексы 11 и 12)
    left_hip = _get_point_px(landmarks[11], x_offset, area_w, area_h)
    right_hip = _get_point_px(landmarks[12], x_offset, area_w, area_h)
    if left_hip is None or right_hip is None:
        return False

    # Линии костей
    for start_idx, end_idx in _POSE_CONNECTIONS:
        if start_idx < len(landmarks) and end_idx < len(landmarks):
            pt1 = _get_point_px(landmarks[start_idx], x_offset, area_w, area_h)
            pt2 = _get_point_px(landmarks[end_idx], x_offset, area_w, area_h)
            if pt1 and pt2:
                cv2.line(img, pt1, pt2, color, 4)

    # Суставы (начиная с плеч, индекс 5)
    for idx in range(5, min(17, len(landmarks))):
        pt = _get_point_px(landmarks[idx], x_offset, area_w, area_h)
        if pt:
            cv2.circle(img, pt, 6, color, -1)

    # Голова (по точке носа)
    nose = _get_point_px(landmarks[0], x_offset, area_w, area_h)
    if nose:
        cv2.circle(img, nose, 18, color, 3)
    return True

# ---=== AI CODE END ===---

def ending_draw(result_left: int, result_right: int) -> None:
    """
    draws ending scene
    """
    cv2.putText(_WINDOW, texts.ENDING_TEXT(result_left, result_right), (0, 20), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    cv2.imshow(_WIN_TITLE, _WINDOW)
    _WINDOW.fill(255)

def menu_draw() -> None:
    """
    draws menu scene
    """
    cv2.putText(_WINDOW, texts.TUTORIAL_TEXT, (0, 20), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    cv2.imshow(_WIN_TITLE, _WINDOW)
    _WINDOW.fill(255)

def who_earn_score(s: str):
    """
    function which must be called when one of players earn some score

    makes effect of earning score

    args - player, who earns score

    set "s" (first argument) to "left" or "right"
    """
    global _LEFT_PLAYER_COLOR, _RIGHT_PLAYER_COLOR, _time_left_of_win_effect, _previous_time
    match s:
        case "right":
            _RIGHT_PLAYER_COLOR = _WIN_PLAYER_COLOR
            _time_left_of_win_effect = _WIN_EFFECT_TIME
            _previous_time = time.time()
        case "left":
            _LEFT_PLAYER_COLOR = _WIN_PLAYER_COLOR
            _time_left_of_win_effect = _WIN_EFFECT_TIME
            _previous_time = time.time()
        case _:
            pass

def game_draw(p1: PlayerInfo, p2: PlayerInfo, pose_name: str, how_many_poses: int=2) -> None:
    """
    draws game scene

    you may set _WINDOW data directly so this function will just draw overlay

    returns void
    """
    global _LEFT_PLAYER_COLOR, _RIGHT_PLAYER_COLOR, _time_left_of_win_effect, _previous_time

    current_time = time.time()
    if _time_left_of_win_effect > 0:
        dt = current_time - _previous_time
        _time_left_of_win_effect -= dt
        if _time_left_of_win_effect <= 0:
            _time_left_of_win_effect = 0
            _LEFT_PLAYER_COLOR = _NORMAL_LEFT_PLAYER_COLOR
            _RIGHT_PLAYER_COLOR = _NORMAL_RIGHT_PLAYER_COLOR
    _previous_time = current_time

    h, w, c = _WINDOW.shape
    half_w = w // 2
    cv2.line(_WINDOW, (w // 2, 0), (w // 2, h), _LINE_COLOR, 2)
    pose_img = draw_pose_img(pose_name)
    pose_h, pose_w, pose_c = pose_img.shape
    target_pose_w = w//4
    pose_scale = target_pose_w / pose_w
    _overlay_image(_WINDOW, pose_img, w // 2, pose_h // 2 * pose_scale, pose_scale)

    font = cv2.FONT_HERSHEY_SIMPLEX

    if how_many_poses > 2:
        amp_text = "AAA! Too many people!"
        (amp_size, _), _ = cv2.getTextSize(amp_text, font, 1.0, 2)
        cv2.putText(_WINDOW, amp_text, ((w-amp_size)//2, h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)

    elif p1.side == p2.side:
        yaios_text = "YOU ARE IN ONE SIDE!"
        (yaios_size, _), _ = cv2.getTextSize(yaios_text, font, 1.0, 2)
        cv2.putText(_WINDOW, yaios_text, ((w-yaios_size)//2, h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
    else:
        left_p = p2 if p1.side == 0 else p1
        right_p = p1 if p1.side == 0 else p2

        left_success = _draw_player_skeleton(_WINDOW, left_p, _LEFT_PLAYER_COLOR, 0, half_w, h)
        right_success = _draw_player_skeleton(_WINDOW, right_p, _RIGHT_PLAYER_COLOR, half_w, half_w, h)

        if not left_success or not right_success:
            way_text = "WHERE ARE YOU?"
            (way_size, _), _ = cv2.getTextSize(way_text, font, 1.0, 2)
            cv2.putText(_WINDOW, way_text, ((w-way_size)//2, h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)

        font_scale = 0.9
        thickness = 2
        offset = 20

        cv2.putText(_WINDOW, f"Match: {left_p.percent}%", (offset, 40), font, font_scale, _LEFT_PLAYER_COLOR, thickness)
        cv2.putText(_WINDOW, f"Score: {left_p.result}", (offset, 80), font, font_scale, _LEFT_PLAYER_COLOR, thickness)

        r_match_text = f"Match: {right_p.percent}%"
        (match_w, _), _ = cv2.getTextSize(r_match_text, font, font_scale, thickness)
        cv2.putText(_WINDOW, r_match_text, (w - match_w - offset, 40), font, font_scale, _RIGHT_PLAYER_COLOR, thickness)

        r_score_text = f"Score: {right_p.result}"
        (score_w, _), _ = cv2.getTextSize(r_score_text, font, font_scale, thickness)
        cv2.putText(_WINDOW, r_score_text, (w - score_w - offset, 80), font, font_scale, _RIGHT_PLAYER_COLOR, thickness)

    cv2.imshow(_WIN_TITLE, _WINDOW)
    _WINDOW.fill(255)

def clear() -> None:
    """
    destroys all windows

    returns void
    """
    cv2.destroyAllWindows()
