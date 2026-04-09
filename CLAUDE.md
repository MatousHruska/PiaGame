# PiaGame

Top-down pixel art racing game built with Godot 4.x and GDScript.

## Tech Stack

- **Engine:** Godot 4.x (GDScript 2.0)
- **Art:** Mini Pixel Pack 2 (16x16 and 32x32 pixel art sprites)

## Project Structure

```
project.godot                    # Godot config, autoloads, input map
scripts/
  game_manager.gd                # Autoload singleton: state, leaderboard
  car_data.gd                    # CarData resource class
  driver_data.gd                 # DriverData resource class
resources/
  cars/car_1..4.tres             # 4 car stat definitions
  drivers/carrot..slime.tres     # 5 driver perk definitions
scenes/
  main.tscn / main.gd           # Screen manager (menu ↔ race ↔ results)
  menu/menu_screen.*             # Car/driver selection UI
  race/
    race_screen.*                # Race gameplay integration
    player.*                     # CharacterBody2D with arcade physics
    hud.*                        # CanvasLayer overlay (speed, progress)
    soft_obstacle.*              # Area2D: slows player
    hard_obstacle.*              # Area2D: explodes player
  results/results_screen.*       # Leaderboard + retry/play again
Mini Pixel Pack 2/               # Visual assets (gitignored)
docs/superpowers/                # Design spec + implementation plan
```

## Conventions

- Use GDScript for all game logic.
- Follow the [GDScript style guide](https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html): snake_case for functions/variables, PascalCase for classes/nodes.
- Keep scenes modular — one scene per gameplay element.
- Car stats live in CarData resources, driver perks in DriverData resources. The naming convention `X` (car) / `X_modifier` (driver) must be maintained for GameManager.get_effective_stat() to work.

## Assets

Visual assets (`.png`, `.jpg`, etc.) are excluded via `.gitignore`. They live locally in `Mini Pixel Pack 2/` and include:
- **Cars/** — Player (blue/green/red/yellow placeholders) and NPC car sprites (16x16)
- **Levels/** — Road tiles, gas stations, details for Desert, Highway, Summer, Winter
- **Player sprite icons/** — Driver icons: Carrot, Cherry, Cop, Lemon, Slime (32x32)
- **Props/** — Misc props and road markings (16x16)
- **UI/** — HUD elements (speed indicator, damage, race progress, arrow indicator)

## Development

- Open the project root in Godot 4.x as the project folder.
- Press F5 to run the full game (menu → race → results).
- Individual scenes can be tested with F6 (race_screen has a dev fallback that loads default car/driver).
- The track needs tile painting in the Godot Editor — TileMapLayer nodes exist but are empty.
- Obstacle placement: instance soft_obstacle.tscn or hard_obstacle.tscn under the Track node in race_screen.tscn.
