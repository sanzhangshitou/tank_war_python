"""Tank War - Sprite Classes

Includes: TileMap, Tank (base), PlayerTank, EnemyTank, Bullet, Base, PowerUp, Explosion
"""

import math
import random
import pygame
from src.settings import *


# ── Tile Map ───────────────────────────────────────────────

class TileMap:
    """Manages the grid-based tile map."""

    def __init__(self, level_data):
        self.data = [row[:] for row in level_data]
        self.original = [row[:] for row in level_data]
        self.rows = MAP_ROWS
        self.cols = MAP_COLS

    def get_tile(self, col, row):
        """Return the tile type at the given grid coordinate."""
        if 0 <= col < self.cols and 0 <= row < self.rows:
            return self.data[row][col]
        return -1  # out of bounds

    def set_tile(self, col, row, tile_type):
        """Set the tile type at the given grid coordinate."""
        if 0 <= col < self.cols and 0 <= row < self.rows:
            self.data[row][col] = tile_type

    def is_solid(self, col, row):
        """Check if the tile blocks tank movement (brick, steel, water)."""
        tile = self.get_tile(col, row)
        return tile in (TILE_BRICK, TILE_STEEL, TILE_WATER)

    def is_wall(self, col, row):
        """Check if the tile is a wall (brick or steel)."""
        tile = self.get_tile(col, row)
        return tile in (TILE_BRICK, TILE_STEEL)

    def is_destructible(self, col, row):
        """Check if the tile can be destroyed by bullets (brick only)."""
        return self.get_tile(col, row) == TILE_BRICK

    def destroy_tile(self, col, row):
        """Destroy a brick tile at the given position. Returns True if destroyed."""
        if self.is_destructible(col, row):
            self.data[row][col] = TILE_EMPTY
            return True
        return False

    def reinforce_base_walls(self):
        """Replace base-surrounding bricks with steel (shovel power-up effect)."""
        base_col, base_row = BASE_POSITION
        surround = [
            (base_col - 1, base_row - 1), (base_col, base_row - 1),
            (base_col + 1, base_row - 1), (base_col - 1, base_row),
            (base_col + 1, base_row),
        ]
        for c, r in surround:
            if self.get_tile(c, r) == TILE_BRICK:
                self.data[r][c] = TILE_STEEL

    def restore_base_walls(self):
        """Restore base-surrounding steel back to brick."""
        base_col, base_row = BASE_POSITION
        surround = [
            (base_col - 1, base_row - 1), (base_col, base_row - 1),
            (base_col + 1, base_row - 1), (base_col - 1, base_row),
            (base_col + 1, base_row),
        ]
        for c, r in surround:
            if self.data[r][c] == TILE_STEEL:
                self.data[r][c] = TILE_BRICK

    def draw(self, screen):
        """Draw the entire map."""
        for row in range(self.rows):
            for col in range(self.cols):
                tile = self.data[row][col]
                x = MAP_OFFSET_X + col * TILE_SIZE
                y = MAP_OFFSET_Y + row * TILE_SIZE

                if tile == TILE_BRICK:
                    self._draw_brick(screen, x, y)
                elif tile == TILE_STEEL:
                    self._draw_steel(screen, x, y)
                elif tile == TILE_TREE:
                    self._draw_tree(screen, x, y)
                elif tile == TILE_WATER:
                    self._draw_water(screen, x, y)

    def _draw_brick(self, screen, x, y):
        rect = (x, y, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(screen, COLOR_BROWN, rect)
        pygame.draw.rect(screen, (160, 110, 50), rect, 1)
        half = TILE_SIZE // 2
        pygame.draw.line(screen, (120, 70, 20), (x, y + half), (x + TILE_SIZE, y + half), 1)
        pygame.draw.line(screen, (120, 70, 20), (x + half, y), (x + half, y + half), 1)

    def _draw_steel(self, screen, x, y):
        rect = (x, y, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(screen, COLOR_SILVER, rect)
        pygame.draw.rect(screen, COLOR_GRAY, rect, 1)
        for i in range(2):
            ly = y + 6 + i * 8
            pygame.draw.line(screen, COLOR_DARK_GRAY, (x + 2, ly), (x + TILE_SIZE - 2, ly), 1)

    def _draw_tree(self, screen, x, y):
        cx, cy = x + TILE_SIZE // 2, y + TILE_SIZE // 2
        # Trunk
        pygame.draw.rect(screen, COLOR_BROWN,
                         (cx - 3, cy - 2, 6, TILE_SIZE // 2 + 2))
        # Canopy
        pygame.draw.circle(screen, COLOR_TREE_GREEN, (cx, cy - 4), TILE_SIZE // 2 - 1)
        pygame.draw.circle(screen, (20, 90, 20), (cx, cy - 4), TILE_SIZE // 2 - 3, 1)

    def _draw_water(self, screen, x, y):
        rect = (x, y, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(screen, COLOR_WATER, rect)
        for i in range(3):
            wx = x + 4 + i * 6
            wy = y + 8 + (i % 2) * 6
            pygame.draw.arc(screen, (100, 180, 240), (wx, wy, 8, 5), 0, math.pi, 1)


# ── Tank Base Class ────────────────────────────────────────

class Tank(pygame.sprite.Sprite):
    """Base tank class with shared movement, shooting, and rendering."""

    def __init__(self, x, y, direction, color, dark_color):
        super().__init__()
        self.x = float(x)
        self.y = float(y)
        self.direction = direction  # UP, RIGHT, DOWN, LEFT
        self.speed = TANK_SPEED
        self.color = color
        self.dark_color = dark_color
        self.alive: bool = True
        self.bullet_cooldown = 0
        self.bullet_cooldown_max = 30  # 0.5 seconds

        # Power-up effects
        self.helmet_timer = 0  # Invincibility frames remaining
        self.star_timer = 0    # Double bullet speed frames remaining

        self._create_image()

    def _create_image(self):
        """Build the tank image from geometric shapes."""
        self.image = pygame.Surface((TANK_SIZE, TANK_SIZE), pygame.SRCALPHA)
        self.image.fill((0, 0, 0, 0))
        half = TANK_SIZE // 2

        # Body
        body_rect = (4, 4, TANK_SIZE - 8, TANK_SIZE - 8)
        pygame.draw.rect(self.image, self.color, body_rect, border_radius=3)
        pygame.draw.rect(self.image, self.dark_color, body_rect, 2, border_radius=3)

        # Turret
        pygame.draw.circle(self.image, self.dark_color, (half, half), half - 8)
        pygame.draw.circle(self.image, self.color, (half, half), half - 10)

        # Barrel (pointing up, rotated during rendering)
        pygame.draw.rect(self.image, self.dark_color, (half - 3, 0, 6, half - 2))

        # Tread decorations
        pygame.draw.rect(self.image, self.dark_color, (2, 6, 4, TANK_SIZE - 12))
        pygame.draw.rect(self.image, self.dark_color, (TANK_SIZE - 6, 6, 4, TANK_SIZE - 12))

        self.orig_image = self.image.copy()
        self._rotate_image()

    def _rotate_image(self):
        """Rotate the tank image to match its current direction."""
        angles = {UP: 0, RIGHT: 270, DOWN: 180, LEFT: 90}
        self.image = pygame.transform.rotate(self.orig_image, angles[self.direction])
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def set_direction(self, direction):
        """Set the facing direction and re-rotate the sprite."""
        if self.direction != direction:
            self.direction = direction
            self._rotate_image()

    def get_tile_pos(self):
        """Return the map grid coordinate of the tank center."""
        col = int((self.x - MAP_OFFSET_X) / TILE_SIZE)
        row = int((self.y - MAP_OFFSET_Y) / TILE_SIZE)
        return col, row

    def can_move_to(self, dx, dy, tile_map, other_tanks):
        """Check whether the tank can move by (dx, dy) without collision."""
        new_x = self.x + dx
        new_y = self.y + dy
        new_rect = self.rect.copy()
        new_rect.center = (round(new_x), round(new_y))

        # Map boundary
        if (new_rect.left < MAP_OFFSET_X
                or new_rect.right > MAP_OFFSET_X + MAP_WIDTH
                or new_rect.top < MAP_OFFSET_Y
                or new_rect.bottom > MAP_OFFSET_Y + MAP_HEIGHT):
            return False

        # Edge-based tile collision
        corners = []
        if dx < 0:  # moving left
            corners += [(new_rect.left, new_rect.top),
                        (new_rect.left, new_rect.bottom - 1)]
        elif dx > 0:  # moving right
            corners += [(new_rect.right - 1, new_rect.top),
                        (new_rect.right - 1, new_rect.bottom - 1)]
        if dy < 0:  # moving up
            corners += [(new_rect.left, new_rect.top),
                        (new_rect.right - 1, new_rect.top)]
        elif dy > 0:  # moving down
            corners += [(new_rect.left, new_rect.bottom - 1),
                        (new_rect.right - 1, new_rect.bottom - 1)]

        for px, py in corners:
            col = int((px - MAP_OFFSET_X) / TILE_SIZE)
            row = int((py - MAP_OFFSET_Y) / TILE_SIZE)
            if tile_map.is_solid(col, row):
                return False

        # Other tanks
        for tank in other_tanks:
            if tank is not self and tank.alive and new_rect.colliderect(tank.rect):
                return False

        return True

    def move(self, tile_map, other_tanks):
        """Attempt to move in the current direction. Returns True if moved."""
        vx, vy = DIR_VECTORS[self.direction]
        dx = vx * self.speed
        dy = vy * self.speed

        if self.can_move_to(dx, dy, tile_map, other_tanks):
            self.x += dx
            self.y += dy
            self.rect.center = (round(self.x), round(self.y))
            return True
        return False

    def shoot(self):
        """Fire a bullet from the barrel tip. Returns a Bullet or None."""
        if self.bullet_cooldown > 0:
            return None
        self.bullet_cooldown = self.bullet_cooldown_max
        vx, vy = DIR_VECTORS[self.direction]
        bullet_x = self.x + vx * TANK_SIZE // 2
        bullet_y = self.y + vy * TANK_SIZE // 2
        bullet_speed = BULLET_SPEED
        if self.star_timer > 0:
            bullet_speed *= 2
        return Bullet(bullet_x, bullet_y, self.direction, bullet_speed, self)

    def update(self, tile_map, other_tanks):
        """Per-frame update. Override in subclasses."""
        if self.bullet_cooldown > 0:
            self.bullet_cooldown -= 1
        if self.helmet_timer > 0:
            self.helmet_timer -= 1
        if self.star_timer > 0:
            self.star_timer -= 1

    def hit(self):
        """Handle being hit by a bullet. Returns True if destroyed."""
        if self.helmet_timer > 0:
            return False
        self.alive = False
        return True

    def draw(self, screen):
        """Draw the tank, with invincibility blink effect."""
        if self.alive:
            if self.helmet_timer > 0 and (self.helmet_timer // 4) % 2 == 0:
                return
            screen.blit(self.image, self.rect)


# ── Player Tank ────────────────────────────────────────────

class PlayerTank(Tank):
    """Player-controlled tank."""

    def __init__(self, x, y):
        super().__init__(x, y, UP, PLAYER_TANK_COLOR, PLAYER_TANK_DARK)
        self.speed = TANK_SPEED
        self.lives = PLAYER_LIVES

    def update(self, tile_map, other_tanks):
        super().update(tile_map, other_tanks)

    def spawn(self, tile_map):
        """Respawn at the starting position."""
        col, row = PLAYER_SPAWN
        self.x = MAP_OFFSET_X + col * TILE_SIZE + TILE_SIZE
        self.y = MAP_OFFSET_Y + row * TILE_SIZE + TILE_SIZE
        self.direction = UP
        self.alive = True
        self.bullet_cooldown = 0
        self.helmet_timer = 60  # 1 second of invincibility after respawn
        self.star_timer = 0
        self._create_image()
        self.rect.center = (round(self.x), round(self.y))


# ── Enemy Tank ─────────────────────────────────────────────

class EnemyTank(Tank):
    """AI-controlled enemy tank."""

    def __init__(self, x, y, enemy_type=ENEMY_BASIC):
        colors = {
            ENEMY_BASIC: (ENEMY_TANK_COLOR, ENEMY_TANK_DARK),
            ENEMY_FAST: ((230, 120, 100), (160, 60, 40)),
            ENEMY_ARMOR: (ENEMY_ARMOR_COLOR, (180, 140, 30)),
            ENEMY_BIG: ((180, 80, 180), (120, 40, 120)),
        }
        color, dark = colors.get(enemy_type, (ENEMY_TANK_COLOR, ENEMY_TANK_DARK))
        super().__init__(x, y, DOWN, color, dark)

        self.enemy_type = enemy_type
        self.hp = 2 if enemy_type == ENEMY_ARMOR else 1
        self.stuck_timer = 0
        self._frozen: bool = False

        if enemy_type == ENEMY_FAST:
            self.speed = ENEMY_SPEED_FAST
            self.bullet_cooldown_max = 25
        elif enemy_type == ENEMY_BIG:
            self.speed = 0.8
            self.bullet_cooldown_max = 40
        else:
            self.speed = ENEMY_SPEED_BASE
            self.bullet_cooldown_max = 40

        self._ai_change_direction()

    def _ai_change_direction(self):
        """Pick a random direction."""
        self.direction = random.randint(0, 3)
        self._rotate_image()

    def update(self, tile_map, other_tanks):
        """AI behavior update."""
        super().update(tile_map, other_tanks)
        if not self.alive:
            return

        if self._frozen:
            return

        # Change direction at random intervals or when stuck
        self.stuck_timer += 1
        if self.stuck_timer > random.randint(30, 90):
            self.stuck_timer = 0
            if random.random() < 0.3:
                self._ai_change_direction()

        # Try to move; pick a new direction if blocked
        if not self.move(tile_map, other_tanks):
            self._ai_change_direction()
            self.stuck_timer = 0

        # Randomly shoot
        if random.random() < 0.02:
            return self.shoot()
        return None

    def hit(self):
        """Handle being hit. Armored enemies take 2 hits."""
        if self.helmet_timer > 0:
            return False
        self.hp -= 1
        if self.hp <= 0:
            self.alive = False
            return True
        return False


# ── Bullet ─────────────────────────────────────────────────

class Bullet(pygame.sprite.Sprite):
    """A bullet projectile."""

    def __init__(self, x, y, direction, speed, owner):
        super().__init__()
        self.x = float(x)
        self.y = float(y)
        self.direction = direction
        self.speed = speed
        self.owner = owner  # The Tank that fired this bullet
        self.alive: bool = True

        self.image = pygame.Surface((BULLET_SIZE * 2 + 2, BULLET_SIZE * 2 + 2),
                                    pygame.SRCALPHA)
        self.image.fill((0, 0, 0, 0))
        cx = BULLET_SIZE + 1
        pygame.draw.circle(self.image, COLOR_YELLOW, (cx, cx), BULLET_SIZE)
        pygame.draw.circle(self.image, COLOR_WHITE, (cx, cx), BULLET_SIZE - 1)
        self.rect = self.image.get_rect(center=(x, y))

    def update(self, tile_map):
        """Move the bullet and handle wall collisions."""
        vx, vy = DIR_VECTORS[self.direction]
        self.x += vx * self.speed
        self.y += vy * self.speed
        self.rect.center = (round(self.x), round(self.y))

        # Boundary check
        if (self.x < MAP_OFFSET_X or self.x > MAP_OFFSET_X + MAP_WIDTH
                or self.y < MAP_OFFSET_Y or self.y > MAP_OFFSET_Y + MAP_HEIGHT):
            self.alive = False
            return

        # Wall collision
        col = int((self.x - MAP_OFFSET_X) / TILE_SIZE)
        row = int((self.y - MAP_OFFSET_Y) / TILE_SIZE)
        tile = tile_map.get_tile(col, row)

        if tile == TILE_BRICK:
            tile_map.destroy_tile(col, row)
            self.alive = False
        elif tile == TILE_STEEL:
            self.alive = False


# ── Base ───────────────────────────────────────────────────

class Base(pygame.sprite.Sprite):
    """The player's base that must be protected."""

    def __init__(self):
        super().__init__()
        col, row = BASE_POSITION
        self.col = col
        self.row = row
        self.x = MAP_OFFSET_X + col * TILE_SIZE + TILE_SIZE
        self.y = MAP_OFFSET_Y + row * TILE_SIZE + TILE_SIZE
        self.alive: bool = True

        self.base_size = TILE_SIZE * 2
        self.image = pygame.Surface((self.base_size, self.base_size), pygame.SRCALPHA)
        self.image.fill((0, 0, 0, 0))

        # Diamond shape
        points = [
            (self.base_size // 2, 4),
            (self.base_size - 4, self.base_size // 2),
            (self.base_size // 2, self.base_size - 4),
            (4, self.base_size // 2),
        ]
        pygame.draw.polygon(self.image, COLOR_GOLD, points)
        pygame.draw.polygon(self.image, (200, 160, 0), points, 2)

        # Inner emblem
        inner_size = self.base_size // 3
        pygame.draw.rect(self.image, COLOR_BLACK,
                         (self.base_size // 2 - inner_size // 2,
                          self.base_size // 2 - inner_size // 2,
                          inner_size, inner_size))

        self.rect = self.image.get_rect(center=(self.x, self.y))

    def hit(self):
        """Mark the base as destroyed."""
        self.alive = False

    def draw(self, screen):
        """Draw the base."""
        if self.alive:
            screen.blit(self.image, self.rect)


# ── Power-Up ───────────────────────────────────────────────

class PowerUp(pygame.sprite.Sprite):
    """A collectible power-up item."""

    POWERUP_NAMES = {
        POWERUP_HELMET: "Helmet",
        POWERUP_CLOCK: "Clock",
        POWERUP_SHOVEL: "Shovel",
        POWERUP_STAR: "Star",
        POWERUP_GRENADE: "Grenade",
        POWERUP_TANK: "Tank",
        POWERUP_TIMER: "Timer",
    }

    POWERUP_COLORS = {
        POWERUP_HELMET: (100, 200, 255),
        POWERUP_CLOCK: (255, 255, 100),
        POWERUP_SHOVEL: (200, 150, 80),
        POWERUP_STAR: (255, 200, 50),
        POWERUP_GRENADE: (255, 100, 100),
        POWERUP_TANK: (100, 255, 100),
        POWERUP_TIMER: (200, 100, 255),
    }

    def __init__(self, col, row):
        super().__init__()
        self.col = col
        self.row = row
        self.x = MAP_OFFSET_X + col * TILE_SIZE + TILE_SIZE // 2
        self.y = MAP_OFFSET_Y + row * TILE_SIZE + TILE_SIZE // 2
        self.powerup_type = random.randint(1, 7)
        self.alive: bool = True
        self.timer = 0

        size = TILE_SIZE
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.image.fill((0, 0, 0, 0))
        color = self.POWERUP_COLORS.get(self.powerup_type, COLOR_WHITE)

        # Hexagonal icon
        cx, cy = size // 2, size // 2
        r = size // 2 - 2
        points = []
        for i in range(6):
            angle = math.radians(i * 60 - 30)
            points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        pygame.draw.polygon(self.image, color, points)
        pygame.draw.polygon(self.image, COLOR_WHITE, points, 1)

        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self):
        """Blink animation for the power-up."""
        self.timer += 1
        if self.timer % 60 < 30:
            self.image.set_alpha(255)
        else:
            self.image.set_alpha(128)


# ── Explosion ──────────────────────────────────────────────

class Explosion(pygame.sprite.Sprite):
    """Explosion animation effect."""

    def __init__(self, x, y, big=False):
        super().__init__()
        self.x = x
        self.y = y
        self.frame = 0
        self.max_frames = 15 if big else 10
        self.alive: bool = True
        self.big = big

        size = TILE_SIZE if big else TILE_SIZE // 2
        self.image = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        self.image.fill((0, 0, 0, 0))
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        """Advance the explosion animation by one frame."""
        self.frame += 1
        if self.frame >= self.max_frames:
            self.alive = False
            return

        self.image.fill((0, 0, 0, 0))
        center = self.image.get_width() // 2
        radius = int(self.frame * 3)
        alpha = max(0, 255 - self.frame * 20)

        color_outer = (255, 200, 50, alpha)
        pygame.draw.circle(self.image, color_outer, (center, center), radius)
        if radius > 3:
            color_inner = (255, 255, 200, min(255, alpha + 50))
            pygame.draw.circle(self.image, color_inner, (center, center), radius - 2)
