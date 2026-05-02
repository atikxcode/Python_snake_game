# highscore.py
class Leaderboard:
    def __init__(self):
        self.file = "leaderboard.txt"
        self.scores = self.load()

    def load(self):
        try:
            with open(self.file, "r") as f:
                return [line.strip().split("|") for line in f.readlines() if line.strip()][:5]
        except:
            return []

    def save(self):
        with open(self.file, "w") as f:
            for name, score in self.scores:
                f.write(f"{name}|{score}\n")

    def add_score(self, name, score):
        # 🔧 FIXED: Remove pipe characters from name to prevent save file corruption,
        # since '|' is used as the delimiter when saving/loading.
        safe_name = name.replace("|", "").strip() or "Player"
        self.scores.append([safe_name, str(score)])
        self.scores.sort(key=lambda x: int(x[1]), reverse=True)
        self.scores = self.scores[:5]
        self.save()

    def get_top(self):
        return self.scores