# scenes/race/race_screen.gd
extends Node2D

signal race_finished(time: float)
signal race_failed

@onready var player: CharacterBody2D = $Player
@onready var camera: Camera2D = $Camera2D
@onready var hud: CanvasLayer = $HUD
@onready var finish_line: Area2D = $FinishLine
@onready var track: Node2D = $Track

var soft_obstacle_scene: PackedScene = preload("res://scenes/race/soft_obstacle.tscn")
var hard_obstacle_scene: PackedScene = preload("res://scenes/race/hard_obstacle.tscn")

var race_time: float = 0.0
var race_active: bool = false
var track_length: float = 8000.0  # total Y distance of track (negative direction)
var road_center_x: float = 192.0  # road is always centered at this world X

# --- Camera ---
var camera_base_offset: float = 60.0   # car sits this many px below screen center
var camera_speed_offset: float = 0.0   # dynamic offset based on speed
var camera_speed_offset_max: float = 15.0  # max additional look-ahead at top speed
var camera_ease_speed: float = 3.0     # how fast camera eases toward target

func _ready() -> void:
	# Development fallback: allows running RaceScreen directly without menu
	if GameManager.selected_car == null:
		GameManager.selected_car = load("res://resources/cars/car_1.tres")
		GameManager.selected_driver = load("res://resources/drivers/slime.tres")

	_spawn_obstacles_from_ldtk()
	player.setup(GameManager.selected_car, GameManager.selected_driver)
	player.exploded.connect(_on_player_exploded)
	player.finished.connect(_on_player_finished)
	finish_line.body_entered.connect(_on_finish_line_entered)
	race_active = true

func _process(delta: float) -> void:
	if not race_active:
		return

	race_time += delta

	# Camera: car sits near bottom of screen, look-ahead increases with speed
	var speed_ratio: float = player.forward_speed / player.max_speed if player.max_speed > 0 else 0.0
	var target_offset: float = camera_base_offset + speed_ratio * camera_speed_offset_max
	camera_speed_offset = lerp(camera_speed_offset, target_offset, camera_ease_speed * delta)
	camera.position = Vector2(road_center_x, player.position.y - camera_speed_offset)

	# Update HUD
	hud.update_speed(player.forward_speed)
	var progress = 1.0 - (player.position.y / -track_length)
	hud.update_progress(clamp(progress, 0.0, 1.0))

	# Zone color for off-road particles
	player.zone_color = _get_zone_color(player.position.y)

	# Off-road detection
	var bounds = _get_road_bounds(player.position.y)
	var on_road = player.position.x > bounds.x and player.position.x < bounds.y
	player.is_on_road = on_road
	if not on_road:
		var road_center = (bounds.x + bounds.y) / 2.0
		var dir = sign(road_center - player.position.x)
		hud.show_offroad_arrow(true, 0.0 if dir > 0 else PI)
	else:
		hud.show_offroad_arrow(false, 0.0)

func _get_road_bounds(y_pos: float) -> Vector2:
	# Returns Vector2(left_edge, right_edge) based on current zone
	# Road center is at x=192. Standard road = 64px wide, Highway = 96px wide.
	# LDtk track is offset by Track.position.y = -8000
	if y_pos > -2000:  # Summer (road 64px: x=160-224)
		return Vector2(160.0, 224.0)
	elif y_pos > -4000:  # Highway (road 96px: x=144-240)
		return Vector2(144.0, 240.0)
	elif y_pos > -6000:  # Desert (road 64px: x=160-224)
		return Vector2(160.0, 224.0)
	else:  # Winter (road 64px: x=160-224)
		return Vector2(160.0, 224.0)

func _get_zone_color(y_pos: float) -> Color:
	if y_pos > -2000:  # Summer
		return Color(0.3, 0.65, 0.2)    # green grass
	elif y_pos > -4000:  # Highway
		return Color(0.35, 0.55, 0.75)  # blue-gray water/concrete
	elif y_pos > -6000:  # Desert
		return Color(0.76, 0.64, 0.35)  # sandy tan
	else:  # Winter
		return Color(0.9, 0.92, 0.95)   # white snow

func _spawn_obstacles_from_ldtk() -> void:
	# Walk the imported LDtk scene tree looking for entity markers
	# and replace them with actual obstacle scenes.
	# The LDtk importer creates nodes with metadata or specific naming.
	var entities_to_process: Array[Node] = []
	_collect_ldtk_entities(track, entities_to_process)

	for entity in entities_to_process:
		var obstacle_scene: PackedScene = null
		var entity_id: String = entity.name

		# The LDtk importer names entities based on their identifier
		if "SoftObstacle" in entity_id:
			obstacle_scene = soft_obstacle_scene
		elif "HardObstacle" in entity_id:
			obstacle_scene = hard_obstacle_scene

		if obstacle_scene:
			var obstacle = obstacle_scene.instantiate()
			obstacle.global_position = entity.global_position
			track.add_child(obstacle)
			entity.queue_free()

func _collect_ldtk_entities(node: Node, result: Array[Node]) -> void:
	for child in node.get_children():
		# Check if this is an LDtk entity (by name pattern or metadata)
		if "SoftObstacle" in child.name or "HardObstacle" in child.name:
			result.append(child)
		else:
			_collect_ldtk_entities(child, result)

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
