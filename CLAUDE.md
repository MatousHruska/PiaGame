# PiaGame

Top-down pixel art racing game built with Godot Engine and GDScript.

## Tech Stack

- **Engine:** Godot (GDScript)
- **Art:** Mini Pixel Pack 2 (16x16 and 32x32 pixel art sprites)

## Project Structure

- `Mini Pixel Pack 2/` — Visual assets (cars, levels, UI, props). Not tracked in git.

## Conventions

- Use GDScript for all game logic.
- Follow the [GDScript style guide](https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html): snake_case for functions/variables, PascalCase for classes/nodes.
- Keep scenes modular — one scene per gameplay element (player car, NPC car, level, UI).
- Commit messages should be concise and describe the "why."

## Assets

Visual assets (`.png`, `.jpg`, etc.) are excluded via `.gitignore`. They live locally in `Mini Pixel Pack 2/` and include:
- **Cars/** — Player and NPC car sprites (16x16)
- **Levels/** — Road tiles, gas stations, and environment details for Desert, Highway, Summer, and Winter themes
- **Player sprite icons/** — Character icons (32x32)
- **Props/** — Misc props and road markings
- **UI/** — HUD elements (fuel bar, speed indicator, damage, race progress)

## Development

- Open the project root in Godot as the project folder.
- Run scenes individually for testing; use the main scene for full game flow.
