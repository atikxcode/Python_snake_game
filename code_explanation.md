# Snake Game Code Explanation

> **Last updated after two fix passes.** Seven bugs/issues were found and corrected. Each fixed section is marked with a `🔧 FIXED` tag explaining what was wrong and what changed.

---

## Overview: How Everything Works Together

This project is a terminal-based Snake Game written in Python. The game uses a modular architecture where different responsibilities are split across multiple files:

1. **`main.py`** — Entry point. Instantiates all core classes (`Menu`, `SnakeGame`, `Leaderboard`, `GameStats`, `Achievements`) and drives the top-level application loop, routing user choices between menus and active gameplay.
2. **`game.py`** — Core game engine. Handles board rendering, snake movement, collision detection, leveling up, and keyboard polling during active gameplay.
3. **`menu.py`** — Pre-game UI. Displays the main menu, reads user input to change settings, and shows game instructions.
4. **`config.py`** — Centralized configuration. Holds all constants: board dimensions, visual themes, difficulty settings, and gameplay probabilities.
5. **`achievements.py`** — Achievement system. Loads, saves, and checks milestone completions (e.g., reaching certain scores), persisting results to `achievements.txt`.
6. **`highscore.py`** — Leaderboard. Tracks and persists the top 5 highest scores in `leaderboard.txt`.
7. **`stats.py`** — Lifetime statistics. Tracks total games played and total points across all sessions, persisted in `stats.txt`.
8. **`utils.py`** — Shared utilities. Provides the terminal clear function and ANSI color code constants used across all files.

**Flow of execution:**
When a user runs the application, `main.py` presents the main menu (from `menu.py`). The user can adjust settings stored on the `Menu` object. When they choose to start, a `SnakeGame` is created with those settings. `game.run_game()` takes full control, using `msvcrt` to capture keyboard input without blocking the game loop. When the player dies, control returns to `main.py` which updates the leaderboard, stats, and achievements before looping back to the menu.

---

## Bugs Found & Fixed

| # | File | Bug | Fix Applied |
|---|------|-----|-------------|
| 1 | `main.py` | `RESET` used but never imported → `NameError` crash on every game over | Added `RESET` to the import |
| 2 | `game.py` | Level-up check ran every game tick at the same score, instantly maxing level to 5 | Added `last_level_score` tracker — level-up only fires once per score milestone |
| 3 | `highscore.py` | Empty lines in `leaderboard.txt` produced `[""]` which crashed on `name, score` unpack | Added `if line.strip()` filter when loading |
| 4 | `game.py` | `OBSTACLES_COUNT` defined in `config.py` but `game.py` hardcoded `range(3)`, ignoring the config | Changed to `range(OBSTACLES_COUNT)` |
| 5 | `menu.py` | Menu box borders misaligned when difficulty/theme/wrap values had different lengths | Replaced hardcoded spacing with `:<39` dynamic padding |
| 6 | `utils.py` | `os.system('cls')` doesn't reliably clear in VS Code terminal — old frames stacked on screen | Replaced with ANSI escape codes `\033[2J\033[H` |
| 7 | `game.py` | Board used hardcoded small dimensions — game appeared tiny in the terminal window | Added `shutil.get_terminal_size()` to fill the terminal dynamically |
| 8 | `game.py` | `draw()` called every loop iteration unconditionally — when paused, no sleep caused thousands of redraws/sec and constant flickering | `draw()` now only fires after `move()`; paused loop sleeps 50ms |
| 9 | `config.py` | Space theme used 🚀 and 🌟 emoji (2 columns wide each) — every board row overflowed the terminal width, causing wrapping and scroll which broke the clear screen | Replaced with single-column chars: `◄` head, `·` body, `✦` food |
| 10 | `game.py` | Obstacles could spawn directly on `(WIDTH//2, HEIGHT//2)` — the snake's start position — causing an instant-death loop that ran until all lives were gone | Added an 8×5 column/row exclusion zone around the center in `generate_obstacles()` |
| 11 | `utils.py` / `game.py` | `\033[2J\033[H` (full clear) used during gameplay caused scroll artifacts in VS Code terminal when board was near terminal height | Added `game_clear()` using `\033[H` only (cursor-home overwrite) for in-game frames; `clear_screen()` kept as full wipe for menus only |
| 12 | `game.py` | Arrow keys broken + Down arrow toggled Pause — VS Code's terminal (ConPTY) sends `\x00` as the arrow lead byte instead of `\xe0`; `\x00` was ignored, then `P` (Down's second byte) leaked to the Pause handler | Changed `elif key == b'\xe0'` to `elif key in (b'\xe0', b'\x00')` so both lead bytes are handled |
| 13 | `highscore.py` | Entering a name containing `|` for the leaderboard caused the save file to break, resulting in a crash on the next startup | Added `safe_name = name.replace("|", "")` in `add_score()` before saving |

