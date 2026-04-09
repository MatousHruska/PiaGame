extends Node

# --- Selected loadout ---
var selected_car: Resource = null
var selected_driver: Resource = null

# --- Leaderboard (session only) ---
var leaderboard: Array[Dictionary] = []

# --- Race result ---
var last_race_finished: bool = false
var last_race_time: float = 0.0

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_fullscreen"):
		if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MAXIMIZED)
		else:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)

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
