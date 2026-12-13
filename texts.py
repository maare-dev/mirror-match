# text for menu scene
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

def ENDING_TEXT(result_left: int, result_right: int) -> str:
    """
    generates text for ending scene

    agrs - results of players (left and right)
    """
    return f"""
Result: left - {result_left}, right - {result_right}.

Click anywhere to close."""