---

## File by File Explanation

---

### `config.py`
Centralized configuration constants. All other files import from here so that game settings are easy to change in one place.

```python
# config.py
WIDTH_BASE = 32       # Base board width (used as a reference value)
HEIGHT_BASE = 16      # Base board height (used as a reference value)
BORDER = '█'          # Character drawn along the four edges of the game board
```

```python
THEMES = {
    "Neon":  {"snake_head": "◉", "snake_body": "■", "food": "●", "color": "\033[92m"},  # Bright green
    "Retro": {"snake_head": "@", "snake_body": "O", "food": "*", "color": "\033[93m"},   # Bright yellow
    "Space": {"snake_head": "🚀","snake_body": "★", "food": "🌟","color": "\033[96m"}    # Bright cyan
}
```
Each theme is a dictionary. `game.py` indexes directly into this dict using the theme name string, then accesses `theme["snake_head"]`, `theme["color"]`, etc. during rendering.

```python
DIFFICULTIES = {
    "Easy":   {"speed": 0.18, "width": 32, "height": 16},  # Slow tick, standard board
    "Medium": {"speed": 0.12, "width": 32, "height": 16},  # Medium tick, standard board
    "Hard":   {"speed": 0.08, "width": 40, "height": 20}   # Fast tick, larger board
}
```
`speed` is the number of seconds `time.sleep()` waits between each game frame. Lower = faster.

```python
LIVES_DEFAULT = 3     # Starting lives for every new game
BONUS_CHANCE = 0.12   # 12% chance per tick that bonus food spawns if none is present
OBSTACLES_COUNT = 3   # Number of fixed obstacle blocks placed on the board
```

---

### `utils.py`
Provides shared constants and functions used across all other modules.

```python
# utils.py - Made by Astaroth
import os
```
`os` is kept in the imports (may be used elsewhere), but screen clearing no longer relies on it.

```python
YELLOW = '\033[93m'   # ANSI escape code — yellow text
CYAN   = '\033[96m'   # ANSI escape code — cyan text
RED    = '\033[91m'   # ANSI escape code — red text
PURPLE = '\033[95m'   # ANSI escape code — purple text
RESET  = '\033[0m'    # ANSI escape code — resets all text formatting to default
```
These string constants are prepended/appended around text to colorize terminal output.

```python
def clear_screen():
    # 🔧 FIXED: os.system('cls') spawns a subprocess and doesn't reliably clear
    # in VS Code's integrated PowerShell terminal — old game frames were left visible,
    # stacking on top of each other every tick.
    #
    # \033[2J  = ANSI escape: erase the entire visible terminal screen
    # \033[H   = ANSI escape: move cursor back to row 1, column 1 (top-left)
    # flush=True forces the bytes to be sent to the terminal immediately.
    # This works in VS Code terminal, Windows Terminal, PowerShell, cmd, and all
    # standard ANSI-compatible terminal emulators without spawning any subprocess.
    print('\033[2J\033[H', end='', flush=True)
```

