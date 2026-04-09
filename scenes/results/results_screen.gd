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

	if GameManager.last_race_finished:
		header_label.text = "FINISHED!"
		header_label.modulate = Color.GREEN
		time_label.text = _format_time(GameManager.last_race_time)
	else:
		header_label.text = "CRASHED!"
		header_label.modulate = Color.RED
		time_label.text = "DNF"

	_build_leaderboard()

func _build_leaderboard() -> void:
	for child in leaderboard_list.get_children():
		child.queue_free()

	if GameManager.leaderboard.is_empty():
		var empty_label = Label.new()
		empty_label.text = "No finished runs yet"
		empty_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		leaderboard_list.add_child(empty_label)
		return

	var header = _create_row("#", "Time", "Car", "Driver")
	header.modulate = Color(1, 1, 1, 0.6)
	leaderboard_list.add_child(header)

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
