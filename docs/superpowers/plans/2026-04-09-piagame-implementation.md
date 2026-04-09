# PiaGame Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a single-player top-down pixel art racing game in Godot 4.x with car/driver selection, a 4-zone vertical track, obstacle collisions, and a session leaderboard.

**Architecture:** Godot 4.x project with a GameManager autoload singleton managing state and screen transitions. Three screen scenes (Menu, Race, Results) swapped by the Main scene. Car/Driver stats stored as Resource files. The track is a hand-crafted TileMap with placed obstacle nodes. Player is a CharacterBody2D with arcade physics.

**Tech Stack:** Godot 4.x, GDScript 2.0, TileMapLayer nodes, CharacterBody2D

---

## File Structure

```
project.godot                          # Godot project config, autoloads
scripts/
  game_manager.gd                      # Autoload singleton: state, leaderboard, transitions
  car_data.gd                          # Resource class: car base stats
  driver_data.gd                       # Resource class: driver perk modifiers
resources/
  cars/
    car_1.tres                          # Car 1 stats (blue placeholder)
    car_2.tres                          # Car 2 stats (green placeholder)
    car_3.tres                          # Car 3 stats (red placeholder)
    car_4.tres                          # Car 4 stats (yellow placeholder)
  drivers/
    carrot.tres                         # +Speed
    cherry.tres                         # +Acceleration
    cop.tres                            # +Braking
    lemon.tres                          # +Off-road handling
    slime.tres                          # Balanced
scenes/
  main.tscn                             # Root scene: manages screen swaps
  main.gd
  menu/
    menu_screen.tscn                    # Car/driver select + start button
    menu_screen.gd
  race/
    race_screen.tscn                    # Race gameplay: track + player + HUD
    race_screen.gd
    player.tscn                         # CharacterBody2D player car
    player.gd
    hud.tscn                            # CanvasLayer with speed, progress, feedback
    hud.gd
    soft_obstacle.tscn                  # StaticBody2D: slows player on hit
    soft_obstacle.gd
    hard_obstacle.tscn                  # StaticBody2D: explodes player on hit
    hard_obstacle.gd
  results/
    results_screen.tscn                 # Leaderboard + retry/play again
    results_screen.gd
```

**Asset references:** Sprites live in `Mini Pixel Pack 2/` (already in project root, gitignored). Godot imports them automatically via `.import` files. Reference them by path, e.g. `res://Mini Pixel Pack 2/Cars/Player_blue (16 x 16).png`.

---

### Task 1: Godot Project Setup

**Files:**
- Create: `project.godot`
- Create: `scripts/game_manager.gd`

This task creates the Godot project file and a minimal GameManager autoload so we have a runnable project from the start.

- [ ] **Step 1: Create project.godot**

Create the Godot 4 project file. This configures the project name, window size (pixel art friendly), and registers the GameManager autoload.

```ini
; Engine configuration file.
; It's best edited using the editor UI and not directly,
; but it can also be manually edited.

[application]

config/name="PiaGame"
run/main_scene="res://scenes/main.tscn"
config/features=PackedStringArray("4.4")

[autoload]

GameManager="*res://scripts/game_manager.gd"

[display]

window/size/viewport_width=384
window/size/viewport_height=640
window/size/window_width_override=768
window/size/window_height_override=1280
window/stretch/mode="viewport"

[rendering]

textures/canvas_textures/default_texture_filter=0
```

Key settings:
- Viewport 384x640 (6:10 ratio, fits pixel art at integer scales — 384px wide = 6 lanes of 64px road tiles)
- Window 768x1280 (2x scale for comfortable viewing)
- `default_texture_filter=0` disables smoothing for crisp pixel art
- Stretch mode "viewport" ensures pixel-perfect scaling

- [ ] **Step 2: Create GameManager autoload**

```gdscript
# scripts/game_manager.gd
extends Node

# --- Selected loadout ---
var selected_car: Resource = null
var selected_driver: Resource = null

# --- Leaderboard (session only) ---
# Each entry: { "time": float, "car_name": String, "driver_name": String }
var leaderboard: Array[Dictionary] = []

# --- Race result (set by RaceScreen before transitioning) ---
var last_race_finished: bool = false
var last_race_time: float = 0.0

func add_leaderboard_entry(time: float, car_name: String, driver_name: String) -> void:
	leaderboard.append({
		"time": time,
		"car_name": car_name,
		"driver_name": driver_name
	})
	leaderboard.sort_custom(func(a, b): return a["time"] < b["time"])

func get_effective_stat(stat_name: String) -> float:
	if selected_car == null:
		return 0.0
	var base: float = selected_car.get(stat_name)
	var modifier: float = selected_driver.get(stat_name + "_modifier") if selected_driver else 0.0
	return base + modifier
```

- [ ] **Step 3: Create a minimal Main scene so the project opens**

Create `scenes/main.tscn` as a plain Node with a script that just prints "PiaGame ready" on `_ready()`. This is temporary — we'll build it out in Task 10.

```gdscript
# scenes/main.gd
extends Node

func _ready() -> void:
	print("PiaGame ready")
```

The `.tscn` file for this scene:

```
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/main.gd" id="1"]

[node name="Main" type="Node"]
script = ExtResource("1")
```

- [ ] **Step 4: Verify project opens in Godot**

Open the project in Godot 4 Editor:
1. Launch Godot → Import → select `project.godot` in `PiaGame/`
2. Press F5 (Run Project)
3. Expected: a black 768x1280 window opens, console prints "PiaGame ready"

- [ ] **Step 5: Commit**

```bash
git add project.godot scripts/game_manager.gd scenes/main.tscn scenes/main.gd
git commit -m "feat: initialize Godot 4 project with GameManager autoload"
```

---

### Task 2: Car & Driver Data Resources

**Files:**
- Create: `scripts/car_data.gd`
- Create: `scripts/driver_data.gd`
- Create: `resources/cars/car_1.tres`, `car_2.tres`, `car_3.tres`, `car_4.tres`
- Create: `resources/drivers/carrot.tres`, `cherry.tres`, `cop.tres`, `lemon.tres`, `slime.tres`

- [ ] **Step 1: Create CarData resource class**

