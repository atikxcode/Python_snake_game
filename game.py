# game.py - Made by Astaroth
import random
import time
import msvcrt
import shutil
from config import BORDER, THEMES, DIFFICULTIES, LIVES_DEFAULT, BONUS_CHANCE, OBSTACLES_COUNT
from utils import clear_screen, game_clear, play_eat_sound, YELLOW, RESET, PURPLE

class SnakeGame:
    def __init__(self, difficulty="Medium", theme="Neon", wrap_around=False, sound_on=True):
        d = DIFFICULTIES[difficulty]
        self.speed = d["speed"]
        self.theme = THEMES[theme]
        self.wrap_around = wrap_around
        self.sound_on = sound_on

        # Detect the real terminal size so the board fills the full window.
        # get_terminal_size falls back to (80, 24) if detection fails.
        cols, rows = shutil.get_terminal_size(fallback=(80, 24))
        # HEIGHT: subtract 5 rows for HUD line, blank line after HUD,
        #         blank line before footer, controls footer, and 1 safety row.
        # WIDTH: use the full terminal column count.
        self.WIDTH  = max(cols, 40)      # never narrower than 40
        self.HEIGHT = max(rows - 5, 16)  # never shorter than 16

        self.lives = LIVES_DEFAULT
        self.level = 1
        self.score = 0
        self.last_level_score = 0
        self.obstacles = self.generate_obstacles()
        self.reset_game()

    def generate_obstacles(self):
        obs = []
        # The snake always starts at the center. We must keep a safe zone
        # around it — otherwise an obstacle at (WIDTH//2, HEIGHT//2) causes
        # an instant-death loop on every spawn (including respawns after losing a life).
        cx, cy = self.WIDTH // 2, self.HEIGHT // 2
        for _ in range(OBSTACLES_COUNT):
            while True:
                o = (random.randint(5, self.WIDTH-6), random.randint(4, self.HEIGHT-5))
                too_close = abs(o[0] - cx) < 8 and abs(o[1] - cy) < 5
                if o not in obs and not too_close:
                    obs.append(o)
                    break
        return obs

    def reset_game(self):
        self.snake = [(self.WIDTH // 2, self.HEIGHT // 2)]
        self.direction = (1, 0)
        self.food = self.generate_food()
        self.bonus_food = None
        self.running = True
        self.paused = False

    def generate_food(self):
        while True:
            f = (random.randint(2, self.WIDTH-3), random.randint(2, self.HEIGHT-3))
            if f not in self.snake and f not in self.obstacles:
                return f

    def draw(self):
        game_clear()  # Move cursor to home and overwrite — no scroll, no flicker
        print(f"{YELLOW}Level: {self.level} | Score: {self.score} | Lives: {self.lives} | Speed: {round(1/self.speed,1)}{RESET}\n")
        for y in range(self.HEIGHT):
            line = ''
            for x in range(self.WIDTH):
                pos = (x, y)
                if pos in self.snake:
                    ch = self.theme["snake_head"] if pos == self.snake[0] else self.theme["snake_body"]
                    line += self.theme["color"] + ch + RESET
                elif pos == self.food:
                    line += self.theme["color"] + self.theme["food"] + RESET
                elif self.bonus_food and pos == self.bonus_food:
                    line += PURPLE + '♦' + RESET
                elif pos in self.obstacles:
                    line += '\033[90mX' + RESET
                elif x == 0 or x == self.WIDTH-1 or y == 0 or y == self.HEIGHT-1:
                    line += BORDER
                else:
                    line += ' '
            print(line)
        print("\nWASD/Arrows • P = Pause • Q = Quit")

    def change_direction(self, new_dir):
        opposites = {(1,0):(-1,0), (-1,0):(1,0), (0,1):(0,-1), (0,-1):(0,1)}
        if new_dir != opposites.get(self.direction):
            self.direction = new_dir

    def handle_collision(self):
        self.lives -= 1
        if self.lives > 0:
            self.snake = [(self.WIDTH // 2, self.HEIGHT // 2)]
            self.direction = (1, 0)
            self.food = self.generate_food()
            self.bonus_food = None
            time.sleep(0.8)
        else:
            self.running = False

    def move(self):
        hx, hy = self.snake[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)

        if self.wrap_around:
            new_head = ((new_head[0]-1) % (self.WIDTH-2) + 1, (new_head[1]-1) % (self.HEIGHT-2) + 1)
        else:
            if new_head[0] <= 0 or new_head[0] >= self.WIDTH-1 or new_head[1] <= 0 or new_head[1] >= self.HEIGHT-1:
                self.handle_collision()
                return

        if new_head in self.snake or new_head in self.obstacles:
            self.handle_collision()
            return

        self.snake.insert(0, new_head)
        ate = False

        if new_head == self.food:
            self.score += 10
            ate = True
            self.food = self.generate_food()
        elif self.bonus_food and new_head == self.bonus_food:
            self.score += 50
            ate = True
            self.bonus_food = None

        if ate and self.sound_on:
            play_eat_sound()

        if not ate:
            self.snake.pop()

        # Level up & bonus food
        if self.score % 40 == 0 and self.score > 0 and self.level < 5 and self.score != self.last_level_score:
            self.level += 1
            self.speed = max(0.05, self.speed - 0.03)
            self.last_level_score = self.score
        if self.bonus_food is None and random.random() < BONUS_CHANCE:
            self.bonus_food = self.generate_food()

    def run_game(self):
        self.draw()  # Draw the initial frame once before the loop starts
        while self.running:
            if msvcrt.kbhit():
                key = msvcrt.getch()

                if key in (b'q', b'Q'):
                    self.running = False
                    continue

                if key in (b'p', b'P'):
                    self.paused = not self.paused
                    self.draw()  # Redraw once to reflect the pause/unpause state
                    continue

                # WASD
                if   key in (b'w', b'W'): self.change_direction((0, -1))
                elif key in (b's', b'S'): self.change_direction((0,  1))
                elif key in (b'a', b'A'): self.change_direction((-1, 0))
                elif key in (b'd', b'D'): self.change_direction(( 1, 0))
                # Arrow keys — Windows CMD sends \xe0 as the lead byte,
                # but VS Code's terminal (ConPTY) sends \x00 instead.
                # We handle BOTH so arrows work in any terminal.
                # Without this, \x00 was ignored and the second byte (e.g. b'P'
                # for Down arrow) leaked into the next loop iteration and matched
                # the Pause key (b'P'), causing Down arrow to toggle pause.
                elif key in (b'\xe0', b'\x00'):
                    k2 = msvcrt.getch()         # consume the second byte immediately
                    if   k2 == b'H': self.change_direction((0, -1))   # Up
                    elif k2 == b'P': self.change_direction((0,  1))   # Down
                    elif k2 == b'K': self.change_direction((-1, 0))   # Left
                    elif k2 == b'M': self.change_direction(( 1, 0))   # Right

            if not self.paused:
                self.move()
                self.draw()         # Only redraw after the game state has actually changed
                time.sleep(self.speed)
            else:
                time.sleep(0.05)    # When paused: sleep briefly to stop the CPU spin
                                    # that caused the screen to flash thousands of times/sec