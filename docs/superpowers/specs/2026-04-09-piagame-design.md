# PiaGame — Game Design Spec

## Overview

PiaGame is a single-player, top-down pixel art racing game built with Godot Engine (GDScript). The player drives through a single fixed track spanning 4 environment zones in ~2 minutes, dodging obstacles to reach the finish line. One hard hit means game over. Session-only leaderboard tracks best times.

## Game Flow

Three screens, linear flow:

1. **Main Menu / Car Select** — Pick 1 of 4 cars and 1 of 5 drivers. Start the race.
2. **Race** — Vertical scrolling race through 4 zones. Ends at finish line (time recorded) or on explosion (DNF).
3. **Results / Leaderboard** — Session leaderboard. Options: "Play Again" (car select) or "Retry" (same loadout).

## Cars

4 playable cars. Each has distinct base stats AND distinct visuals (custom art TBD — using Player_blue, green, red, yellow as placeholders).

Base stats per car:

| Stat | Description |
|------|-------------|
| Max Speed | Top forward speed |
| Acceleration | How fast the car reaches max speed |
| Braking | How effective Space bar braking is |
| Off-road Handling | How much speed is lost when off-road |

Exact values to be tuned during development. Each car should feel meaningfully different.

The Police sprite and NPC_cars sprite sheet are used as in-game obstacles, not player cars.

## Drivers

5 drivers. Visible as a 32x32 icon on the select screen. Not visible during the race. Each driver applies a perk modifier on top of the car's base stats.

| Driver | Icon | Perk |
|--------|------|------|
| Carrot | Carrot (32x32) | +Speed bonus |
| Cherry | Cherry (32x32) | +Acceleration bonus |
| Cop | Cop (32x32) | +Braking bonus |
| Lemon | Lemon (32x32) | +Off-road handling bonus |
| Slime | Slime (32x32) | Balanced — small bonus to all stats |

Total combinations: 20 (4 cars x 5 drivers).

## Track & Zones

One continuous vertical TileMap. Camera scrolls bottom-to-top. Four zones of roughly equal length (~30 seconds each at moderate speed).

### Zone Order

**Summer → Highway → Desert → Winter**

### Per-Zone Assets

| Zone | Road Tiles | Details | Landmark | Notes |
|------|-----------|---------|----------|-------|
| Summer | Summer_road (64x64) | Summer_details (16x16) | Summer_gas_station (128x304) | Starting zone |
| Highway | Highway_road (96x64) | Highway_water_animation, Highway_water_color (16x16) | Highway_gas_station (176x352) | Wider road — natural variety |
| Desert | Desert_road (64x64) | Desert_details (16x16) | Desert_gas_station (128x304) | Hot stretch |
| Winter | Winter_road (64x64) | Winter_details (16x16) | Winter_gas_station (128x304) | Final zone before finish |

Zone transitions: tile set swaps at fixed positions. The Highway zone's wider road (96px vs 64px) provides a natural visual break.

Road structure: 2–3 lanes. Props (Misc_props, Road_markings) used for lane lines, roadside decoration, and obstacles throughout.

### Obstacles

| Type | Effect | Examples |
|------|--------|---------|
| Soft | Speed reduced by ~40%, brief visual feedback (flash/shake) | Roadside debris, cones, props from Misc_props |
| Hard | Explosion → game over | NPC cars (NPC_cars sheet), Police car, head-on traffic |
| Off-road | Max speed capped at ~50% while on non-road tiles | Driving beyond road edges |

Obstacles are placed at fixed positions in the TileMap. Difficulty ramps gently across zones (more obstacles, tighter spacing toward Winter).

## Controls

| Input | Action |
|-------|--------|
| Up Arrow | Accelerate |
| Down Arrow | Decelerate (passive, no reverse) |
| Left Arrow | Steer left |
| Right Arrow | Steer right |
| Space | Brake (quick deceleration) |

## Physics

Arcade-simple. No realistic tire physics.

- **Car node:** CharacterBody2D (Godot 4.x).
- **Forward speed:** Increases while holding Up, up to car's max speed. Decreases gradually when not holding Up. Brake (Space) decreases faster. Minimum crawl speed — car never stops completely.
- **Lateral movement:** Fixed steer speed left/right. No sideways inertia.
- **Camera:** Scrolls upward at player's current speed. Car stays roughly center-screen vertically.

### Collision Outcomes

- **Soft obstacle hit:** Speed instantly reduced ~40%. Brief screen shake or flash. Car continues.
- **Hard obstacle hit:** Explosion animation. Short delay. Results screen. Time NOT recorded.
- **Off-road:** Speed capped at ~50%. Returns to normal immediately when back on road.

## HUD (In-Race)

| Element | Asset | Purpose |
|---------|-------|---------|
| Speed display | Speed_indicator_numbers (8x8) | Current speed, corner of screen |
| Race progress | Race_progress (8x8) | Progress bar/marker: 0% → finish line |
| Hit feedback | Damage_indicator (8x8) | Momentary flash on soft obstacle hit |
| Off-road guide | Player_arrow_indicator (8x8) | Arrow pointing toward road when off-road |

**Not used:** Fuel_bar (fuel mechanic out of scope).

## Main Menu / Car Select

- Title at top
- Car selection: 4 car sprites in a row, highlighted selection
- Driver selection: 5 driver icons (32x32) in a row, highlighted selection, perk text below
- "START" button
- Styled using Main_UI (32x176) elements

## Results / Leaderboard

- Header: "FINISHED!" or "CRASHED!"
- Time display (if finished) or "DNF" (if crashed)
- Session leaderboard: sorted list of top finish times with car + driver used
- Storage: in-memory Array, cleared when game closes
- Buttons: "Play Again" (back to car select), "Retry" (same car/driver, restart race)

## Architecture (Godot)

### Scene Tree (high level)

```
Main (Node)
├── MenuScreen (Control)
│   ├── CarSelect
│   └── DriverSelect
├── RaceScreen (Node2D)
│   ├── Track (TileMap)
│   ├── Player (CharacterBody2D)
│   ├── Obstacles (Node2D container)
│   ├── Camera2D
│   └── HUD (CanvasLayer)
└── ResultsScreen (Control)
    └── Leaderboard
```

### Key Scripts

| Script | Responsibility |
|--------|---------------|
| Main.gd | Scene management, screen transitions, leaderboard data |
| Player.gd | Movement, speed, steering, collision response |
| Track.gd | TileMap setup, zone definitions, obstacle placement |
| HUD.gd | Speed display, progress bar, feedback effects |
| CarData.gd | Car stats resource/data |
| DriverData.gd | Driver perks resource/data |
| MenuScreen.gd | Car/driver selection UI logic |
| ResultsScreen.gd | Leaderboard display, retry/play again |

### Data Flow

1. Menu → user picks car + driver → stored in Main autoload/singleton
2. Main loads RaceScreen → Player.gd reads car stats + driver perk from Main
3. Race ends → Main stores time (if finished) in leaderboard array → loads ResultsScreen
4. Results → "Retry" loops back to step 2, "Play Again" loops back to step 1

## Out of Scope

- Multiplayer
- Persistent saves / high scores between sessions
- Fuel mechanic
- Sound / music
- Procedural generation
- Multiple tracks
- Car unlocks / progression
- Pause menu
