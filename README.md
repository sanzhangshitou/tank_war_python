# Tank War

A classic Tank War game built with Pygame. Control your tank, destroy all enemy tanks, and protect your base.

## Quick Start

### Prerequisites

- Python 3.8+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

### Install & Run

```bash
# Clone and enter the project
cd tank_war

# Install dependencies with uv
uv sync

# Run the game
uv run python main.py
```

Or with pip:

```bash
pip install pygame>=2.0
python main.py
```

## Gameplay

### Objective

Destroy all enemy tanks while protecting your base (the golden eagle at the bottom of the map).

### Controls

| Key | Action |
|-----|--------|
| Arrow Keys / WASD | Move |
| Space / J | Fire |
| P | Pause |
| Esc | Back to menu |

### Screen Flow

```
Start Screen -> Level Select -> Game -> Victory/Defeat -> Level Select -> ...
```

## Levels

| # | Name | Description | Enemy Composition |
|---|------|-------------|-------------------|
| 1 | Training Ground | Simple brick layout, warm-up | 8 Basic + 2 Fast |
| 2 | Cross River | Water divides the battlefield into four | 6 Basic + 2 Fast + 2 Armored |
| 3 | Deep Forest | Dense trees block your sight | 4 Basic + 3 Fast + 3 Armored |
| 4 | Steel Fortress | Indestructible steel walls dominate | 3 Basic + 3 Fast + 3 Armored + 1 Big |
| 5 | The Maze | A complex maze, watch your step | 2 Basic + 4 Fast + 2 Armored + 2 Big |
| 6 | Final Battle | All terrains combined — ultimate challenge | 1 Basic + 3 Fast + 3 Armored + 3 Big |

## Terrain

| Tile | Symbol | Description |
|------|--------|-------------|
| Brick | `#` | Destructible by bullets |
| Steel | `S` | Indestructible |
| Tree | `T` | Blocks vision; bullets and tanks pass through |
| Water | `W` | Tanks cannot cross; bullets pass through |

## Power-ups

| Power-up | Color | Effect |
|----------|-------|--------|
| Helmet | Blue | Temporary invincibility |
| Clock | Yellow | Freezes all enemies |
| Shovel | Brown | Upgrades base walls to steel |
| Star | Gold | Doubles bullet speed |
| Grenade | Red | Destroys all enemies on screen |
| Tank | Green | Extra life +1 |
| Timer | Purple | Slows all enemies |

## Enemy Types

| Type | Appearance | Traits | Score |
|------|-----------|--------|-------|
| Basic | Red | Standard speed | 100 |
| Fast | Light red | Faster movement and fire rate | 200 |
| Armored | Gold | Requires 2 hits | 300 |
| Big | Purple | Slow movement, fast bullets | 400 |

## Configuration

Edit `src/settings.py` to adjust:
- Screen size, FPS
- Tank speed, bullet speed
- Enemy count, spawn interval
- Power-up probability and duration

Edit `src/levels.py` to customize level maps (26x26 grid).

## Project Structure

```
tank_war/
├── main.py              # Entry point with state machine
├── pyproject.toml        # Project metadata and dependencies
├── README.md
└── src/
    ├── __init__.py
    ├── settings.py       # Game configuration
    ├── sprites.py        # Sprite classes (tanks, bullets, etc.)
    ├── levels.py         # 6 level map layouts
    ├── menu.py           # Menu screens
    └── game.py           # Main game loop and logic
```

## License

MIT License — for learning and entertainment.
