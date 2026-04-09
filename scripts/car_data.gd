class_name CarData
extends Resource

@export var car_name: String = ""
@export var sprite_path: String = ""

@export_group("Stats")
@export var max_speed: float = 300.0
@export var acceleration: float = 200.0
@export var braking: float = 400.0
@export var offroad_handling: float = 0.5  # 0.0 = full penalty, 1.0 = no penalty
