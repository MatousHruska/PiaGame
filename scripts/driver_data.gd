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