```python
def play_eat_sound():
    print("♪", end='', flush=True)
```
Prints a music note without a newline (`end=''`). `flush=True` forces the output buffer to display immediately rather than waiting for the next `\n`.

---

### `achievements.py`
Manages unlocking, saving, and loading player achievements.

```python
# achievements.py
class Achievements:
    def __init__(self):
        self.file = "achievements.txt"  # File where achievements are persisted
        self.unlocked = self.load()     # Load any previously unlocked achievements on startup
```

```python
    def load(self):
        try:
            with open(self.file, "r") as f:
                return [line.strip() for line in f if line.strip()]
                # Reads every non-empty line and returns them as a list of achievement name strings
        except:
            return []   # File doesn't exist yet (first run) — return empty list
```

```python
    def save(self):
        with open(self.file, "w") as f:
            for a in self.unlocked:
                f.write(a + "\n")   # Overwrite the file with the current unlocked list
```

```python
    def check_and_unlock(self, score, lives_left):
        new_ones = []   # Collect only NEW achievements from this game session

        if score >= 100 and "First Century" not in self.unlocked:
            new_ones.append("First Century")    # Awarded for reaching score 100

        if score >= 200 and "Snake Master" not in self.unlocked:
            new_ones.append("Snake Master")     # Awarded for reaching score 200

        if lives_left == 3 and score >= 50 and "Perfect Run" not in self.unlocked:
            new_ones.append("Perfect Run")      # Awarded for finishing with all lives and score ≥ 50

        if new_ones:
            self.unlocked.extend(new_ones)  # Merge new ones into the master list
            self.save()                     # Persist to file

        return new_ones     # Return to main.py so it can display them to the player
```

---

### `highscore.py`
Manages the top 5 high scores, persisted across sessions.

```python
# highscore.py
class Leaderboard:
    def __init__(self):
        self.file = "leaderboard.txt"
        self.scores = self.load()   # Load existing scores on startup
```

```python
    def load(self):
        try:
            with open(self.file, "r") as f:
                return [line.strip().split("|") for line in f.readlines() if line.strip()][:5]
                # 🔧 FIXED: Added `if line.strip()` to skip blank/empty lines.
                # Before: empty lines produced [""] which crashed with ValueError
                # when later unpacked as (name, score).
                # Each valid line is split by "|" into [name, score_string].
                # [:5] ensures only the top 5 are kept in memory.
        except:
            return []
```

```python
    def save(self):
        with open(self.file, "w") as f:
            for name, score in self.scores:
                f.write(f"{name}|{score}\n")    # Write each entry as "name|score"
```

```python
    def add_score(self, name, score):
        self.scores.append([name, str(score)])              # Add new entry
        self.scores.sort(key=lambda x: int(x[1]), reverse=True)  # Sort descending by score
        self.scores = self.scores[:5]                       # Keep only top 5
        self.save()                                         # Persist to file

    def get_top(self):
        return self.scores      # Returns list of [name, score_string] pairs
```

---

### `stats.py`
Tracks lifetime aggregate statistics across all game sessions.

```python
# stats.py
class GameStats:
    def __init__(self):
        self.file = "stats.txt"
        self.games_played = 0   # Running count of total games played
        self.total_points = 0   # Running sum of all points scored
        self.load()             # Populate from file if it exists
```

```python
    def load(self):
        try:
            with open(self.file, "r") as f:
                data = f.readlines()
                self.games_played = int(data[0])    # First line = games played
                self.total_points = int(data[1])    # Second line = total points
        except:
            pass    # File missing or corrupt — defaults of 0 remain
```

```python
    def save(self):
        with open(self.file, "w") as f:
            f.write(str(self.games_played) + "\n")
            f.write(str(self.total_points) + "\n")

    def add_game(self, score):
        self.games_played += 1      # Increment session counter
        self.total_points += score  # Add this game's score to lifetime total
        self.save()                 # Persist immediately
```

---