```gdscript
# scripts/car_data.gd
class_name CarData
extends Resource

@export var car_name: String = ""
@export var sprite_path: String = ""

@export_group("Stats")
@export var max_speed: float = 300.0
@export var acceleration: float = 200.0
@export var braking: float = 400.0
@export var offroad_handling: float = 0.5  # 0.0 = full penalty, 1.0 = no penalty
```

- [ ] **Step 2: Create DriverData resource class**

```gdscript
# scripts/driver_data.gd
class_name DriverData
extends Resource

@export var driver_name: String = ""
@export var icon_path: String = ""
@export var perk_description: String = ""

@export_group("Stat Modifiers")
@export var max_speed_modifier: float = 0.0
@export var acceleration_modifier: float = 0.0
@export var braking_modifier: float = 0.0
@export var offroad_handling_modifier: float = 0.0
```

- [ ] **Step 3: Create 4 car resource files**

`resources/cars/car_1.tres`:
```ini
[gd_resource type="Resource" script_class="CarData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/car_data.gd" id="1"]

[resource]
script = ExtResource("1")
car_name = "Blue Runner"
sprite_path = "res://Mini Pixel Pack 2/Cars/Player_blue (16 x 16).png"
max_speed = 280.0
acceleration = 220.0
braking = 380.0
offroad_handling = 0.5
```

`resources/cars/car_2.tres`:
```ini
[gd_resource type="Resource" script_class="CarData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/car_data.gd" id="1"]

[resource]
script = ExtResource("1")
car_name = "Green Cruiser"
sprite_path = "res://Mini Pixel Pack 2/Cars/Player_green (16 x 16).png"
max_speed = 260.0
acceleration = 200.0
braking = 420.0
offroad_handling = 0.6
```

`resources/cars/car_3.tres`:
```ini
[gd_resource type="Resource" script_class="CarData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/car_data.gd" id="1"]

[resource]
script = ExtResource("1")
car_name = "Red Rocket"
sprite_path = "res://Mini Pixel Pack 2/Cars/Player_red (16 x 16).png"
max_speed = 320.0
acceleration = 250.0
braking = 350.0
offroad_handling = 0.35
```

`resources/cars/car_4.tres`:
```ini
[gd_resource type="Resource" script_class="CarData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/car_data.gd" id="1"]

[resource]
script = ExtResource("1")
car_name = "Yellow Flash"
sprite_path = "res://Mini Pixel Pack 2/Cars/Player_yellow (16 x 16).png"
max_speed = 300.0
acceleration = 180.0
braking = 400.0
offroad_handling = 0.7
```

Design rationale:
- Red Rocket: fastest, fragile off-road (glass cannon)
- Blue Runner: balanced
- Green Cruiser: slow but sturdy braking and off-road
- Yellow Flash: great off-road, slow acceleration

- [ ] **Step 4: Create 5 driver resource files**

`resources/drivers/carrot.tres`:
```ini
[gd_resource type="Resource" script_class="DriverData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/driver_data.gd" id="1"]

[resource]
script = ExtResource("1")
driver_name = "Carrot"
icon_path = "res://Mini Pixel Pack 2/Player sprite icons/Carrot (32 x 32).png"
perk_description = "+Speed"
max_speed_modifier = 40.0
acceleration_modifier = 0.0
braking_modifier = 0.0
offroad_handling_modifier = 0.0
```

`resources/drivers/cherry.tres`:
```ini
[gd_resource type="Resource" script_class="DriverData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/driver_data.gd" id="1"]

[resource]
script = ExtResource("1")
driver_name = "Cherry"
icon_path = "res://Mini Pixel Pack 2/Player sprite icons/Cherry (32 x 32).png"
perk_description = "+Acceleration"
max_speed_modifier = 0.0
acceleration_modifier = 50.0
braking_modifier = 0.0
offroad_handling_modifier = 0.0
```

`resources/drivers/cop.tres`:
```ini
[gd_resource type="Resource" script_class="DriverData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/driver_data.gd" id="1"]

[resource]
script = ExtResource("1")
driver_name = "Cop"
icon_path = "res://Mini Pixel Pack 2/Player sprite icons/Cop (32 x 32).png"
perk_description = "+Braking"
max_speed_modifier = 0.0
acceleration_modifier = 0.0
braking_modifier = 60.0
offroad_handling_modifier = 0.0
```

`resources/drivers/lemon.tres`:
```ini
[gd_resource type="Resource" script_class="DriverData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/driver_data.gd" id="1"]

[resource]
script = ExtResource("1")
driver_name = "Lemon"
icon_path = "res://Mini Pixel Pack 2/Player sprite icons/Lemon (32 x 32).png"
perk_description = "+Off-road"
max_speed_modifier = 0.0
acceleration_modifier = 0.0
braking_modifier = 0.0
offroad_handling_modifier = 0.2
```

`resources/drivers/slime.tres`:
```ini
[gd_resource type="Resource" script_class="DriverData" load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/driver_data.gd" id="1"]

[resource]
script = ExtResource("1")
driver_name = "Slime"
icon_path = "res://Mini Pixel Pack 2/Player sprite icons/Slime (32 x 32).png"
perk_description = "Balanced"
max_speed_modifier = 10.0
acceleration_modifier = 10.0
braking_modifier = 10.0
offroad_handling_modifier = 0.05
```

- [ ] **Step 5: Verify resources load in Godot**

Open Godot Editor. In the FileSystem dock, navigate to `resources/cars/` and `resources/drivers/`. Double-click any `.tres` file — the Inspector should show the exported fields with correct values. Verify `sprite_path` and `icon_path` point to existing files.

- [ ] **Step 6: Commit**

```bash
git add scripts/car_data.gd scripts/driver_data.gd resources/
git commit -m "feat: add CarData and DriverData resources with stat definitions"
```

---

### Task 3: Player Scene & Movement

**Files:**
- Create: `scenes/race/player.tscn`
- Create: `scenes/race/player.gd`

- [ ] **Step 1: Create Player script with arcade physics**

