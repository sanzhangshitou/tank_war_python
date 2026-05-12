"""Tank War - Game Loop

Manages all game logic: map, player, enemies, bullets, power-ups, collision, win/lose.
"""

import random
import pygame
from typing import Optional
from src.settings import *
from src.sprites import TileMap, PlayerTank, EnemyTank, Bullet, Base, PowerUp, Explosion
from src.levels import get_level_data, get_level_name, get_level_description
from src.menu import PauseScreen


class Game:
    """Main game class managing the gameplay loop."""

    def __init__(self, screen, level_num):
        self.screen = screen
        self.level_num = level_num
        self.clock = pygame.time.Clock()
        self.running = True
        self.result: Optional[str] = None  # "victory", "defeat", "quit"

        # Score
        self.score = 0
        self.kill_count = 0

        # Init map
        level_data = get_level_data(level_num)
        self.tile_map: TileMap = TileMap(level_data)

        # Sprites
        self.player: Optional[PlayerTank] = None
        self.enemies: list[EnemyTank] = []
        self.bullets: list[Bullet] = []
        self.powerups: list[PowerUp] = []
        self.explosions: list[Explosion] = []
        self.base: Optional[Base] = None

        # Enemy spawn queue
        self.enemy_queue = []
        self._build_enemy_queue()
        self.enemies_spawned = 0
        self.enemies_killed = 0
        self.total_enemies = len(self.enemy_queue)
        self.spawn_timer = 0

        # Power-up timer
        self.powerup_timer = 0

        # Power-up effects
        self.clock_frozen = False
        self.shovel_active = False
        self.shovel_timer = 0
        self.enemy_slow_timer = 0

        # Fonts
        self.font_medium = get_font(36)
        self.font_small = get_font(24)
        self.font_tiny = get_font(18)

        # Initialize game objects
        self._init_objects()

    def _build_enemy_queue(self):
        """Build the enemy spawn queue based on level configuration."""
        composition = ENEMY_COMPOSITION.get(self.level_num, [(ENEMY_BASIC, 10)])
        for enemy_type, count in composition:
            for _ in range(count):
                self.enemy_queue.append(enemy_type)
        random.shuffle(self.enemy_queue)

    def _init_objects(self):
        """Initialize player and base."""
        col, row = PLAYER_SPAWN
        px = MAP_OFFSET_X + col * TILE_SIZE + TILE_SIZE
        py = MAP_OFFSET_Y + row * TILE_SIZE + TILE_SIZE
        self.player = PlayerTank(px, py)

        self.base = Base()

    def _spawn_enemy(self):
        """Spawn one enemy tank from the queue."""
        if (
            not self.enemy_queue
            or len([e for e in self.enemies if e.alive]) >= MAX_ENEMIES_ON_SCREEN
        ):
            return None

        enemy_type = self.enemy_queue.pop(0)
        spawn_point = random.choice(ENEMY_SPAWN_POINTS)
        col, row = spawn_point
        ex = MAP_OFFSET_X + col * TILE_SIZE + TILE_SIZE
        ey = MAP_OFFSET_Y + row * TILE_SIZE + TILE_SIZE

        # Check spawn position availability
        rect_check = pygame.Rect(
            ex - TANK_SIZE // 2, ey - TANK_SIZE // 2, TANK_SIZE, TANK_SIZE
        )
        for enemy in self.enemies:
            if enemy.alive and enemy.rect.colliderect(rect_check):
                self.enemy_queue.insert(0, enemy_type)
                return None

        enemy = EnemyTank(ex, ey, enemy_type)
        self.enemies.append(enemy)
        self.enemies_spawned += 1
        return enemy

    def _spawn_powerup(self):
        """Randomly spawn a power-up on an empty tile."""
        attempts = 0
        while attempts < 50:
            col = random.randint(1, MAP_COLS - 2)
            row = random.randint(2, MAP_ROWS - 3)  # Avoid top and bottom edges
            if self.tile_map.get_tile(col, row) == TILE_EMPTY:
                px = MAP_OFFSET_X + col * TILE_SIZE + TILE_SIZE // 2
                py = MAP_OFFSET_Y + row * TILE_SIZE + TILE_SIZE // 2
                rect_check = pygame.Rect(
                    px - TILE_SIZE // 2, py - TILE_SIZE // 2, TILE_SIZE, TILE_SIZE
                )
                if not any(
                    p.rect.colliderect(rect_check) for p in self.powerups if p.alive
                ):
                    powerup = PowerUp(col, row)
                    self.powerups.append(powerup)
                    return powerup
            attempts += 1
        return None

    def _handle_player_input(self):
        """Handle keyboard input for the player tank."""
        player = self.player
        assert player is not None
        keys = pygame.key.get_pressed()

        direction: Optional[int] = None
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            direction = UP
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction = DOWN
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction = LEFT
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction = RIGHT

        if direction is not None:
            player.set_direction(direction)
            player.move(self.tile_map, self.enemies)

        if keys[pygame.K_SPACE] or keys[pygame.K_j]:
            bullet = player.shoot()
            if bullet:
                self.bullets.append(bullet)

    def _check_collisions(self):
        """Detect and resolve all collisions."""
        player = self.player
        base = self.base
        assert player is not None
        assert base is not None

        bullets_to_remove = []
        enemies_to_remove = []

        # Bullets vs enemies (player bullets only)
        for bullet in self.bullets:
            if not bullet.alive:
                bullets_to_remove.append(bullet)
                continue
            if isinstance(bullet.owner, PlayerTank):
                for enemy in self.enemies:
                    if enemy.alive and bullet.rect.colliderect(enemy.rect):
                        if enemy.hit():
                            self.explosions.append(
                                Explosion(enemy.x, enemy.y, big=True)
                            )
                            self.kill_count += 1
                            self.enemies_killed += 1
                            scores = {
                                ENEMY_BASIC: 100,
                                ENEMY_FAST: 200,
                                ENEMY_ARMOR: 300,
                                ENEMY_BIG: 400,
                            }
                            self.score += scores.get(enemy.enemy_type, 100)
                        bullet.alive = False
                        bullets_to_remove.append(bullet)
                        break

        # Bullets vs player
        for bullet in self.bullets:
            if not bullet.alive:
                continue
            if isinstance(bullet.owner, EnemyTank) and player.alive:
                if bullet.rect.colliderect(player.rect):
                    if player.hit():
                        player.alive = False
                        self.explosions.append(
                            Explosion(player.x, player.y, big=True)
                        )
                    bullet.alive = False
                    bullets_to_remove.append(bullet)

        # Bullets vs base
        for bullet in self.bullets:
            if not bullet.alive:
                continue
            if base.alive and bullet.rect.colliderect(base.rect):
                base.hit()
                self.explosions.append(Explosion(base.x, base.y, big=True))
                bullet.alive = False
                bullets_to_remove.append(bullet)

        # Clean up
        for b in bullets_to_remove:
            if b in self.bullets:
                self.bullets.remove(b)
        for e in self.enemies:
            if not e.alive:
                enemies_to_remove.append(e)
        for e in enemies_to_remove:
            if e in self.enemies:
                self.enemies.remove(e)

        # Player vs power-ups
        if player.alive:
            for powerup in self.powerups:
                if powerup.alive and player.rect.colliderect(powerup.rect):
                    self._apply_powerup(powerup)
                    powerup.alive = False

        self.powerups = [p for p in self.powerups if p.alive]

        # Player vs enemy tank collision (both die)
        if player.alive:
            for enemy in self.enemies:
                if enemy.alive and player.rect.colliderect(enemy.rect):
                    player.alive = False
                    enemy.alive = False
                    self.explosions.append(
                        Explosion(player.x, player.y, big=True)
                    )
                    self.explosions.append(Explosion(enemy.x, enemy.y, big=True))
                    break

    def _apply_powerup(self, powerup):
        """Apply the effect of a collected power-up."""
        player = self.player
        assert player is not None
        ptype = powerup.powerup_type

        if ptype == POWERUP_HELMET:
            player.helmet_timer = POWERUP_DURATION

        elif ptype == POWERUP_CLOCK:
            self.clock_frozen = True
            for enemy in self.enemies:
                enemy._frozen = True

        elif ptype == POWERUP_SHOVEL:
            if not self.shovel_active:
                self.tile_map.reinforce_base_walls()
                self.shovel_active = True
                self.shovel_timer = POWERUP_DURATION

        elif ptype == POWERUP_STAR:
            player.star_timer = POWERUP_DURATION

        elif ptype == POWERUP_GRENADE:
            for enemy in self.enemies:
                if enemy.alive:
                    self.explosions.append(Explosion(enemy.x, enemy.y, big=True))
                    enemy.alive = False
                    self.kill_count += 1
                    self.enemies_killed += 1
                    self.score += 100
            self.enemies = [e for e in self.enemies if e.alive]

        elif ptype == POWERUP_TANK:
            player.lives += 1

        elif ptype == POWERUP_TIMER:
            self.enemy_slow_timer = POWERUP_DURATION
            for enemy in self.enemies:
                enemy.speed = max(0.3, enemy.speed * 0.5)

    def _update_effects(self):
        """Update power-up effect timers."""
        if self.shovel_active:
            self.shovel_timer -= 1
            if self.shovel_timer <= 0:
                self.tile_map.restore_base_walls()
                self.shovel_active = False

        if self.clock_frozen and self.enemies_killed >= self.total_enemies:
            self.clock_frozen = False

        if self.enemy_slow_timer > 0:
            self.enemy_slow_timer -= 1
            if self.enemy_slow_timer <= 0:
                for enemy in self.enemies:
                    if enemy.enemy_type == ENEMY_FAST:
                        enemy.speed = ENEMY_SPEED_FAST
                    elif enemy.enemy_type == ENEMY_BIG:
                        enemy.speed = 0.8
                    else:
                        enemy.speed = ENEMY_SPEED_BASE

    def _draw_hud(self):
        """Draw the right-side HUD panel."""
        player = self.player
        assert player is not None
        panel_x = PANEL_X

        # Panel background
        panel_rect = pygame.Rect(panel_x, MAP_OFFSET_Y, PANEL_WIDTH, MAP_HEIGHT)
        pygame.draw.rect(self.screen, (15, 15, 25), panel_rect)
        pygame.draw.rect(self.screen, COLOR_DARK_GRAY, panel_rect, 1)

        x = panel_x + 10
        y = MAP_OFFSET_Y + 10

        # Title
        title = self.font_small.render("TANK WAR", True, COLOR_GOLD)
        self.screen.blit(title, (x, y))
        y += 30

        # Level info
        level_text = get_level_name(self.level_num)
        level_surf = self.font_tiny.render(level_text, True, COLOR_WHITE)
        self.screen.blit(level_surf, (x, y))
        y += 20

        # Separator
        pygame.draw.line(
            self.screen, COLOR_DARK_GRAY, (x, y), (x + PANEL_WIDTH - 20, y)
        )
        y += 8

        # Lives
        lives_text = f"Lives: {player.lives}"
        lives_surf = self.font_small.render(lives_text, True, COLOR_GREEN)
        self.screen.blit(lives_surf, (x, y))
        y += 28

        # Score
        score_text = f"Score: {self.score}"
        score_surf = self.font_small.render(score_text, True, COLOR_YELLOW)
        self.screen.blit(score_surf, (x, y))
        y += 28

        # Remaining enemies
        remaining = self.total_enemies - self.enemies_killed
        enemy_text = f"Enemies: {remaining}"
        if self.enemy_queue:
            enemy_text += f" ({len(self.enemy_queue)} queued)"
        enemy_surf = self.font_small.render(enemy_text, True, COLOR_RED)
        self.screen.blit(enemy_surf, (x, y))
        y += 28

        # Separator
        pygame.draw.line(
            self.screen, COLOR_DARK_GRAY, (x, y), (x + PANEL_WIDTH - 20, y)
        )
        y += 10

        # Active effects
        effects = []
        if player.helmet_timer > 0:
            effects.append(f"Helmet {player.helmet_timer // 60}s")
        if player.star_timer > 0:
            effects.append(f"Star {player.star_timer // 60}s")
        if self.shovel_active:
            effects.append(f"Shovel {self.shovel_timer // 60}s")
        if self.clock_frozen:
            effects.append("Frozen")
        if self.enemy_slow_timer > 0:
            effects.append(f"Slowed {self.enemy_slow_timer // 60}s")

        for effect in effects:
            eff_surf = self.font_tiny.render(effect, True, COLOR_ORANGE)
            self.screen.blit(eff_surf, (x, y))
            y += 18

        # Controls hint
        y = MAP_OFFSET_Y + MAP_HEIGHT - 70
        hints = [
            "Arrows / WASD  Move",
            "SPACE / J      Fire",
            "P              Pause",
        ]
        for hint in hints:
            hint_surf = self.font_tiny.render(hint, True, COLOR_DARK_GRAY)
            self.screen.blit(hint_surf, (x, y))
            y += 16

    def _draw_map_border(self):
        """Draw the map border rectangle."""
        border_rect = pygame.Rect(
            MAP_OFFSET_X - 2, MAP_OFFSET_Y - 2, MAP_WIDTH + 4, MAP_HEIGHT + 4
        )
        pygame.draw.rect(self.screen, COLOR_DARK_GRAY, border_rect, 2)

    def _check_game_over(self):
        """Check win/lose conditions. Returns "victory", "defeat", or None."""
        player = self.player
        base = self.base
        assert player is not None
        assert base is not None

        if not base.alive:
            return "defeat"

        if not player.alive and player.lives <= 0:
            return "defeat"

        if self.enemies_killed >= self.total_enemies and not self.enemy_queue:
            if not any(e.alive for e in self.enemies):
                return "victory"

        return None

    def _respawn_player(self):
        """Respawn the player after death."""
        player = self.player
        assert player is not None
        if player.lives > 0:
            player.lives -= 1
            player.spawn(self.tile_map)
            col, row = PLAYER_SPAWN
            px = MAP_OFFSET_X + col * TILE_SIZE + TILE_SIZE
            py = MAP_OFFSET_Y + row * TILE_SIZE + TILE_SIZE
            player.rect.center = (px, py)

    def run(self):
        """Run the main game loop. Returns "victory", "defeat", "level_select", or "quit"."""
        player = self.player
        assert player is not None

        self._show_level_intro()

        while self.running:
            dt = self.clock.tick(FPS)

            # Events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "level_select"
                    if event.key == pygame.K_p:
                        pause = PauseScreen(self.screen)
                        result = pause.show()
                        if result == "quit":
                            return "quit"

            # Input
            if player.alive:
                self._handle_player_input()

            # Update player
            if player.alive:
                player.update(self.tile_map, self.enemies)
            elif player.lives > 0:
                self._respawn_player()

            # Update enemies
            for enemy in self.enemies:
                if enemy.alive:
                    bullet = enemy.update(self.tile_map, self.enemies + [self.player])
                    if bullet:
                        self.bullets.append(bullet)

            # Update bullets
            for bullet in self.bullets:
                if bullet.alive:
                    bullet.update(self.tile_map)

            # Update power-ups
            for powerup in self.powerups:
                if powerup.alive:
                    powerup.update()

            # Update explosions
            for explosion in self.explosions:
                explosion.update()

            # Clean up dead sprites
            self.bullets = [b for b in self.bullets if b.alive]
            self.powerups = [p for p in self.powerups if p.alive]
            self.explosions = [e for e in self.explosions if e.alive]

            # Collision detection
            self._check_collisions()

            # Power-up effect timers
            self._update_effects()

            # Enemy spawn
            self.spawn_timer += 1
            if self.spawn_timer >= ENEMY_SPAWN_INTERVAL and self.enemy_queue:
                self.spawn_timer = 0
                self._spawn_enemy()

            # Power-up spawn
            self.powerup_timer += 1
            if self.powerup_timer >= POWERUP_SPAWN_INTERVAL and len(self.powerups) < 2:
                self.powerup_timer = 0
                self._spawn_powerup()

            # Game over check
            result = self._check_game_over()
            if result:
                self.result = result
                self.running = False
                break

            # Draw
            self._draw()

        return self.result

    def _show_level_intro(self):
        """Show a brief level intro splash screen."""
        self.screen.fill(COLOR_BLACK)

        level_name = get_level_name(self.level_num)
        level_desc = get_level_description(self.level_num)

        name_surf = self.font_medium.render(level_name, True, COLOR_GOLD)
        name_rect = name_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40)
        )
        self.screen.blit(name_surf, name_rect)

        desc_surf = self.font_small.render(level_desc, True, COLOR_LIGHT_GRAY)
        desc_rect = desc_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20)
        )
        self.screen.blit(desc_surf, desc_rect)

        hint_surf = self.font_small.render("Ready...", True, COLOR_WHITE)
        hint_rect = hint_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70)
        )
        self.screen.blit(hint_surf, hint_rect)

        pygame.display.flip()
        pygame.time.wait(2000)

    def _draw(self):
        """Draw a complete game frame."""
        player = self.player
        base = self.base
        assert player is not None
        assert base is not None

        self.screen.fill(COLOR_DARK_GREEN)

        self._draw_map_border()
        self.tile_map.draw(self.screen)

        for powerup in self.powerups:
            if powerup.alive:
                self.screen.blit(powerup.image, powerup.rect)

        base.draw(self.screen)

        for bullet in self.bullets:
            if bullet.alive:
                self.screen.blit(bullet.image, bullet.rect)

        player.draw(self.screen)

        for enemy in self.enemies:
            enemy.draw(self.screen)

        for explosion in self.explosions:
            if explosion.alive:
                self.screen.blit(explosion.image, explosion.rect)

        self._draw_hud()

        pygame.display.flip()