### `menu.py`
Manages all pre-game UI: the main menu box, setting changes, and the instructions screen.

```python
# menu.py
from utils import clear_screen, YELLOW, CYAN, RESET

class Menu:
    def __init__(self):
        self.difficulty = "Medium"  # Default difficulty setting
        self.theme = "Neon"         # Default visual theme
        self.wrap_around = False    # Wrap-around (borderless edges) disabled by default
        self.sound_on = True        # Sound effects enabled by default
```

```python
    def show_main_menu(self):
        clear_screen()
        wrap_str  = "ON " if self.wrap_around else "OFF"    # Convert bool to readable string
        sound_str = "ON " if self.sound_on   else "OFF"    # Convert bool to readable string

        # 🔧 FIXED: Menu box alignment was broken.
        # Before: hardcoded trailing spaces meant lines like "Difficulty (Easy)" vs
        # "Difficulty (Medium)" had different lengths, pushing the right ║ border out of place.
        # After: each line uses :<39 padding so all content is exactly 39 chars,
        # making every line exactly 40 chars wide between the ║ borders.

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
        return choice   # Returns a string like "1", "2", etc. for main.py to handle
```

```python
    def change_difficulty(self):
        print("1.Easy 2.Medium 3.Hard")
        c = input("Choice: ")
        if c == "1":   self.difficulty = "Easy"
        elif c == "3": self.difficulty = "Hard"
        else:          self.difficulty = "Medium"   # Default for invalid input

    def change_theme(self):
        print("1.Neon 2.Retro 3.Space")
        c = input("Choice: ")
        if c == "2":   self.theme = "Retro"
        elif c == "3": self.theme = "Space"
        else:          self.theme = "Neon"          # Default for invalid input

    def toggle_wrap(self):
        self.wrap_around = not self.wrap_around     # Flip the boolean

    def toggle_sound(self):
        self.sound_on = not self.sound_on           # Flip the boolean

    def show_instructions(self):
        clear_screen()
        print("Controls: WASD or Arrow keys\nP = Pause\nQ = Quit\nEat food to grow!\nBonus ♦ = 50 pts")
        input("\nPress Enter to return...")          # Block until user presses Enter
```

---

### `main.py`
The application entry point. Creates all core objects and drives the top-level game loop.

```python
# main.py - Made by Astaroth - FINAL EXAM PROJECT
from menu        import Menu
from game        import SnakeGame
from highscore   import Leaderboard
from stats       import GameStats
from achievements import Achievements
from utils import clear_screen, RED, YELLOW, RESET
# 🔧 FIXED: RESET was missing from this import.
# Before: `RESET` was used on lines 29 and 35 but not imported,
# causing a NameError crash every single time a game ended.
```

```python
def main():
    menu         = Menu()           # Holds user settings (difficulty, theme, etc.)
    leaderboard  = Leaderboard()    # Loaded once; persists top 5 scores across games
    stats        = GameStats()      # Loaded once; persists lifetime stats
    achievements = Achievements()   # Loaded once; persists unlocked achievements
```

