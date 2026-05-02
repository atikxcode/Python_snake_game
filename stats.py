# stats.py
class GameStats:
    def __init__(self):
        self.file = "stats.txt"
        self.games_played = 0
        self.total_points = 0
        self.load()

    def load(self):
        try:
            with open(self.file, "r") as f:
                data = f.readlines()
                self.games_played = int(data[0])
                self.total_points = int(data[1])
        except:
            pass

    def save(self):
        with open(self.file, "w") as f:
            f.write(str(self.games_played) + "\n")
            f.write(str(self.total_points) + "\n")

    def add_game(self, score):
        self.games_played += 1
        self.total_points += score
        self.save()