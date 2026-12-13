class PlayerInfo:
    def __init__(self):
        """
        no arguments

        creates a new instance of PlayerInfo

        contains player info: side, percent, result, pose

        side: right (0) or left (1)

        percent: result of counting how close is player pose to current

        result: game score of player

        pose: pose of player which was detected
        """
        self.side = 0 # 1 - left, 0 - right
        self.percent = 0 # current percent in this frame
        self.result = 0 # result for whole game
        self.pose = [] # current detected pose
