# config.py
WIDTH_BASE = 32
HEIGHT_BASE = 16
BORDER = '█'

THEMES = {
    "Neon":  {"snake_head": "◉", "snake_body": "■", "food": "●", "color": "\033[92m"},
    "Retro": {"snake_head": "@", "snake_body": "O", "food": "*", "color": "\033[93m"},
    "Space": {"snake_head": "◄", "snake_body": "·", "food": "✦", "color": "\033[96m"}
}

DIFFICULTIES = {
    "Easy": {"speed": 0.18, "width": 32, "height": 16},
    "Medium": {"speed": 0.12, "width": 32, "height": 16},
    "Hard": {"speed": 0.08, "width": 40, "height": 20}
}

LIVES_DEFAULT = 3
BONUS_CHANCE = 0.12
OBSTACLES_COUNT = 3