class_name PlayerIso
extends Node2D

signal stepped(distance: float)

var move_speed: float = 76.0
var target_pos: Vector2 = Vector2.ZERO
var has_target: bool = false
var facing: String = "s"
var flip_h: bool = false
var walk_timer: float = 0.0
var walk_frame: int = 0
var walk_bounds: Rect2 = Rect2(44, 240, 128, 120)
var iso_diamond_mode: bool = true
var diamond_center: Vector2 = Vector2(108, 296)
var diamond_rx: float = 66.0
var diamond_ry: float = 36.0
var input_enabled: bool = true
var zone_scale: float = 1.0
var is_talking: bool = false

const ISO_DYE_RAMPS := {
	"indigo": "violet",
	"crimson": "crimson",
	"brass": "gold",
	"silver": "cream",
	"rose": "burgundy",
}

const ISO_DYE_TINTS := {
	"indigo": Color(0.68, 0.78, 1.18),
	"crimson": Color(1.12, 0.78, 0.82),
	"brass": Color(1.10, 0.98, 0.76),
	"silver": Color(0.92, 0.96, 1.12),
	"rose": Color(1.18, 0.82, 0.96),
}

const ISO_DYE_SHADER := """
shader_type canvas_item;
uniform vec3 tint_col : source_color = vec3(1.0, 1.0, 1.0);
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (c.a < 0.05) {
		discard;
	}
	// Tint only the coat/torso region (UV.y > 0.44), keeping face & hair untouched
	if (UV.y > 0.44) {
		float luma = dot(c.rgb, vec3(0.299, 0.587, 0.114));
		if (luma > 0.09) {
			c.rgb = clamp(mix(c.rgb, c.rgb * tint_col, 0.78), 0.0, 1.0);
		}
	}
	COLOR = c;
}
"""

var _idle_t: float = 0.0
var _body_sp: Sprite2D
var _hat_sp: Sprite2D
var _iso_dye_mat: ShaderMaterial


func _ready() -> void:
	var sh := Shader.new()
	sh.code = ISO_DYE_SHADER
	_iso_dye_mat = ShaderMaterial.new()
	_iso_dye_mat.shader = sh

	_body_sp = Sprite2D.new()
	_body_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_body_sp.offset = Vector2(0, -46)
	add_child(_body_sp)

	_hat_sp = Sprite2D.new()
	_hat_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_hat_sp.offset = Vector2(0, -46)
	add_child(_hat_sp)

	refresh_appearance()
	GameState.state_changed.connect(refresh_appearance)


func set_talking(t: bool) -> void:
	if is_talking != t:
		is_talking = t
		refresh_appearance()


func set_bounds_diamond(center: Vector2, rx: float, ry: float) -> void:
	iso_diamond_mode = true
	diamond_center = center
	diamond_rx = rx
	diamond_ry = ry
	has_target = false
	position = _clamp_pos(position)


func set_bounds_rect(r: Rect2) -> void:
	iso_diamond_mode = false
	walk_bounds = r
	has_target = false
	position = _clamp_pos(position)


func set_walk_target(pos: Vector2) -> Vector2:
	target_pos = _clamp_pos(pos)
	has_target = true
	return target_pos


func _coat_ramp_for_id(coat_id: String) -> String:
	if coat_id == "":
		return ""
	if coat_id.find("patch") != -1:
		return "violet"
	if coat_id.find("opera") != -1 or coat_id.find("crimson") != -1 or coat_id.find("velvet") != -1:
		return "crimson"
	if coat_id.find("ringmaster") != -1 or coat_id.find("gilt") != -1 or coat_id.find("brass") != -1 or coat_id.find("gold") != -1 or coat_id.find("tailcoat") != -1:
		return "gold"
	if coat_id.find("amber") != -1 or coat_id.find("rust") != -1 or coat_id.find("autumn") != -1 or coat_id.find("lantern") != -1:
		return "amber"
	if coat_id.find("moon") != -1 or coat_id.find("cream") != -1 or coat_id.find("pierrot") != -1 or coat_id.find("lace") != -1:
		return "cream"
	if coat_id.find("violet") != -1 or coat_id.find("star") != -1 or coat_id.find("twilight") != -1 or coat_id.find("duster") != -1:
		return "violet"
	return "burgundy"


