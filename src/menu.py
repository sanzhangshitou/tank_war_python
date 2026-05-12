"""Tank War - Menu System

Includes: Start screen, Level select, Game over, Pause screen
"""

import pygame
import sys
import random
from src.settings import *
from src.levels import (
    get_level_name, get_level_description, LEVEL_NAMES, LEVEL_DESCRIPTIONS
)


class MenuBase:
    """Base menu class with a standard game loop."""

    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.running = True
        self.next_state = None
        self.font_large = get_font(72)
        self.font_medium = get_font(36)
        self.font_small = get_font(24)
        self.font_title = get_font(96)

    def handle_input(self, event):
        """Handle input events — override in subclasses."""
        pass

    def update(self):
        """Per-frame update — override in subclasses."""
        pass

    def draw(self):
        """Per-frame draw — override in subclasses."""
        pass

    def run(self):
        """Run the menu loop; return the next state."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                self.handle_input(event)

            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)

        return self.next_state


class StartScreen(MenuBase):
    """Start screen with title animation and controls hint."""

    def __init__(self, screen):
        super().__init__(screen)
        self.title_alpha = 0
        self.title_phase = 0  # 0 = fade-in, 1 = hold
        self.prompt_visible = True
        self.prompt_timer = 0
        self.stars = [(random.randint(0, SCREEN_WIDTH),
                       random.randint(0, SCREEN_HEIGHT))
                      for _ in range(80)]

    def update(self):
        # Title fade-in
        if self.title_phase == 0:
            self.title_alpha = min(255, self.title_alpha + 2)
            if self.title_alpha >= 255:
                self.title_phase = 1

        # Prompt blink
        self.prompt_timer += 1
        if self.prompt_timer % 45 == 0:
            self.prompt_visible = not self.prompt_visible

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.next_state = "level_select"
                self.running = False
            elif event.key == pygame.K_ESCAPE:
                self.next_state = "quit"
                self.running = False

    def draw(self):
        self.screen.fill(COLOR_BLACK)

        # Background star field
        for sx, sy in self.stars:
            alpha = (self.prompt_timer * 3 + sx + sy) % 255
            color = (alpha // 3, alpha // 3, alpha // 2)
            pygame.draw.circle(self.screen, color, (sx, sy), 1)

        # Title
        title_surf = self.font_title.render("TANK WAR", True, COLOR_GOLD)
        title_surf.set_alpha(self.title_alpha)
        title_rect = title_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60))
        self.screen.blit(title_surf, title_rect)

        # Subtitle
        if self.title_alpha > 128:
            sub_surf = self.font_small.render(
                "TANK WAR — PYGAME EDITION", True, COLOR_GRAY)
            sub_rect = sub_surf.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            sub_surf.set_alpha(self.title_alpha - 128)
            self.screen.blit(sub_surf, sub_rect)

        # Start prompt
        if self.prompt_visible and self.title_phase == 1:
            prompt_surf = self.font_medium.render(
                "Press ENTER or SPACE to start", True, COLOR_WHITE)
            prompt_rect = prompt_surf.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
            self.screen.blit(prompt_surf, prompt_rect)

        # Controls hints
        hint_texts = [
            "Controls:",
            "Arrow Keys / WASD  Move",
            "SPACE / J           Fire",
            "P                   Pause",
            "ESC                 Quit",
        ]
        y = SCREEN_HEIGHT - 130
        for text in hint_texts:
            hint_surf = self.font_small.render(text, True, COLOR_DARK_GRAY)
            hint_rect = hint_surf.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(hint_surf, hint_rect)
            y += 22


class LevelSelectScreen(MenuBase):
    """Level selection screen with a 2x3 card grid."""

    def __init__(self, screen):
        super().__init__(screen)
        self.selected = 0  # Currently selected level (0-based)
        self.hover_alpha = {}
        self.stars = [(random.randint(0, SCREEN_WIDTH),
                       random.randint(0, SCREEN_HEIGHT))
                      for _ in range(40)]

        # Card layout: 2 rows x 3 columns
        self.card_width = 200
        self.card_height = 150
        self.card_gap_x = 30
        self.card_gap_y = 30
        total_width = 3 * self.card_width + 2 * self.card_gap_x
        total_height = 2 * self.card_height + 1 * self.card_gap_y
        self.start_x = (SCREEN_WIDTH - total_width) // 2
        self.start_y = (SCREEN_HEIGHT - total_height) // 2 + 30

    def get_card_rect(self, index):
        """Return the bounding rect for a level card."""
        col = index % 3
        row = index // 3
        x = self.start_x + col * (self.card_width + self.card_gap_x)
        y = self.start_y + row * (self.card_height + self.card_gap_y)
        return pygame.Rect(x, y, self.card_width, self.card_height)

    def update(self):
        # Card hover alpha animation
        for i in range(6):
            if i not in self.hover_alpha:
                self.hover_alpha[i] = 0
            if i == self.selected:
                self.hover_alpha[i] = min(255, self.hover_alpha[i] + 15)
            else:
                self.hover_alpha[i] = max(0, self.hover_alpha[i] - 15)

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.next_state = "start"
                self.running = False
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.next_state = ("game", self.selected + 1)
                self.running = False
            elif event.key == pygame.K_LEFT:
                self.selected = max(0, self.selected - 1)
            elif event.key == pygame.K_RIGHT:
                self.selected = min(5, self.selected + 1)
            elif event.key == pygame.K_UP:
                self.selected = max(0, self.selected - 3)
            elif event.key == pygame.K_DOWN:
                self.selected = min(5, self.selected + 3)
        elif event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            for i in range(6):
                if self.get_card_rect(i).collidepoint(mx, my):
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            for i in range(6):
                if self.get_card_rect(i).collidepoint(mx, my):
                    self.next_state = ("game", i + 1)
                    self.running = False

    def draw(self):
        self.screen.fill(COLOR_BLACK)

        # Background stars
        for sx, sy in self.stars:
            pygame.draw.circle(self.screen, (30, 30, 40), (sx, sy), 1)

        # Title
        title_surf = self.font_large.render("SELECT STAGE", True, COLOR_GOLD)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title_surf, title_rect)

        # Level cards
        for i in range(6):
            rect = self.get_card_rect(i)
            alpha = self.hover_alpha.get(i, 0)

            # Card background
            if i == self.selected:
                border_color = (
                    min(255, COLOR_GOLD[0] + alpha // 2),
                    min(255, COLOR_GOLD[1]),
                    min(255, COLOR_GOLD[2]),
                )
                bg_color = (20 + alpha // 3, 20 + alpha // 5, 20 + alpha // 10)
            else:
                border_color = COLOR_DARK_GRAY
                bg_color = (20, 20, 30)

            pygame.draw.rect(self.screen, bg_color, rect, border_radius=8)
            pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=8)

            # Level number
            text_color = COLOR_GOLD if i == self.selected else COLOR_GRAY
            num_surf = self.font_large.render(str(i + 1), True, text_color)
            num_rect = num_surf.get_rect(center=(rect.centerx, rect.top + 40))
            self.screen.blit(num_surf, num_rect)

            # Level name
            name = LEVEL_NAMES[i]
            name_surf = self.font_medium.render(name, True, COLOR_WHITE)
            name_rect = name_surf.get_rect(center=(rect.centerx, rect.top + 80))
            self.screen.blit(name_surf, name_rect)

            # Level description
            desc = LEVEL_DESCRIPTIONS[i]
            desc_surf = self.font_small.render(desc, True, COLOR_LIGHT_GRAY)
            desc_rect = desc_surf.get_rect(center=(rect.centerx, rect.top + 115))
            self.screen.blit(desc_surf, desc_rect)

        # Bottom hint
        hint = "Arrow Keys / Mouse  Select    ENTER  Confirm    ESC  Back"
        hint_surf = self.font_small.render(hint, True, COLOR_DARK_GRAY)
        hint_rect = hint_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(hint_surf, hint_rect)


class GameOverScreen(MenuBase):
    """Game over screen shown after victory or defeat."""

    def __init__(self, screen, victory, level_num, score):
        super().__init__(screen)
        self.victory = victory
        self.level_num = level_num
        self.score = score
        self.frame_count = 0
        self.particles = []

    def update(self):
        self.frame_count += 1

        # Victory celebration particles
        if self.victory and self.frame_count % 3 == 0:
            self.particles.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': SCREEN_HEIGHT,
                'vy': random.uniform(-3, -1),
                'vx': random.uniform(-0.5, 0.5),
                'life': random.randint(30, 60),
                'color': random.choice([COLOR_GOLD, COLOR_YELLOW, COLOR_GREEN]),
            })
        for p in self.particles:
            p['y'] += p['vy']
            p['x'] += p['vx']
            p['life'] -= 1
        self.particles = [p for p in self.particles if p['life'] > 0]

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.victory and self.level_num < 6:
                    self.next_state = ("game", self.level_num + 1)
                else:
                    self.next_state = "level_select"
                self.running = False
            elif event.key == pygame.K_ESCAPE:
                self.next_state = "level_select"
                self.running = False

    def draw(self):
        self.screen.fill(COLOR_BLACK)

        # Particles
        for p in self.particles:
            alpha = min(255, p['life'] * 8)
            color = (*p['color'], alpha)
            pygame.draw.circle(self.screen, color, (int(p['x']), int(p['y'])), 2)

        # Result title
        if self.victory:
            title_text = "VICTORY!"
            title_color = COLOR_GOLD
        else:
            title_text = "DEFEAT"
            title_color = COLOR_RED

        title_surf = self.font_title.render(title_text, True, title_color)
        title_rect = title_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(title_surf, title_rect)

        # Stage and score
        info_surf = self.font_medium.render(
            f"Stage {self.level_num}    Score {self.score}",
            True, COLOR_WHITE)
        info_rect = info_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(info_surf, info_rect)

        # Prompt
        if self.victory and self.level_num < 6:
            hint_text = "Press ENTER for next stage"
        else:
            hint_text = "Press ENTER to return to level select"
        hint_surf = self.font_medium.render(hint_text, True, COLOR_LIGHT_GRAY)
        hint_rect = hint_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(hint_surf, hint_rect)

        esc_surf = self.font_small.render(
            "ESC to level select", True, COLOR_DARK_GRAY)
        esc_rect = esc_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(esc_surf, esc_rect)


class PauseScreen:
    """Pause overlay drawn on top of the game."""

    def __init__(self, screen):
        self.screen = screen
        self.font_large = get_font(72)
        self.font_medium = get_font(36)

    def show(self):
        """Display the pause overlay; return 'resume' or 'quit'."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(160)
        overlay.fill(COLOR_BLACK)
        self.screen.blit(overlay, (0, 0))

        pause_surf = self.font_large.render("PAUSED", True, COLOR_WHITE)
        pause_rect = pause_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
        self.screen.blit(pause_surf, pause_rect)

        hint_surf = self.font_medium.render(
            "Press P to resume    ESC to quit", True, COLOR_LIGHT_GRAY)
        hint_rect = hint_surf.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(hint_surf, hint_rect)

        pygame.display.flip()

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        return "resume"
                    if event.key == pygame.K_ESCAPE:
                        return "quit"
            pygame.time.wait(50)