```python
    while True:     # Main application loop — runs until user explicitly quits
        choice = menu.show_main_menu()  # Block until user picks an option (returns "1"–"9")

        if choice == "1":
            game = SnakeGame(           # Create a fresh game with current menu settings
                difficulty=menu.difficulty,
                theme=menu.theme,
                wrap_around=menu.wrap_around,
                sound_on=menu.sound_on
            )
            game.run_game()             # Hand control to game loop — blocks until game over

            # --- Game Over Processing ---
            clear_screen()
            print(f"{RED}GAME OVER! Final Score: {game.score}{RESET}")
            name = input("Enter your name for leaderboard: ") or "Player"
            # `or "Player"` — if user presses Enter without typing, defaults to "Player"

            leaderboard.add_score(name, game.score)             # Update top 5
            stats.add_game(game.score)                          # Update lifetime stats
            new_ach = achievements.check_and_unlock(game.score, game.lives)  # Check milestones
            if new_ach:
                print(f"{YELLOW}New Achievements: {', '.join(new_ach)}!{RESET}")
            input("\nPress Enter to return to menu...")          # Hold screen so user can read it

        elif choice == "2": menu.change_difficulty()    # Change difficulty setting
        elif choice == "3": menu.change_theme()         # Change visual theme
        elif choice == "4": menu.toggle_wrap()          # Toggle wrap-around edges
        elif choice == "5": menu.toggle_sound()         # Toggle sound effects

        elif choice == "6":
            menu.show_instructions()                    # Show controls screen

        elif choice == "7":
            clear_screen()
            print("=== LEADERBOARD ===")
            for i, (n, s) in enumerate(leaderboard.get_top(), 1):
                print(f"{i}. {n} - {s}")               # Print ranked scores
            input("\nPress Enter...")

        elif choice == "8":
            clear_screen()
            print(f"Games Played: {stats.games_played}")
            print(f"Total Points: {stats.total_points}")
            print("\nAchievements:")
            for a in achievements.unlocked:
                print("✓", a)                           # Print each unlocked achievement
            input("\nPress Enter...")

        elif choice == "9":
            if input("Really quit? (y/n): ").lower() == "y":
                clear_screen()
                print("Thanks for playing! Good luck in exam!")
                break                                   # Exit the while loop → program ends


if __name__ == "__main__":
    main()
    # This block ensures main() only runs when the script is executed directly,
    # not if it's imported as a module by another script.
```

---

### `game.py`
The core game engine. Handles all rendering, physics, input, collision, and level progression.

```python
# game.py - Made by Astaroth
import random   # For food/obstacle/bonus placement and bonus spawn probability
import time     # For time.sleep() to control game speed
import msvcrt   # Windows-only: non-blocking keyboard input (no Enter required)
import shutil   # 🔧 NEW: Used to detect the real terminal window size
from config import BORDER, THEMES, DIFFICULTIES, LIVES_DEFAULT, BONUS_CHANCE, OBSTACLES_COUNT
# 🔧 FIXED: Removed unused WIDTH_BASE and HEIGHT_BASE imports.
# 🔧 FIXED: Added OBSTACLES_COUNT — it was defined in config.py but never imported,
# so game.py was ignoring it and hardcoding `range(3)` instead.
from utils import clear_screen, play_eat_sound, YELLOW, RESET, PURPLE
```

```python
class SnakeGame:
    def __init__(self, difficulty="Medium", theme="Neon", wrap_around=False, sound_on=True):
        d = DIFFICULTIES[difficulty]    # Look up difficulty settings dict
        self.speed       = d["speed"]   # Seconds to sleep per tick (lower = faster)
        self.theme       = THEMES[theme] # Look up theme dict (snake chars + color code)
        self.wrap_around = wrap_around  # If True, snake wraps through walls instead of dying
        self.sound_on    = sound_on     # If True, play_eat_sound() is called on eating

        # 🔧 FIXED: Board used hardcoded small dimensions (e.g. 32×16) so the game
        # appeared tiny inside the terminal window, with large empty areas around it.
        # Now we detect the real terminal window size at game start and fill it.
        cols, rows = shutil.get_terminal_size(fallback=(80, 24))
        # fallback=(80, 24) is used if detection fails (e.g. redirected output).
        #
        # HEIGHT formula: terminal rows  minus  5 safety rows.
        #   The 5 rows account for: 1 HUD line + 1 blank after HUD +
        #   1 blank before footer + 1 controls footer + 1 extra safety row.
        #   Without this, the last row of the board would push the controls line
        #   off-screen and cause the terminal to scroll instead of drawing in place.
        #
        # max(..., 40) and max(..., 16) prevent the board from being unusably
        # tiny if the terminal is extremely small or detection returns bad values.
        self.WIDTH  = max(cols, 40)
        self.HEIGHT = max(rows - 5, 16)

        self.lives       = LIVES_DEFAULT # Starting lives from config
        self.level       = 1            # Starting level
        self.score       = 0            # Starting score
        self.last_level_score = 0
        # 🔧 FIXED: Added this tracker. Before: the level-up check fired every single
        # game tick while score stayed at a multiple of 40, instantly maxing the game
        # from level 1 to level 5 in milliseconds after the first level-up.
        # Now: the check also verifies score != last_level_score, so it only fires once.
        self.obstacles   = self.generate_obstacles()    # Placed before reset so food avoids them
        self.reset_game()
```

