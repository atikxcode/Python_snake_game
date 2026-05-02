
import os

YELLOW = '\033[93m'
CYAN   = '\033[96m'
RED    = '\033[91m'
PURPLE = '\033[95m'
RESET  = '\033[0m'

def clear_screen():
    """Full wipe — used for menu screens and transitions.
    \033[2J clears the entire screen, \033[H moves cursor to top-left."""
    print('\033[2J\033[H', end='', flush=True)

def game_clear():
    """Fast in-game frame reset — only moves cursor back to top-left.
    Since draw() always writes the same fixed number of lines every frame,
    moving to home and overwriting is enough.
    No clear = no scroll = no flicker in VS Code terminal."""
    print('\033[H', end='', flush=True)

def play_eat_sound():
    print("♪", end='', flush=True)