```gdscript
# scenes/race/player.gd
extends CharacterBody2D

signal exploded
signal finished

# --- Stats (set by RaceScreen from GameManager) ---
var max_speed: float = 300.0
var acceleration_force: float = 200.0
var braking_force: float = 400.0
var offroad_handling: float = 0.5

# --- Movement state ---
var forward_speed: float = 0.0
var steer_speed: float = 150.0
var min_speed: float = 30.0
var friction: float = 100.0
var is_on_road: bool = true
var is_alive: bool = true

# --- Hit feedback ---
var hit_flash_timer: float = 0.0

func setup(car: CarData, driver: DriverData) -> void:
	max_speed = car.max_speed + driver.max_speed_modifier
	acceleration_force = car.acceleration + driver.acceleration_modifier
	braking_force = car.braking + driver.braking_modifier
	offroad_handling = clamp(car.offroad_handling + driver.offroad_handling_modifier, 0.0, 1.0)
	# Load car sprite
	var texture = load(car.sprite_path)
	if texture:
		$Sprite2D.texture = texture

func _physics_process(delta: float) -> void:
	if not is_alive:
		return

	# --- Forward speed ---
	var effective_max_speed = max_speed
	if not is_on_road:
		effective_max_speed = max_speed * (0.5 + 0.5 * offroad_handling)

	if Input.is_action_pressed("accelerate"):
		forward_speed += acceleration_force * delta
	elif Input.is_action_pressed("brake"):
		forward_speed -= braking_force * delta
	elif Input.is_action_pressed("decelerate"):
		forward_speed -= friction * 2.0 * delta
	else:
		forward_speed -= friction * delta

	forward_speed = clamp(forward_speed, min_speed, effective_max_speed)

	# --- Lateral movement ---
	var lateral: float = 0.0
	if Input.is_action_pressed("steer_left"):
		lateral = -steer_speed
	elif Input.is_action_pressed("steer_right"):
		lateral = steer_speed

	# Move upward (negative Y in Godot)
	velocity = Vector2(lateral, -forward_speed)
	move_and_slide()

	# --- Hit flash decay ---
	if hit_flash_timer > 0.0:
		hit_flash_timer -= delta
		$Sprite2D.modulate = Color(1, 0.3, 0.3) if fmod(hit_flash_timer, 0.15) > 0.075 else Color.WHITE
		if hit_flash_timer <= 0.0:
			$Sprite2D.modulate = Color.WHITE

func hit_soft_obstacle() -> void:
	forward_speed *= 0.6
	hit_flash_timer = 0.5

func hit_hard_obstacle() -> void:
	is_alive = false
	velocity = Vector2.ZERO
	$Sprite2D.visible = false
	$ExplosionParticles.emitting = true
	exploded.emit()

func cross_finish_line() -> void:
	is_alive = false
	finished.emit()
```

- [ ] **Step 2: Create Player scene (.tscn)**

```
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/race/player.gd" id="1"]

[node name="Player" type="CharacterBody2D"]
script = ExtResource("1")

[node name="Sprite2D" type="Sprite2D" parent="."]
texture_filter = 0

[node name="CollisionShape2D" type="CollisionShape2D" parent="."]
shape = SubResource("RectangleShape2D_1")

[sub_resource type="RectangleShape2D" id="RectangleShape2D_1"]
size = Vector2(14, 14)

[node name="ExplosionParticles" type="GPUParticles2D" parent="."]
emitting = false
one_shot = true
amount = 16
lifetime = 0.4
process_material = SubResource("ParticleProcessMaterial_1")

[sub_resource type="ParticleProcessMaterial" id="ParticleProcessMaterial_1"]
direction = Vector3(0, 0, 0)
spread = 180.0
initial_velocity_min = 40.0
initial_velocity_max = 100.0
gravity = Vector3(0, 0, 0)
color = Color(1, 0.5, 0.1, 1)
```

Note: The `.tscn` above is approximate — Godot may reformat sub_resource ordering. Building this scene in the editor is recommended. The key structure is:
- `Player` (CharacterBody2D) with `player.gd`
- `Sprite2D` child (texture set at runtime via `setup()`)
- `CollisionShape2D` child (14x14 rect, slightly smaller than 16x16 sprite for forgiving feel)
- `ExplosionParticles` child (GPUParticles2D, one_shot, orange burst)

- [ ] **Step 3: Set up input map in project.godot**

Add to `project.godot`:

```ini
[input]

accelerate={
"deadzone": 0.2,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194320,"key_label":0,"unicode":0,"location":0,"echo":false,"script":null)
]
}
decelerate={
"deadzone": 0.2,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194322,"key_label":0,"unicode":0,"location":0,"echo":false,"script":null)
]
}
steer_left={
"deadzone": 0.2,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194319,"key_label":0,"unicode":0,"location":0,"echo":false,"script":null)
]
}
steer_right={
"deadzone": 0.2,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194321,"key_label":0,"unicode":0,"location":0,"echo":false,"script":null)
]
}
brake={
"deadzone": 0.2,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":32,"key_label":0,"unicode":32,"location":0,"echo":false,"script":null)
]
}
```

Physical keycodes: Up=4194320, Down=4194322, Left=4194319, Right=4194321, Space=32.

Alternatively: open Project → Project Settings → Input Map in Godot Editor and add these 5 actions manually. This is easier and less error-prone.

- [ ] **Step 4: Test player movement in isolation**

Temporarily modify `scenes/main.tscn` to instance the Player scene directly:
1. Open `main.tscn` in Godot Editor
2. Add a Player child node (instance `player.tscn`)
3. Position at `Vector2(192, 500)` (center-bottom of viewport)
4. Add a Camera2D as child of Player
5. Press F5