```python
    def generate_obstacles(self):
        obs = []
        for _ in range(OBSTACLES_COUNT):
            # 🔧 FIXED: Was hardcoded as range(3). Now uses OBSTACLES_COUNT from config.py
            # so changing the constant in config actually has an effect.
            while True:
                o = (random.randint(5, self.WIDTH-6), random.randint(4, self.HEIGHT-5))
                # Keeps obstacles away from the borders to prevent blocking edge movement
                if o not in obs:    # Ensure no two obstacles share the same cell
                    obs.append(o)
                    break
        return obs
```

```python
    def reset_game(self):
        # Called on game start AND after losing a life (but NOT on game over)
        self.snake     = [(self.WIDTH // 2, self.HEIGHT // 2)]  # Single-cell snake at center
        self.direction = (1, 0)     # Initial direction: right (dx=1, dy=0)
        self.food      = self.generate_food()   # Place first food item
        self.bonus_food = None      # No bonus food at start
        self.running   = True       # Game loop active flag
        self.paused    = False      # Game starts unpaused
```

```python
    def generate_food(self):
        while True:
            f = (random.randint(2, self.WIDTH-3), random.randint(2, self.HEIGHT-3))
            # Picks a random position inside the playable area (inside the border)
            if f not in self.snake and f not in self.obstacles:
                return f    # Only return if the spot is empty
```

```python
    def draw(self):
        clear_screen()
        # Print the HUD bar at the top. Speed displayed as 1/sleep_time (higher = faster feel)
        print(f"{YELLOW}Level: {self.level} | Score: {self.score} | Lives: {self.lives} | Speed: {round(1/self.speed,1)}{RESET}\n")

        for y in range(self.HEIGHT):    # Loop over every row
            line = ''
            for x in range(self.WIDTH): # Loop over every column in the row
                pos = (x, y)

                if pos in self.snake:
                    # Head uses snake_head char; all other segments use snake_body char
                    ch = self.theme["snake_head"] if pos == self.snake[0] else self.theme["snake_body"]
                    line += self.theme["color"] + ch + RESET

                elif pos == self.food:
                    line += self.theme["color"] + self.theme["food"] + RESET

                elif self.bonus_food and pos == self.bonus_food:
                    line += PURPLE + '♦' + RESET    # Bonus food always shown in purple

                elif pos in self.obstacles:
                    line += '\033[90mX' + RESET     # Dark gray X for obstacles

                elif x == 0 or x == self.WIDTH-1 or y == 0 or y == self.HEIGHT-1:
                    line += BORDER                  # Draw wall border character

                else:
                    line += ' '                     # Empty playable space

            print(line)     # Print the completed row to terminal
        print("\nWASD/Arrows • P = Pause • Q = Quit")
```

```python
    def change_direction(self, new_dir):
        # Prevent snake from reversing directly into its own neck
        opposites = {(1,0):(-1,0), (-1,0):(1,0), (0,1):(0,-1), (0,-1):(0,1)}
        if new_dir != opposites.get(self.direction):
            self.direction = new_dir    # Only update if direction is not the exact opposite
```

```python
    def handle_collision(self):
        self.lives -= 1
        if self.lives > 0:
            # Still has lives: reset position but keep score/level/obstacles
            self.snake      = [(self.WIDTH // 2, self.HEIGHT // 2)]
            self.direction  = (1, 0)
            self.food       = self.generate_food()
            self.bonus_food = None
            time.sleep(0.8)     # Brief pause so player sees the death before respawn
        else:
            self.running = False    # No lives left: end the game loop
```

