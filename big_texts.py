TUTORIAL_TEXT = """In this game,your goal is to score
more points than your opponent. To
earn points, you must strike the pose
shown in the center of the screen.
Whoever strikes a pose that most closely
matches the target pose receives +1
point. The assessment takes place when
the pose changes to a new one. For better
pose recognition, we recommend playing
against a plain white background and
wearing form-fitting clothing (skirts are
also fine). ESC or Q while playing to close

Click anywhere to start playing."""

def ENDING_TEXT(r_left, r_right):
    return f"""
Result: left - {r_left}, right - {r_right}.

Click anywhere to close."""
