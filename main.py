# main.py - Made by Astaroth - FINAL EXAM PROJECT
from menu import Menu
from game import SnakeGame
from highscore import Leaderboard
from stats import GameStats
from achievements import Achievements
from utils import clear_screen, RED, YELLOW, RESET

def main():
    menu = Menu()
    leaderboard = Leaderboard()
    stats = GameStats()
    achievements = Achievements()

    while True:
        choice = menu.show_main_menu()

        if choice == "1":
            game = SnakeGame(
                difficulty=menu.difficulty,
                theme=menu.theme,
                wrap_around=menu.wrap_around,
                sound_on=menu.sound_on
            )
            game.run_game()

            # Game over processing
            clear_screen()
            print(f"{RED}GAME OVER! Final Score: {game.score}{RESET}")
            name = input("Enter your name for leaderboard: ") or "Player"
            leaderboard.add_score(name, game.score)
            stats.add_game(game.score)
            new_ach = achievements.check_and_unlock(game.score, game.lives)
            if new_ach:
                print(f"{YELLOW}New Achievements: {', '.join(new_ach)}!{RESET}")
            input("\nPress Enter to return to menu...")

        elif choice == "2":
            menu.change_difficulty()
        elif choice == "3":
            menu.change_theme()
        elif choice == "4":
            menu.toggle_wrap()
        elif choice == "5":
            menu.toggle_sound()
        elif choice == "6":
            menu.show_instructions()
        elif choice == "7":
            clear_screen()
            print("=== LEADERBOARD ===")
            for i, (n, s) in enumerate(leaderboard.get_top(), 1):
                print(f"{i}. {n} - {s}")
            input("\nPress Enter...")
        elif choice == "8":
            clear_screen()
            print(f"Games Played: {stats.games_played}")
            print(f"Total Points: {stats.total_points}")
            print("\nAchievements:")
            for a in achievements.unlocked:
                print("✓", a)
            input("\nPress Enter...")
        elif choice == "9":
            if input("Really quit? (y/n): ").lower() == "y":
                clear_screen()
                print("Thanks for playing! Good luck in exam!")
                break

if __name__ == "__main__":
    main()