Expected: Car sprite appears (if you manually set a texture in the editor, otherwise blank — `setup()` hasn't been called yet). Arrow keys move the car. Up accelerates upward, left/right steer, space brakes. The car never stops completely (min_speed).

Revert `main.tscn` to the minimal version after testing.

- [ ] **Step 5: Commit**

```bash
git add scenes/race/player.tscn scenes/race/player.gd project.godot
git commit -m "feat: add Player scene with arcade movement and collision response"
```

---

### Task 4: Obstacles

**Files:**
- Create: `scenes/race/soft_obstacle.tscn`
- Create: `scenes/race/soft_obstacle.gd`
- Create: `scenes/race/hard_obstacle.tscn`
- Create: `scenes/race/hard_obstacle.gd`

- [ ] **Step 1: Create SoftObstacle script**

```gdscript
# scenes/race/soft_obstacle.gd
extends Area2D

func _ready() -> void:
	body_entered.connect(_on_body_entered)

func _on_body_entered(body: Node2D) -> void:
	if body.has_method("hit_soft_obstacle"):
		body.hit_soft_obstacle()
```

- [ ] **Step 2: Create SoftObstacle scene**

Build in Godot Editor or create `.tscn`:
- `SoftObstacle` (Area2D) with `soft_obstacle.gd`
- `Sprite2D` child — assign a frame from `Misc_props (16 x 16).png` (use AtlasTexture to pick a cone/barrel sprite from the sheet)
- `CollisionShape2D` child — RectangleShape2D, size `Vector2(14, 14)`

Set collision layer = 2 (obstacles), collision mask = 0 (doesn't detect others). The Player must have mask bit 2 enabled. Since we use Area2D with `body_entered`, the Player's CharacterBody2D layer must include bit 1, and the Area2D's mask must include bit 1.

Collision setup:
- Player (CharacterBody2D): layer = 1, mask = 1
- SoftObstacle (Area2D): layer = 2, mask = 1 (detects bodies on layer 1)
- HardObstacle (Area2D): layer = 3, mask = 1

- [ ] **Step 3: Create HardObstacle script**

```gdscript
# scenes/race/hard_obstacle.gd
extends Area2D

func _ready() -> void:
	body_entered.connect(_on_body_entered)

func _on_body_entered(body: Node2D) -> void:
	if body.has_method("hit_hard_obstacle"):
		body.hit_hard_obstacle()
```

- [ ] **Step 4: Create HardObstacle scene**

Build in Godot Editor or create `.tscn`:
- `HardObstacle` (Area2D) with `hard_obstacle.gd`
- `Sprite2D` child — assign a frame from `NPC_cars (16 x 16).png` (AtlasTexture to pick an NPC car variant)
- `CollisionShape2D` child — RectangleShape2D, size `Vector2(14, 14)`
- Collision layer = 3, mask = 1

- [ ] **Step 5: Test obstacles with player**

Temporarily in `main.tscn`:
1. Instance Player at `(192, 500)`
2. Place a SoftObstacle at `(192, 300)`
3. Place a HardObstacle at `(192, 100)`
4. Add Camera2D following the Player
5. Press F5

Expected:
- Drive into SoftObstacle → speed drops, sprite flashes red briefly, car continues
- Drive into HardObstacle → car disappears, explosion particles emit, console shows signal

Revert `main.tscn` after testing.

- [ ] **Step 6: Commit**

```bash
git add scenes/race/soft_obstacle.tscn scenes/race/soft_obstacle.gd scenes/race/hard_obstacle.tscn scenes/race/hard_obstacle.gd
git commit -m "feat: add soft and hard obstacle scenes with collision detection"
```

---

### Task 5: HUD

**Files:**
- Create: `scenes/race/hud.tscn`
- Create: `scenes/race/hud.gd`

- [ ] **Step 1: Create HUD script**

```gdscript
# scenes/race/hud.gd
extends CanvasLayer

@onready var speed_label: Label = $SpeedLabel
@onready var progress_bar: ProgressBar = $ProgressBar
@onready var hit_overlay: ColorRect = $HitOverlay
@onready var offroad_arrow: Sprite2D = $OffroadArrow

var hit_flash_timer: float = 0.0

func update_speed(speed: float) -> void:
	speed_label.text = str(int(speed))

func update_progress(ratio: float) -> void:
	progress_bar.value = ratio * 100.0

func show_hit_feedback() -> void:
	hit_flash_timer = 0.3

func show_offroad_arrow(visible_flag: bool, direction: float) -> void:
	offroad_arrow.visible = visible_flag
	if visible_flag:
		offroad_arrow.rotation = direction

func _process(delta: float) -> void:
	if hit_flash_timer > 0.0:
		hit_flash_timer -= delta
		hit_overlay.visible = true
		hit_overlay.modulate.a = hit_flash_timer / 0.3 * 0.4
	else:
		hit_overlay.visible = false
```

- [ ] **Step 2: Create HUD scene**

Build in Godot Editor. Structure:

```
HUD (CanvasLayer)
├── SpeedLabel (Label)
│     position: top-right corner
│     text: "0"
│     font_size: 16
├── ProgressBar (ProgressBar)
│     position: top-center
│     size: (200, 8)
│     min_value: 0, max_value: 100
├── HitOverlay (ColorRect)
│     anchors: full rect
│     color: Color(1, 0, 0, 0.4)
│     visible: false
│     mouse_filter: MOUSE_FILTER_IGNORE
└── OffroadArrow (Sprite2D)
      position: center of screen
      texture: res://Mini Pixel Pack 2/UI/Player_arrow_indicator (8 x 8).png
      visible: false
```

The exact `.tscn` is best built in the editor to get anchoring and sizing right. Key points:
- `SpeedLabel` anchored to top-right, uses a pixel-art compatible font or Godot's default at small size
- `ProgressBar` anchored to top-center
- `HitOverlay` covers entire screen, semi-transparent red, hidden by default
- `OffroadArrow` rotates to point toward the road center

- [ ] **Step 3: Verify HUD elements display**

Open the HUD scene directly in Godot (Scene → Run Current Scene or F6). Verify:
- Speed label shows "0" in the top-right
- Progress bar shows at top-center
- HitOverlay and OffroadArrow are hidden

- [ ] **Step 4: Commit**

```bash
git add scenes/race/hud.tscn scenes/race/hud.gd
git commit -m "feat: add HUD with speed display, progress bar, and hit feedback"
```

---

### Task 6: Race Screen

**Files:**
- Create: `scenes/race/race_screen.tscn`
- Create: `scenes/race/race_screen.gd`

This task integrates Player, Track (placeholder for now), HUD, and Camera into a playable race scene.

- [ ] **Step 1: Create RaceScreen script**

```gdscript
# scenes/race/race_screen.gd
extends Node2D

signal race_finished(time: float)
signal race_failed

@onready var player: CharacterBody2D = $Player
@onready var camera: Camera2D = $Camera2D
@onready var hud: CanvasLayer = $HUD
@onready var finish_line: Area2D = $FinishLine

var race_time: float = 0.0
var race_active: bool = false
var track_length: float = 8000.0  # total Y distance of track (negative direction)

# Road boundaries (X coordinates) — updated per zone if needed
var road_left: float = 96.0
var road_right: float = 288.0

func _ready() -> void:
	# Setup player with selected car/driver from GameManager
	player.setup(GameManager.selected_car, GameManager.selected_driver)
	player.exploded.connect(_on_player_exploded)
	player.finished.connect(_on_player_finished)
	finish_line.body_entered.connect(_on_finish_line_entered)
	race_active = true

func _process(delta: float) -> void:
	if not race_active:
		return

	race_time += delta

	# Camera follows player vertically
	camera.position.y = player.position.y

	# Update HUD
	hud.update_speed(player.forward_speed)
	var progress = 1.0 - (player.position.y / -track_length)
	hud.update_progress(clamp(progress, 0.0, 1.0))

	# Off-road detection
	var on_road = player.position.x > road_left and player.position.x < road_right
	player.is_on_road = on_road
	if not on_road:
		var road_center = (road_left + road_right) / 2.0
		var dir = sign(road_center - player.position.x)
		hud.show_offroad_arrow(true, 0.0 if dir > 0 else PI)
	else:
		hud.show_offroad_arrow(false, 0.0)

func _on_player_exploded() -> void:
	race_active = false
	await get_tree().create_timer(1.0).timeout
	race_failed.emit()

func _on_player_finished() -> void:
	race_active = false
	GameManager.add_leaderboard_entry(
		race_time,
		GameManager.selected_car.car_name,
		GameManager.selected_driver.driver_name
	)
	race_finished.emit(race_time)

func _on_finish_line_entered(body: Node2D) -> void:
	if body == player:
		player.cross_finish_line()
```

- [ ] **Step 2: Create RaceScreen scene**

Build in Godot Editor. Structure:

```
RaceScreen (Node2D) with race_screen.gd
├── Track (Node2D)
│     [TileMapLayer nodes will be added in Task 7]
│     [Obstacle instances will be placed here]
├── Player (instance of player.tscn)
│     position: Vector2(192, 0)
├── Camera2D
│     position follows player (done in script)
│     zoom: Vector2(1, 1)
│     limit_left: 0
│     limit_right: 384
├── HUD (instance of hud.tscn)
└── FinishLine (Area2D)
      position: Vector2(192, -8000)  [end of track]
      ├── CollisionShape2D
            shape: RectangleShape2D, size Vector2(384, 16)
```

The Player starts at `(192, 0)` — center of the 384px-wide viewport, at the bottom of the track. The finish line is at `y = -track_length`.

- [ ] **Step 3: Test race screen in isolation**

Temporarily set `run/main_scene` in `project.godot` to `res://scenes/race/race_screen.tscn`.

This will crash because `GameManager.selected_car` is null. To test, add a temporary fallback in `race_screen.gd` `_ready()`:

```gdscript
# Temporary: load defaults if nothing selected
if GameManager.selected_car == null:
    GameManager.selected_car = load("res://resources/cars/car_1.tres")
    GameManager.selected_driver = load("res://resources/drivers/slime.tres")
```

Press F5. Expected: Player car appears, responds to arrow keys, moves upward. HUD shows speed and progress. Camera follows. Driving off-road (past road bounds) shows arrow and slows the car.

Remove the temporary fallback after testing. Restore `main_scene` to `res://scenes/main.tscn`.

- [ ] **Step 4: Commit**

```bash
git add scenes/race/race_screen.tscn scenes/race/race_screen.gd
git commit -m "feat: add RaceScreen integrating player, camera, HUD, and finish line"
```

---

### Task 7: Track Design with TileMapLayers

**Files:**
- Create: 4 TileMapLayer nodes in the RaceScreen scene (one per zone)
- Modify: `scenes/race/race_screen.tscn` (add tilemap layers and obstacle instances)

This is primarily an editor task. The plan provides the structure; the actual tile painting happens in Godot Editor.

- [ ] **Step 1: Set up TileSets in Godot Editor**

For each zone, create a TileSet resource that uses the zone's sprite sheets:

1. Open Godot Editor → create a new TileSet resource
2. Add the road tile as a texture source (e.g., `Summer_road (64 x 64).png`)
3. Add the details tile (e.g., `Summer_details (16 x 16).png`) — set tile size to 16x16, split into individual tiles
4. Add `Road_markings (16 x 16).png` and `Misc_props (16 x 16).png` similarly

Repeat for each zone's assets. You can use one TileSet with multiple sources, or separate TileSets per zone.

- [ ] **Step 2: Add TileMapLayer nodes to RaceScreen**

In the RaceScreen scene, under the `Track` node, add:

```
Track (Node2D)
├── SummerLayer (TileMapLayer)
│     tile_set: [summer TileSet]
│     y_sort_enabled: false
├── HighwayLayer (TileMapLayer)
│     tile_set: [highway TileSet]
├── DesertLayer (TileMapLayer)
│     tile_set: [desert TileSet]
└── WinterLayer (TileMapLayer)
      tile_set: [winter TileSet]
```

Each layer covers its Y-range of the track:
- Summer: y = 0 to y = -2000
- Highway: y = -2000 to y = -4000
- Desert: y = -4000 to y = -6000
- Winter: y = -6000 to y = -8000

- [ ] **Step 3: Paint the track**

In Godot Editor, select each TileMapLayer and paint:

1. **Road surface** — fill the center lanes (2-3 tiles wide) with road tiles for the full zone length
2. **Road markings** — place lane dividers from Road_markings along the center
3. **Side details** — paint environment details on the sides (trees, rocks, water, snow)
4. **Gas stations** — place each zone's gas station as a Sprite2D child of Track (not a tile — they're too large)
5. **Zone transitions** — mix tiles at boundaries for a gradual blend (e.g., last 5 rows of Summer use both Summer and Highway tiles)

The Highway zone is wider: use 3 road tiles wide (96px each = 288px) vs 2 for other zones (64px each = 128px, padded with roadside). Adjust `road_left` and `road_right` in `race_screen.gd` per zone.

- [ ] **Step 4: Place obstacles along the track**

Instance SoftObstacle and HardObstacle scenes as children of the Track node. Guidelines:

- **Summer (y: 0 to -2000):** Light obstacles. Mostly soft. 1 obstacle every ~200px. Introduce 1–2 NPC cars (hard) toward the end.
- **Highway (y: -2000 to -4000):** More NPC traffic (hard). Wider road gives more room to dodge. Mix of soft and hard.
- **Desert (y: -4000 to -6000):** Narrow road returns. Dense soft obstacles (debris). Regular NPC cars.
- **Winter (y: -6000 to -8000):** Hardest zone. Dense obstacles, tight spacing. Multiple NPC cars in quick succession.

Place each obstacle by dragging the scene instance into the editor at the desired position. Aim for roughly:
- 8–10 soft obstacles per zone
- 4–6 hard obstacles per zone (increasing toward Winter)

- [ ] **Step 5: Update road boundaries per zone in race_screen.gd**

Add zone-aware road boundary detection:

```gdscript
# In race_screen.gd, add to _process():
func _get_road_bounds(y_pos: float) -> Vector2:
	# Returns Vector2(left_edge, right_edge) based on zone
	if y_pos > -2000:  # Summer
		return Vector2(128.0, 256.0)  # 2 tiles of 64px centered
	elif y_pos > -4000:  # Highway
		return Vector2(48.0, 336.0)   # 3 tiles of 96px centered
	elif y_pos > -6000:  # Desert
		return Vector2(128.0, 256.0)
	else:  # Winter
		return Vector2(128.0, 256.0)
```

Update the off-road check in `_process()` to use this:

```gdscript
# Replace the static road_left/road_right with:
var bounds = _get_road_bounds(player.position.y)
var on_road = player.position.x > bounds.x and player.position.x < bounds.y
```

- [ ] **Step 6: Test the full track**

Run the RaceScreen with the temporary car/driver fallback. Drive the full track:
- Verify all 4 zones render with correct tiles
- Verify zone transitions look reasonable
- Verify obstacles appear and collisions work (soft = slow, hard = explode)
- Verify reaching the finish line triggers completion
- Verify off-road detection works per zone, especially the wider Highway

- [ ] **Step 7: Commit**

```bash
git add scenes/race/
git commit -m "feat: design 4-zone track with tilemap layers and placed obstacles"
```

---

### Task 8: Menu Screen

**Files:**
- Create: `scenes/menu/menu_screen.tscn`
- Create: `scenes/menu/menu_screen.gd`

- [ ] **Step 1: Create MenuScreen script**

```gdscript
# scenes/menu/menu_screen.gd
extends Control

signal start_pressed

var cars: Array[CarData] = []
var drivers: Array[DriverData] = []
var selected_car_index: int = 0
var selected_driver_index: int = 0

@onready var car_container: HBoxContainer = $VBoxContainer/CarSection/CarContainer
@onready var driver_container: HBoxContainer = $VBoxContainer/DriverSection/DriverContainer
@onready var perk_label: Label = $VBoxContainer/DriverSection/PerkLabel
@onready var start_button: Button = $VBoxContainer/StartButton

func _ready() -> void:
	# Load all car resources
	cars = [
		load("res://resources/cars/car_1.tres"),
		load("res://resources/cars/car_2.tres"),
		load("res://resources/cars/car_3.tres"),
		load("res://resources/cars/car_4.tres"),
	]
	# Load all driver resources
	drivers = [
		load("res://resources/drivers/carrot.tres"),
		load("res://resources/drivers/cherry.tres"),
		load("res://resources/drivers/cop.tres"),
		load("res://resources/drivers/lemon.tres"),
		load("res://resources/drivers/slime.tres"),
	]

	_build_car_buttons()
	_build_driver_buttons()
	_update_selection()

	start_button.pressed.connect(_on_start_pressed)

func _build_car_buttons() -> void:
	for i in cars.size():
		var btn = TextureButton.new()
		var texture = load(cars[i].sprite_path)
		btn.texture_normal = texture
		btn.custom_minimum_size = Vector2(48, 48)
		btn.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
		btn.pressed.connect(_on_car_selected.bind(i))
		car_container.add_child(btn)

func _build_driver_buttons() -> void:
	for i in drivers.size():
		var btn = TextureButton.new()
		var texture = load(drivers[i].icon_path)
		btn.texture_normal = texture
		btn.custom_minimum_size = Vector2(48, 48)
		btn.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
		btn.pressed.connect(_on_driver_selected.bind(i))
		driver_container.add_child(btn)

func _on_car_selected(index: int) -> void:
	selected_car_index = index
	_update_selection()

func _on_driver_selected(index: int) -> void:
	selected_driver_index = index
	_update_selection()

func _update_selection() -> void:
	# Highlight selected car
	for i in car_container.get_child_count():
		var btn = car_container.get_child(i)
		btn.modulate = Color.WHITE if i == selected_car_index else Color(0.5, 0.5, 0.5)

	# Highlight selected driver
	for i in driver_container.get_child_count():
		var btn = driver_container.get_child(i)
		btn.modulate = Color.WHITE if i == selected_driver_index else Color(0.5, 0.5, 0.5)

	# Update perk text
	perk_label.text = drivers[selected_driver_index].driver_name + " — " + drivers[selected_driver_index].perk_description

func _on_start_pressed() -> void:
	GameManager.selected_car = cars[selected_car_index]
	GameManager.selected_driver = drivers[selected_driver_index]
	start_pressed.emit()
```

- [ ] **Step 2: Create MenuScreen scene**

Build in Godot Editor. Structure:

```
MenuScreen (Control) with menu_screen.gd
  anchors: full rect
└── VBoxContainer
      anchor: center
      alignment: center
    ├── TitleLabel (Label)
    │     text: "PIA GAME"
    │     font_size: 32
    │     horizontal_alignment: CENTER
    ├── Spacer1 (Control, min_size.y = 20)
    ├── CarSection (VBoxContainer)
    │   ├── CarLabel (Label, text: "SELECT CAR")
    │   └── CarContainer (HBoxContainer)
    │         alignment: center
    │         [buttons created at runtime]
    ├── Spacer2 (Control, min_size.y = 20)
    ├── DriverSection (VBoxContainer)
    │   ├── DriverLabel (Label, text: "SELECT DRIVER")
    │   ├── DriverContainer (HBoxContainer)
    │   │     alignment: center
    │   │     [buttons created at runtime]
    │   └── PerkLabel (Label)
    │         horizontal_alignment: CENTER
    │         text: ""
    ├── Spacer3 (Control, min_size.y = 30)
    └── StartButton (Button)
          text: "START"
          custom_minimum_size: Vector2(120, 40)
```

- [ ] **Step 3: Verify menu screen**

Run the menu scene directly (F6 on `menu_screen.tscn`):
- 4 car sprites appear in a row, first one highlighted
- 5 driver icons appear in a row, first one highlighted
- Clicking a car/driver highlights it and dims others
- Perk text updates when driver changes
- START button is visible (pressing it emits signal — no navigation yet)

- [ ] **Step 4: Commit**

```bash
git add scenes/menu/menu_screen.tscn scenes/menu/menu_screen.gd
git commit -m "feat: add menu screen with car and driver selection"
```

---

### Task 9: Results Screen

**Files:**
- Create: `scenes/results/results_screen.tscn`
- Create: `scenes/results/results_screen.gd`

- [ ] **Step 1: Create ResultsScreen script**

```gdscript
# scenes/results/results_screen.gd
extends Control

signal play_again_pressed
signal retry_pressed

@onready var header_label: Label = $VBoxContainer/HeaderLabel
@onready var time_label: Label = $VBoxContainer/TimeLabel
@onready var leaderboard_list: VBoxContainer = $VBoxContainer/LeaderboardContainer
@onready var play_again_button: Button = $VBoxContainer/ButtonContainer/PlayAgainButton
@onready var retry_button: Button = $VBoxContainer/ButtonContainer/RetryButton

func _ready() -> void:
	play_again_button.pressed.connect(func(): play_again_pressed.emit())
	retry_button.pressed.connect(func(): retry_pressed.emit())

	# Display result
	if GameManager.last_race_finished:
		header_label.text = "FINISHED!"
		header_label.modulate = Color.GREEN
		time_label.text = _format_time(GameManager.last_race_time)
	else:
		header_label.text = "CRASHED!"
		header_label.modulate = Color.RED
		time_label.text = "DNF"

	# Build leaderboard
	_build_leaderboard()

func _build_leaderboard() -> void:
	# Clear existing entries
	for child in leaderboard_list.get_children():
		child.queue_free()

	if GameManager.leaderboard.is_empty():
		var empty_label = Label.new()
		empty_label.text = "No finished runs yet"
		empty_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		leaderboard_list.add_child(empty_label)
		return

	# Header row
	var header = _create_row("#", "Time", "Car", "Driver")
	header.modulate = Color(1, 1, 1, 0.6)
	leaderboard_list.add_child(header)

	# Entries (top 10)
	for i in min(GameManager.leaderboard.size(), 10):
		var entry = GameManager.leaderboard[i]
		var row = _create_row(
			str(i + 1),
			_format_time(entry["time"]),
			entry["car_name"],
			entry["driver_name"]
		)
		leaderboard_list.add_child(row)

func _create_row(rank: String, time: String, car: String, driver: String) -> HBoxContainer:
	var row = HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER

	var rank_label = Label.new()
	rank_label.text = rank
	rank_label.custom_minimum_size.x = 30
	row.add_child(rank_label)

	var time_label_entry = Label.new()
	time_label_entry.text = time
	time_label_entry.custom_minimum_size.x = 80
	row.add_child(time_label_entry)

	var car_label = Label.new()
	car_label.text = car
	car_label.custom_minimum_size.x = 90
	row.add_child(car_label)

	var driver_label = Label.new()
	driver_label.text = driver
	driver_label.custom_minimum_size.x = 60
	row.add_child(driver_label)

	return row

func _format_time(seconds: float) -> String:
	var minutes = int(seconds) / 60
	var secs = int(seconds) % 60
	var ms = int(seconds * 100) % 100
	return "%d:%02d.%02d" % [minutes, secs, ms]
```

- [ ] **Step 2: Create ResultsScreen scene**

Build in Godot Editor. Structure:

```
ResultsScreen (Control) with results_screen.gd
  anchors: full rect
└── VBoxContainer
      anchor: center
      alignment: center
    ├── HeaderLabel (Label)
    │     text: "FINISHED!"
    │     font_size: 28
    │     horizontal_alignment: CENTER
    ├── TimeLabel (Label)
    │     text: "0:00.00"
    │     font_size: 22
    │     horizontal_alignment: CENTER
    ├── Spacer (Control, min_size.y = 20)
    ├── LeaderboardTitle (Label, text: "LEADERBOARD")
    ├── LeaderboardContainer (VBoxContainer)
    │     [rows created at runtime]
    ├── Spacer2 (Control, min_size.y = 20)
    └── ButtonContainer (HBoxContainer)
          alignment: center
        ├── PlayAgainButton (Button, text: "PLAY AGAIN")
        └── RetryButton (Button, text: "RETRY")
```

- [ ] **Step 3: Verify results screen**

To test in isolation, temporarily set some leaderboard data in GameManager `_ready()`:

```gdscript
# Temporary in game_manager.gd _ready():
func _ready():
    last_race_finished = true
    last_race_time = 95.42
    add_leaderboard_entry(95.42, "Blue Runner", "Carrot")
    add_leaderboard_entry(102.15, "Red Rocket", "Slime")
```

Run `results_screen.tscn` (F6). Verify:
- "FINISHED!" header in green
- Time shows "1:35.42"
- Leaderboard shows 2 entries sorted by time
- Both buttons visible and clickable

Remove the temporary code after testing.

- [ ] **Step 4: Commit**

```bash
git add scenes/results/results_screen.tscn scenes/results/results_screen.gd
git commit -m "feat: add results screen with session leaderboard"
```

---

### Task 10: Main Scene — Screen Transitions

**Files:**
- Modify: `scenes/main.tscn`
- Modify: `scenes/main.gd`

- [ ] **Step 1: Rewrite Main script for screen management**

```gdscript
# scenes/main.gd
extends Node

var menu_screen_scene = preload("res://scenes/menu/menu_screen.tscn")
var race_screen_scene = preload("res://scenes/race/race_screen.tscn")
var results_screen_scene = preload("res://scenes/results/results_screen.tscn")

var current_screen: Node = null

func _ready() -> void:
	_show_menu()

func _clear_screen() -> void:
	if current_screen:
		current_screen.queue_free()
		current_screen = null

func _show_menu() -> void:
	_clear_screen()
	var menu = menu_screen_scene.instantiate()
	menu.start_pressed.connect(_on_start_race)
	add_child(menu)
	current_screen = menu

func _start_race() -> void:
	_clear_screen()
	var race = race_screen_scene.instantiate()
	race.race_finished.connect(_on_race_finished)
	race.race_failed.connect(_on_race_failed)
	add_child(race)
	current_screen = race

func _show_results() -> void:
	_clear_screen()
	var results = results_screen_scene.instantiate()
	results.play_again_pressed.connect(_on_play_again)
	results.retry_pressed.connect(_on_retry)
	add_child(results)
	current_screen = results

func _on_start_race() -> void:
	_start_race()

func _on_race_finished(time: float) -> void:
	GameManager.last_race_finished = true
	GameManager.last_race_time = time
	_show_results()

func _on_race_failed() -> void:
	GameManager.last_race_finished = false
	GameManager.last_race_time = 0.0
	_show_results()

func _on_play_again() -> void:
	_show_menu()

func _on_retry() -> void:
	_start_race()
```

- [ ] **Step 2: Update Main scene**

The `main.tscn` should be a bare Node with the script attached. Remove any child nodes left from testing:

```
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/main.gd" id="1"]

[node name="Main" type="Node"]
script = ExtResource("1")
```

- [ ] **Step 3: Full flow test**

Press F5 to run the project:

1. **Menu appears** → select a car and driver → press START
2. **Race starts** → drive with arrow keys → hit a hard obstacle OR reach finish line
3. **Results appear** → "FINISHED!" with time or "CRASHED!" with DNF → leaderboard shows entries
4. Press **RETRY** → same car/driver, race restarts
5. Finish again → leaderboard now has 2 entries
6. Press **PLAY AGAIN** → back to menu → select different car/driver → race again

Verify the full loop works end-to-end.

- [ ] **Step 4: Commit**

```bash
git add scenes/main.tscn scenes/main.gd
git commit -m "feat: implement screen transitions (menu → race → results → retry/menu)"
```

---

### Task 11: Polish & Tuning

**Files:**
- Modify: `scenes/race/player.gd` (tweak values)
- Modify: `resources/cars/*.tres` (tune stats)
- Modify: `resources/drivers/*.tres` (tune modifiers)
- Modify: `scenes/race/race_screen.gd` (road bounds refinement)

- [ ] **Step 1: Playtest and tune car stats**

Play through the full track with each car + the Slime (balanced) driver. Adjust stats in the `.tres` files so that:
- A full run takes ~2 minutes at moderate speed
- Each car feels different (Red = fast but punishing, Green = forgiving but slow, etc.)
- The min_speed crawl feels right (not too fast, not tediously slow)

Key tuning parameters in `player.gd`:
- `min_speed` — try 20–40
- `steer_speed` — try 120–180
- `friction` — try 80–120

Key tuning parameters in car `.tres` files:
- `max_speed` — try 250–350
- `acceleration` — try 150–280
- `braking` — try 300–500
- `offroad_handling` — try 0.3–0.8

- [ ] **Step 2: Tune obstacle placement and difficulty ramp**

Play through and adjust obstacle positions in the Godot Editor:
- Summer should feel approachable (wide gaps, few hard obstacles)
- Winter should feel intense (tight gaps, frequent NPC cars)
- No unavoidable obstacles — there must always be a path through
- Test at both high and low speeds

- [ ] **Step 3: Tune driver perk modifiers**

Each driver should make a noticeable difference:
- Carrot +Speed should let you hit ~15% higher top speed
- Cherry +Accel should feel snappy off the line
- Cop +Brake should let you stop almost instantly
- Lemon +Offroad should barely slow down off-road
- Slime should feel like a safe default

Adjust modifier values in the `.tres` files until they feel meaningful but not overpowered.

- [ ] **Step 4: Verify edge cases**

Test:
- What happens if you hold left/right into the screen edge? (Player should be clamped to viewport width)
- What happens at the very start (y=0) and finish (y=-8000)?
- Does the progress bar reach 100% at the finish line?
- Does the leaderboard sort correctly after 5+ runs?
- Does RETRY correctly reuse the same car/driver?

Add a player X-position clamp in `player.gd` `_physics_process()` if not already handled:

```gdscript
# After move_and_slide():
position.x = clamp(position.x, 8.0, 376.0)  # 8px margin from viewport edges
```

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "feat: tune car/driver stats, obstacle placement, and edge case handling"
```

---

### Task 12: Final Integration & Cleanup

**Files:**
- Modify: `scenes/race/race_screen.gd` (remove test fallbacks)
- Modify: `scripts/game_manager.gd` (remove test data)
- Modify: `CLAUDE.md` (update with final structure)

- [ ] **Step 1: Remove all temporary test code**

- Remove the temporary car/driver fallback in `race_screen.gd` `_ready()` if still present
- Remove any test data in `game_manager.gd` `_ready()`
- Ensure `main_scene` in `project.godot` points to `res://scenes/main.tscn`

- [ ] **Step 2: Update CLAUDE.md with final project structure**

Update the Project Structure and Development sections to reflect the final file layout and how to run/test the game.

- [ ] **Step 3: Full end-to-end verification**

Run the complete game from a clean state:
1. Launch via F5
2. Menu → select car 3 + driver Lemon → START
3. Complete the track → verify time is recorded → leaderboard shows 1 entry
4. RETRY → crash intentionally → verify "CRASHED!" and DNF
5. PLAY AGAIN → pick car 1 + driver Carrot → complete track
6. Verify leaderboard now shows 1 entry (only finished runs)
7. Close and reopen game → verify leaderboard is empty (session only)

- [ ] **Step 4: Commit**

```bash
git add -A
git commit -m "feat: final cleanup and integration for PiaGame v1"
```
