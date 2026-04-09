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
