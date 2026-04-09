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