func refresh_appearance() -> void:
	var lk: Dictionary = GameState.look
	var eq: Dictionary = GameState.equipped
	var g := "f" if str(lk.get("gender", "female")) == "female" else "m"
	var b := int(lk.get("build", 1))
	var h := int(lk.get("height", 1))
	var coat_id := str(eq.get("coat", ""))
	var dye_id := str(GameState.coat_dye)
	var ramp := str(ISO_DYE_RAMPS.get(dye_id, "")) if dye_id != "original" else _coat_ramp_for_id(coat_id)

	var bp := ""
	var b_idx := clampi(b, 0, 4)
	if g == "f" and is_talking and ResourceLoader.exists("res://assets/iso/v2_player_f_talking.png"):
		bp = "res://assets/iso/v2_player_f_talking.png"
	elif g == "f" and facing == "s":
		if ramp != "":
			bp = "res://assets/iso/v2_player_f_b%d_%s_s_%d.png" % [b_idx, ramp, walk_frame]
		if bp == "" or not ResourceLoader.exists(bp):
			bp = "res://assets/iso/v2_player_f_b%d_s_%d.png" % [b_idx, walk_frame]
	if bp == "" or not ResourceLoader.exists(bp):
		if ramp != "":
			bp = "res://assets/iso/v2_player_%s_%s_%s_%d.png" % [g, ramp, facing, walk_frame]
		if bp == "" or not ResourceLoader.exists(bp):
			bp = "res://assets/iso/v2_player_%s_%s_%d.png" % [g, facing, walk_frame]
	_body_sp.texture = load(bp) if ResourceLoader.exists(bp) else null
	_body_sp.flip_h = flip_h
	if coat_id != "" and dye_id != "original" and ISO_DYE_TINTS.has(dye_id) and _iso_dye_mat != null:
		_iso_dye_mat.set_shader_parameter("tint_col", ISO_DYE_TINTS[dye_id])
		_body_sp.material = _iso_dye_mat
	else:
		_body_sp.material = null

	var hat_id := str(eq.get("hat", ""))
	var hp := ("res://assets/iso/v2_%s_%s.png" % [hat_id, facing]) if hat_id != "" else ""
	_hat_sp.texture = load(hp) if (hp != "" and ResourceLoader.exists(hp)) else null
	_hat_sp.flip_h = flip_h

	# ZERO aspect-ratio stretching! Builds use real sliced body figures; height uses uniform scale.
	var h_scale := 0.94 if h == 0 else (1.06 if h == 2 else 1.00)
	scale = Vector2(h_scale * zone_scale, h_scale * zone_scale)


func _process(delta: float) -> void:
	_idle_t += delta
	if not input_enabled:
		# Keep subtle breathing even while an overlay is open
		var br := 1.0 + sin(_idle_t * 2.1) * 0.013
		_body_sp.scale = Vector2(1.0, br)
		_hat_sp.scale = Vector2(1.0, br)
		return
	var dir := Vector2.ZERO
	if Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_A):
		dir.x -= 1.0
	if Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_D):
		dir.x += 1.0
	if Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_W):
		dir.y -= 1.0
	if Input.is_key_pressed(KEY_DOWN) or Input.is_key_pressed(KEY_S):
		dir.y += 1.0

	var move_step := Vector2.ZERO
	if dir.length_squared() > 0.01:
		has_target = false
		dir = dir.normalized()
		move_step = dir * move_speed * delta
	elif has_target:
		var diff := target_pos - position
		var dist := diff.length()
		if dist < 2.5:
			position = target_pos
			has_target = false
		else:
			dir = diff / dist
			move_step = dir * minf(dist, move_speed * delta)

	if move_step.length_squared() > 0.0001:
		var prev := position
		var next_p := _clamp_pos(position + move_step)
		position = next_p
		var moved := position.distance_to(prev)
		if moved > 0.05:
			stepped.emit(moved)
		else:
			has_target = false
		if absf(dir.x) > absf(dir.y):
			facing = "e"
			flip_h = dir.x < 0.0
		else:
			flip_h = false
			facing = "n" if dir.y < 0.0 else "s"
		walk_timer += delta
		if walk_timer >= 0.16:
			walk_timer = 0.0
			walk_frame = 1 if walk_frame != 1 else 2
			refresh_appearance()
		_body_sp.scale = Vector2.ONE
		_hat_sp.scale = Vector2.ONE
	else:
		if walk_frame != 0:
			walk_frame = 0
			refresh_appearance()
		# Gentle procedural idle breathing
		var breath := 1.0 + sin(_idle_t * 2.1) * 0.014
		_body_sp.scale = Vector2(1.0, breath)
		_hat_sp.scale = Vector2(1.0, breath)


func _clamp_pos(p: Vector2) -> Vector2:
	if iso_diamond_mode:
		var dx := (p.x - diamond_center.x) / diamond_rx
		var dy := (p.y - diamond_center.y) / diamond_ry
		var s := absf(dx) + absf(dy)
		if s > 1.0:
			var ax := absf(dx)
			var ay := absf(dy)
			var excess := (ax + ay - 1.0) * 0.5
			var px := maxf(0.0, ax - excess)
			var py := maxf(0.0, ay - excess)
			var ps := px + py
			if ps > 1.0:
				px /= ps
				py /= ps
			dx = px * signf(dx)
			dy = py * signf(dy)
			return Vector2(diamond_center.x + dx * diamond_rx, diamond_center.y + dy * diamond_ry)
		return p
	return Vector2(
		clampf(p.x, walk_bounds.position.x, walk_bounds.end.x),
		clampf(p.y, walk_bounds.position.y, walk_bounds.end.y)
	)
