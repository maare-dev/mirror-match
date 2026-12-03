class PlayerInfo:
    def __init__(self):
        self.side = 0 # 1 - left, 0 - right
        self.percent = 0 # current percent in this frame
        self.result = 0 # result for whole game
        self.pose = [] # current detected pose
