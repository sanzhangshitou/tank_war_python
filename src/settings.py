"""Tank War - Game Settings"""

# Screen
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 640
FPS = 60

# Map
TILE_SIZE = 24
MAP_COLS = 26
MAP_ROWS = 26
MAP_WIDTH = MAP_COLS * TILE_SIZE   # 624
MAP_HEIGHT = MAP_ROWS * TILE_SIZE  # 624
MAP_OFFSET_X = 20
MAP_OFFSET_Y = 8

# Right side info panel
PANEL_X = MAP_OFFSET_X + MAP_WIDTH + 16
PANEL_WIDTH = SCREEN_WIDTH - PANEL_X - 10

# Map tile types
TILE_EMPTY = 0
TILE_BRICK = 1
TILE_STEEL = 2
TILE_TREE = 3
TILE_WATER = 4
TILE_BASE_BRICK = 5  # Brick surrounding the base (visually identical, but tagged)

# Colors (RGB)
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GRAY = (128, 128, 128)
COLOR_DARK_GRAY = (64, 64, 64)
COLOR_LIGHT_GRAY = (192, 192, 192)
COLOR_RED = (200, 50, 50)
COLOR_GREEN = (50, 180, 50)
COLOR_BLUE = (50, 100, 220)
COLOR_YELLOW = (220, 200, 30)
COLOR_ORANGE = (240, 150, 30)
COLOR_BROWN = (139, 90, 43)
COLOR_DARK_GREEN = (20, 80, 20)
COLOR_KHAKI = (160, 140, 80)
COLOR_WATER = (30, 80, 200)
COLOR_TREE_GREEN = (30, 120, 30)
COLOR_GOLD = (255, 215, 0)
COLOR_SILVER = (200, 200, 210)

# Tank colors
PLAYER_TANK_COLOR = (80, 200, 80)
PLAYER_TANK_DARK = (40, 140, 40)
ENEMY_TANK_COLOR = (200, 80, 80)
ENEMY_TANK_DARK = (140, 40, 40)
ENEMY_ARMOR_COLOR = (220, 180, 50)

# Tank settings
TANK_SIZE = TILE_SIZE * 2   # Tank occupies 2x2 tiles = 48px
TANK_SPEED = 2.0            # Player tank speed (pixels per frame)
ENEMY_SPEED_BASE = 1.2      # Enemy base speed
ENEMY_SPEED_FAST = 2.0      # Enemy fast speed
BULLET_SPEED = 4.0          # Bullet speed
BULLET_SIZE = 4             # Bullet radius

# Game settings
PLAYER_LIVES = 3
MAX_ENEMIES_ON_SCREEN = 4
TOTAL_ENEMIES_PER_LEVEL = 10
ENEMY_SPAWN_INTERVAL = 180  # Frames (3 seconds at 60fps)
POWERUP_SPAWN_INTERVAL = 600  # Frames (10 seconds)
POWERUP_DURATION = 600       # Power-up duration (10 seconds)

# Power-up types
POWERUP_HELMET = 1    # Helmet - temporary invincibility
POWERUP_CLOCK = 2     # Clock - freeze all enemies
POWERUP_SHOVEL = 3    # Shovel - reinforce base walls
POWERUP_STAR = 4      # Star - double bullet speed
POWERUP_GRENADE = 5   # Grenade - destroy all enemies
POWERUP_TANK = 6      # Tank - extra life
POWERUP_TIMER = 7     # Timer - slow all enemies

# Directions
UP = 0
RIGHT = 1
DOWN = 2
LEFT = 3

DIR_VECTORS = {
    UP: (0, -1),
    RIGHT: (1, 0),
    DOWN: (0, 1),
    LEFT: (-1, 0),
}

DIR_NAMES = {UP: "Up", RIGHT: "Right", DOWN: "Down", LEFT: "Left"}

# Enemy tank types
ENEMY_BASIC = 0     # Basic - standard speed
ENEMY_FAST = 1      # Fast - moves and shoots quickly
ENEMY_ARMOR = 2     # Armored - requires 2 hits
ENEMY_BIG = 3       # Big - slow but fast bullets

# Level configuration
ENEMY_COMPOSITION = {
    1: [(ENEMY_BASIC, 8), (ENEMY_FAST, 2)],
    2: [(ENEMY_BASIC, 6), (ENEMY_FAST, 2), (ENEMY_ARMOR, 2)],
    3: [(ENEMY_BASIC, 4), (ENEMY_FAST, 3), (ENEMY_ARMOR, 3)],
    4: [(ENEMY_BASIC, 3), (ENEMY_FAST, 3), (ENEMY_ARMOR, 3), (ENEMY_BIG, 1)],
    5: [(ENEMY_BASIC, 2), (ENEMY_FAST, 4), (ENEMY_ARMOR, 2), (ENEMY_BIG, 2)],
    6: [(ENEMY_BASIC, 1), (ENEMY_FAST, 3), (ENEMY_ARMOR, 3), (ENEMY_BIG, 3)],
}

# Spawn positions (map coordinates, not pixels)
ENEMY_SPAWN_POINTS = [(0, 0), (12, 0), (25, 0)]
PLAYER_SPAWN = (12, 22)
BASE_POSITION = (12, 25)

# Fonts
import pygame as _pygame

_CJK_FONT_CACHE = {}  # size -> Font object


def get_font(size):
    """Get a pygame font that supports CJK characters (cross-platform auto-detection)."""
    if size in _CJK_FONT_CACHE:
        return _CJK_FONT_CACHE[size]

    # Cross-platform CJK font names sorted by priority
    _CJK_FONT_NAMES = [
        # Windows
        "simhei", "microsoft yahei", "simsun", "kaiti", "fangsong",
        # macOS
        "pingfang sc", "stheiti", "heiti sc", "heiti tc",
        # Linux
        "wenquanyi micro hei", "wenquanyi zen hei",
        "noto sans cjk sc", "noto sans cjk",
        # Generic
        "arial unicode ms",
    ]

    font = None
    for name in _CJK_FONT_NAMES:
        try:
            font = _pygame.font.SysFont(name, size)
            # Render Chinese and English test characters; compare widths to verify CJK support
            ch_test = font.render("中", True, (255, 255, 255))   # "中"
            en_test = font.render("A", True, (255, 255, 255))
            ch_w = ch_test.get_width()
            en_w = en_test.get_width()
            # Chinese character width should be noticeably wider than English (at least 1.5x)
            if ch_w > 0 and en_w > 0 and ch_w >= en_w * 1.5:
                _CJK_FONT_CACHE[size] = font
                return font
        except Exception:
            continue

    # Fallback: use pygame default font (won't render CJK, will show boxes)
    font = _pygame.font.Font(None, size)
    _CJK_FONT_CACHE[size] = font
    return font
