extends CharacterBody2D

signal exploded
signal finished

# --- Stats (set by RaceScreen from GameManager) ---
var max_speed: float = 100.0
var acceleration_force: float = 65.0
var braking_force: float = 130.0
var offroad_handling: float = 0.5

# --- Movement state ---
var forward_speed: float = 0.0
var steer_speed: float = 50.0
var min_speed: float = 10.0
var friction: float = 35.0
var is_on_road: bool = true
var is_alive: bool = true

# --- Hit feedback ---
var hit_flash_timer: float = 0.0

# --- Particles ---
var wheel_left: CPUParticles2D
var wheel_right: CPUParticles2D
var offroad_left: CPUParticles2D
var offroad_right: CPUParticles2D
var zone_color: Color = Color(0.3, 0.6, 0.2)  # set by RaceScreen per zone

func _ready() -> void:
	wheel_left = _create_wheel_particles(Vector2(-4, 8))
	wheel_right = _create_wheel_particles(Vector2(4, 8))
	offroad_left = _create_offroad_particles(Vector2(-4, 8))
	offroad_right = _create_offroad_particles(Vector2(4, 8))

func _create_wheel_particles(pos: Vector2) -> CPUParticles2D:
	var p = CPUParticles2D.new()
	p.z_index = -1
	p.emitting = true
	p.amount = 8
	p.lifetime = 0.25
	p.position = pos
	p.direction = Vector2(0, 1)
	p.spread = 10.0
	p.initial_velocity_min = 5.0
	p.initial_velocity_max = 15.0
	p.gravity = Vector2.ZERO
	p.scale_amount_min = 0.3
	p.scale_amount_max = 0.8
	p.color = Color(0.7, 0.7, 0.7, 0.3)
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 1.0
	add_child(p)
	return p

func _create_offroad_particles(pos: Vector2) -> CPUParticles2D:
	var p = CPUParticles2D.new()
	p.z_index = -1
	p.emitting = false
	p.amount = 12
	p.lifetime = 0.4
	p.position = pos
	p.direction = Vector2(0, 1)
	p.spread = 25.0
	p.initial_velocity_min = 8.0
	p.initial_velocity_max = 25.0
	p.gravity = Vector2(0, 10)
	p.scale_amount_min = 0.4
	p.scale_amount_max = 1.2
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 1.5
	add_child(p)
	return p

func setup(car: CarData, driver: DriverData) -> void:
	max_speed = car.max_speed + driver.max_speed_modifier
	acceleration_force = car.acceleration + driver.acceleration_modifier
	braking_force = car.braking + driver.braking_modifier
	offroad_handling = clamp(car.offroad_handling + driver.offroad_handling_modifier, 0.0, 1.0)
	var texture = load(car.sprite_path)
	if texture:
		$Sprite2D.texture = texture
		# Scale sprite so the car is ~16px wide in-game regardless of source image size
		var target_width: float = 16.0
		var scale_factor: float = target_width / texture.get_width()
		$Sprite2D.scale = Vector2(scale_factor, scale_factor)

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

	# --- Update particles ---
	var speed_ratio: float = forward_speed / max_speed if max_speed > 0 else 0.0

	# Wheel dust: tiny particles behind each rear wheel, more visible at speed
	for wp in [wheel_left, wheel_right]:
		wp.speed_scale = 0.3 + speed_ratio * 2.0
		wp.initial_velocity_min = 5.0 + speed_ratio * 15.0
		wp.initial_velocity_max = 15.0 + speed_ratio * 30.0
		wp.color = Color(0.7, 0.7, 0.7, speed_ratio * 0.5)

	# Off-road: terrain-colored spray from each wheel
	for op in [offroad_left, offroad_right]:
		if not is_on_road:
			op.emitting = true
			op.color = Color(zone_color.r, zone_color.g, zone_color.b, 0.5 + speed_ratio * 0.4)
			op.speed_scale = 0.5 + speed_ratio * 2.0
			op.initial_velocity_min = 8.0 + speed_ratio * 20.0
			op.initial_velocity_max = 25.0 + speed_ratio * 35.0
		else:
			op.emitting = false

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
