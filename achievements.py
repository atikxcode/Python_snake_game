# achievements.py
class Achievements:
    def __init__(self):
        self.file = "achievements.txt"
        self.unlocked = self.load()

    def load(self):
        try:
            with open(self.file, "r") as f:
                return [line.strip() for line in f if line.strip()]
        except:
            return []

    def save(self):
        with open(self.file, "w") as f:
            for a in self.unlocked:
                f.write(a + "\n")

    def check_and_unlock(self, score, lives_left):
        new_ones = []
        if score >= 100 and "First Century" not in self.unlocked:
            new_ones.append("First Century")
        if score >= 200 and "Snake Master" not in self.unlocked:
            new_ones.append("Snake Master")
        if lives_left == 3 and score >= 50 and "Perfect Run" not in self.unlocked:
            new_ones.append("Perfect Run")
        if new_ones:
            self.unlocked.extend(new_ones)
            self.save()
        return new_ones