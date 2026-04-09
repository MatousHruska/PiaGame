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
	cars = [
		load("res://resources/cars/car_1.tres"),
		load("res://resources/cars/car_2.tres"),
		load("res://resources/cars/car_3.tres"),
		load("res://resources/cars/car_4.tres"),
	]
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
	for i in car_container.get_child_count():
		var btn = car_container.get_child(i)
		btn.modulate = Color.WHITE if i == selected_car_index else Color(0.5, 0.5, 0.5)

	for i in driver_container.get_child_count():
		var btn = driver_container.get_child(i)
		btn.modulate = Color.WHITE if i == selected_driver_index else Color(0.5, 0.5, 0.5)

	perk_label.text = drivers[selected_driver_index].driver_name + " — " + drivers[selected_driver_index].perk_description

func _on_start_pressed() -> void:
	GameManager.selected_car = cars[selected_car_index]
	GameManager.selected_driver = drivers[selected_driver_index]
	start_pressed.emit()
