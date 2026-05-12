"""Tank War - Main Entry Point

State machine:
  start -> level_select -> game -> (victory/defeat) -> gameover -> level_select -> ...
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame
from src.settings import *
from src.menu import StartScreen, LevelSelectScreen, GameOverScreen
from src.game import Game


def main():
    """Game main function - state machine loop."""
    pygame.init()
    pygame.display.set_caption("Tank War")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    current_state = "start"
    level_num = 1
    score = 0
    game_result = None  # "victory" or "defeat"

    while True:
        if current_state == "start":
            menu = StartScreen(screen)
            result = menu.run()

            if result == "level_select":
                current_state = "level_select"
            elif result == "quit":
                break
            else:
                break

        elif current_state == "level_select":
            menu = LevelSelectScreen(screen)
            result = menu.run()

            if isinstance(result, tuple) and result[0] == "game":
                current_state = "game"
                level_num = result[1]
                score = 0
            elif result == "start":
                current_state = "start"
            elif result == "quit":
                break
            else:
                break

        elif current_state == "game":
            game = Game(screen, level_num)
            result = game.run()

            score = game.score

            if result == "victory":
                game_result = "victory"
                current_state = "gameover"
            elif result == "defeat":
                game_result = "defeat"
                current_state = "gameover"
            elif result == "level_select":
                current_state = "level_select"
            elif result == "quit":
                break
            else:
                break

        elif current_state == "gameover":
            victory = (game_result == "victory")
            menu = GameOverScreen(screen, victory, level_num, score)
            result = menu.run()

            if isinstance(result, tuple) and result[0] == "game":
                current_state = "game"
                level_num = result[1]
                score = 0
            elif result == "level_select":
                current_state = "level_select"
            elif result == "quit":
                break
            else:
                break

        else:
            break

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
