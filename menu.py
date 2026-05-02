# menu.py
from utils import clear_screen, YELLOW, CYAN, RESET

class Menu:
    def __init__(self):
        self.difficulty = "Medium"
        self.theme = "Neon"
        self.wrap_around = False
        self.sound_on = True

    def show_main_menu(self):
        clear_screen()
        wrap_str = "ON " if self.wrap_around else "OFF"
        sound_str = "ON " if self.sound_on else "OFF"
        print(f"{CYAN}╔════════════════════════════════════════╗")
        print(f"║{'     NEON SNAKE - FINAL EXAM EDITION    '}║")
        print(f"╠════════════════════════════════════════╣")
        print(f"║ {'1. Start Game':<39}║")
        print(f"║ {'2. Difficulty: ' + self.difficulty:<39}║")
        print(f"║ {'3. Theme: ' + self.theme:<39}║")
        print(f"║ {'4. Wrap-Around: ' + wrap_str:<39}║")
        print(f"║ {'5. Sound: ' + sound_str:<39}║")
        print(f"║ {'6. Instructions':<39}║")
        print(f"║ {'7. Leaderboard':<39}║")
        print(f"║ {'8. Statistics & Achievements':<39}║")
        print(f"║ {'9. Quit':<39}║")
        print(f"╚════════════════════════════════════════╝{RESET}")
        choice = input(f"{YELLOW}Enter 1-9: {RESET}")
        return choice

    def change_difficulty(self):
        print("1.Easy 2.Medium 3.Hard")
        c = input("Choice: ")
        if c == "1": self.difficulty = "Easy"
        elif c == "3": self.difficulty = "Hard"
        else: self.difficulty = "Medium"

    def change_theme(self):
        print("1.Neon 2.Retro 3.Space")
        c = input("Choice: ")
        if c == "2": self.theme = "Retro"
        elif c == "3": self.theme = "Space"
        else: self.theme = "Neon"

    def toggle_wrap(self):
        self.wrap_around = not self.wrap_around

    def toggle_sound(self):
        self.sound_on = not self.sound_on

    def show_instructions(self):
        clear_screen()
        print("Controls: WASD or Arrow keys\nP = Pause\nQ = Quit\nEat food to grow!\nBonus ♦ = 50 pts")
        input("\nPress Enter to return...")