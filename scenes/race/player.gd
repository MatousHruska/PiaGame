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
	var texture = load(car.sprite_path)
	if texture:
		$Sprite2D.texture = texture

func _physics_process(delta: float) -> void:
	if not is_alive:
		return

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

	var lateral: float = 0.0
	if Input.is_action_pressed("steer_left"):
		lateral = -steer_speed
	elif Input.is_action_pressed("steer_right"):
		lateral = steer_speed

	velocity = Vector2(lateral, -forward_speed)
	move_and_slide()

	# Clamp X position to viewport (dynamic for expanded viewports)
	var vp_width = get_viewport().get_visible_rect().size.x
	position.x = clamp(position.x, 8.0, vp_width - 8.0)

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