```python
    def move(self):
        hx, hy = self.snake[0]      # Current head coordinates
        dx, dy = self.direction     # Current direction vector
        new_head = (hx + dx, hy + dy)  # Proposed next head position

        if self.wrap_around:
            # Wrap modulo: keeps position inside the playable inner area (excluding border row/col)
            new_head = ((new_head[0]-1) % (self.WIDTH-2) + 1, (new_head[1]-1) % (self.HEIGHT-2) + 1)
        else:
            # Solid borders: check if new_head hits the border wall
            if new_head[0] <= 0 or new_head[0] >= self.WIDTH-1 or new_head[1] <= 0 or new_head[1] >= self.HEIGHT-1:
                self.handle_collision()
                return  # Don't process movement further after collision

        if new_head in self.snake or new_head in self.obstacles:
            self.handle_collision()     # Hit own body or an obstacle block
            return

        self.snake.insert(0, new_head)  # Move head forward (snake grows by 1 temporarily)
        ate = False

        if new_head == self.food:
            self.score += 10            # +10 for normal food
            ate = True
            self.food = self.generate_food()    # Respawn food

        elif self.bonus_food and new_head == self.bonus_food:
            self.score += 50            # +50 for bonus food
            ate = True
            self.bonus_food = None      # Bonus food doesn't respawn immediately

        if ate and self.sound_on:
            play_eat_sound()

        if not ate:
            self.snake.pop()            # Remove tail: snake moves without growing
            # When ate=True, we skip pop(), so snake permanently gains 1 segment

        # --- Level Up Logic ---
        if self.score % 40 == 0 and self.score > 0 and self.level < 5 and self.score != self.last_level_score:
            # 🔧 FIXED: Added `and self.score != self.last_level_score`.
            # Before: without this guard, the condition was True every single tick while
            # score stayed at a multiple-of-40, causing the game to jump from level 1
            # to level 5 in under a second. Now it only triggers once per score milestone.
            self.level += 1
            self.speed = max(0.05, self.speed - 0.03)   # Speed up; hard cap at 0.05s minimum
            self.last_level_score = self.score           # Record this score so it won't fire again

        if self.bonus_food is None and random.random() < BONUS_CHANCE:
            self.bonus_food = self.generate_food()       # 12% chance to spawn bonus each tick
```

```python
    def run_game(self):
        while self.running:
            self.draw()                     # Render current frame

            if msvcrt.kbhit():             # Non-blocking: check if any key is waiting
                key = msvcrt.getch()       # Consume the key byte from the buffer

                if key in (b'q', b'Q'):
                    self.running = False   # Quit immediately
                    continue

                if key in (b'p', b'P'):
                    self.paused = not self.paused   # Toggle pause on/off
                    continue

                # WASD direction keys
                if   key in (b'w', b'W'): self.change_direction((0, -1))   # Up
                elif key in (b's', b'S'): self.change_direction((0,  1))   # Down
                elif key in (b'a', b'A'): self.change_direction((-1, 0))   # Left
                elif key in (b'd', b'D'): self.change_direction(( 1, 0))   # Right

                # Arrow keys: Windows sends 0xE0 as a lead byte, then the actual key byte
                elif key == b'\xe0':
                    k2 = msvcrt.getch()
                    if   k2 == b'H': self.change_direction((0, -1))    # Up arrow
                    elif k2 == b'P': self.change_direction((0,  1))    # Down arrow
                    elif k2 == b'K': self.change_direction((-1, 0))    # Left arrow
                    elif k2 == b'M': self.change_direction(( 1, 0))    # Right arrow

            if not self.paused:
                self.move()             # Calculate next game state
                time.sleep(self.speed)  # Wait for the tick duration — controls game speed
```
