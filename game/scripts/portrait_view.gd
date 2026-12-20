class_name PortraitView
extends Control

const DYE_PALETTES := {
	"indigo":  [Color(0.08, 0.10, 0.28), Color(0.22, 0.29, 0.58), Color(0.56, 0.68, 0.92)],
	"crimson": [Color(0.22, 0.05, 0.10), Color(0.56, 0.15, 0.24), Color(0.88, 0.42, 0.46)],
	"brass":   [Color(0.22, 0.15, 0.06), Color(0.62, 0.46, 0.20), Color(0.95, 0.82, 0.48)],
	"silver":  [Color(0.18, 0.20, 0.28), Color(0.54, 0.58, 0.70), Color(0.86, 0.90, 0.96)],
	"rose":    [Color(0.26, 0.11, 0.18), Color(0.68, 0.34, 0.46), Color(0.94, 0.68, 0.74)],
}

const HEAD_ACCESSORIES := ["acc_monocle", "acc_moth_pin"]

const DYE_SHADER_CODE := """
shader_type canvas_item;
uniform vec3 dark_col : source_color = vec3(0.08, 0.10, 0.28);
uniform vec3 mid_col : source_color = vec3(0.22, 0.29, 0.58);
uniform vec3 light_col : source_color = vec3(0.56, 0.68, 0.92);
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (c.a < 0.05) {
		discard;
	}
	float luma = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	if (luma < 0.085) {
		COLOR = c;
	} else {
		float t = clamp((luma - 0.085) / 0.76, 0.0, 1.0);
		vec3 dyed = t < 0.52
			? mix(dark_col, mid_col, t / 0.52)
			: mix(mid_col, light_col, (t - 0.52) / 0.48);
		float hi = smoothstep(0.76, 0.95, luma);
		dyed = mix(dyed, c.rgb, hi * 0.45);
		COLOR = vec4(dyed, c.a);
	}
}
"""

var _stage: Control
var _layers: Dictionary = {}
var _npc_tex: TextureRect
var _dye_mat: ShaderMaterial


func _ready() -> void:
	custom_minimum_size = Vector2(84, 112)
	clip_contents = true

	var sh := Shader.new()
	sh.code = DYE_SHADER_CODE
	_dye_mat = ShaderMaterial.new()
	_dye_mat.shader = sh

	_stage = Control.new()
	_stage.set_anchors_preset(Control.PRESET_FULL_RECT)
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_stage)

	for lname in ["hair_back", "torso", "bust", "head", "expr", "hair_tint", "coat", "acc_body", "makeup", "hair_front", "acc_head", "hat"]:
		var tr := TextureRect.new()
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.set_anchors_preset(Control.PRESET_FULL_RECT)
		tr.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_stage.add_child(tr)
		_layers[lname] = tr

	_npc_tex = TextureRect.new()
	_npc_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_npc_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_npc_tex.set_anchors_preset(Control.PRESET_FULL_RECT)
	_npc_tex.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_npc_tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_npc_tex.visible = false
	add_child(_npc_tex)


func show_player() -> void:
	_npc_tex.visible = false
	_stage.visible = true
	var lk: Dictionary = GameState.look
	var eq: Dictionary = GameState.equipped
	var g := "f" if str(lk.get("gender", "female")) == "female" else "m"
	var b := clampi(int(lk.get("build", 3)), 0, 4)
	var h := clampi(int(lk.get("height", 1)), 0, 2)
	var r := clampi(int(lk.get("ratio", 1)), 0, 3)
	var t := clampi(int(lk.get("tone", 0)), 0, 2)
	var hs := int(lk.get("hair", 0))
	var hc := clampi(int(lk.get("hair_color", 0)), 0, 7)
	var mk := int(lk.get("makeup", 0))
	var dem := GameState.get_demeanor()

	# ZERO scale stretching! Height changes genuine portrait camera framing only.
	_stage.scale = Vector2.ONE
	_stage.position = Vector2(0.0, 6.0 if h == 0 else (-5.0 if h == 2 else 0.0))

	for lname in _layers.keys():
		var tr: TextureRect = _layers[lname]
		tr.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR if g == "f" else CanvasItem.TEXTURE_FILTER_NEAREST
		tr.texture = null
		tr.modulate = Color.WHITE

	var coat_id := str(eq.get("coat", ""))
	var dye_id := str(GameState.coat_dye)
	var hat_id := str(eq.get("hat", ""))
	var acc_id := str(eq.get("accessory", ""))

	if g == "f":
		# High-Resolution 480x640 unified 3/4 gothic pixel-art model
		var tone_mod := Color.WHITE
		if t == 1:
			tone_mod = Color(1.04, 0.99, 0.94)
		elif t == 2:
			tone_mod = Color(0.93, 0.97, 1.06)
		_stage.modulate = tone_mod

		_set_layer("torso", "res://assets/portrait_hr/hr_f_b%d.png" % b)
		if r == 0:
			_set_layer("bust", "res://assets/portrait_hr/hr_bust_subtle_b%d.png" % b)
		elif r == 3:
			_set_layer("bust", "res://assets/portrait_hr/hr_bust_dramatic_b%d.png" % b)
		else:
			_set_layer("bust", "")

		if dem == "cozy" or dem == "joyful":
			_set_layer("expr", "res://assets/portrait_hr/hr_expr_cozy_b%d.png" % b)
		elif dem == "bold" or dem == "fierce":
			_set_layer("expr", "res://assets/portrait_hr/hr_expr_bold_b%d.png" % b)
		elif dem == "dreamy":
			_set_layer("expr", "res://assets/portrait_hr/hr_expr_dreamy_b%d.png" % b)
		else:
			_set_layer("expr", "")

		if hc > 0:
			_set_layer("hair_tint", "res://assets/portrait_hr/hr_hair_b%d_hc%d.png" % [b, hc])
		else:
			_set_layer("hair_tint", "")

		if coat_id != "":
			var hr_c := "res://assets/portrait_hr/hr_%s.png" % coat_id
			_set_layer("coat", hr_c if ResourceLoader.exists(hr_c) else "res://assets/portrait_hr/hr_coat_opera.png")
		if hat_id != "":
			_set_layer("hat", "res://assets/portrait_hr/hr_hat_starlight_crown.png")
	else:
		_stage.modulate = Color.WHITE
		var m_dem := dem if ["wistful", "cozy", "dreamy", "bold"].has(dem) else "wistful"
		_set_layer("hair_back", "res://assets/portrait/hair_back_%d_%d_m.png" % [hs, hc])
		_set_layer("head", "res://assets/portrait/base_m_t%d.png" % t)
		_set_layer("expr", "res://assets/portrait/expr_%s_m_t%d.png" % [m_dem, t])
		_set_layer("hair_front", "res://assets/portrait/hair_front_%d_%d_m.png" % [hs, hc])
		_set_layer("makeup", "res://assets/portrait/makeup_%d_m.png" % mk)
		if coat_id != "":
			var use_dye := (coat_id == "coat_patchwork" and dye_id != "original")
			_set_layer("coat", "res://assets/portrait/%s%s_m.png" % [coat_id, "_dye" if use_dye else ""])
		if acc_id != "" and HEAD_ACCESSORIES.has(acc_id):
			_set_layer("acc_head", "res://assets/portrait/%s_m.png" % acc_id)
		elif acc_id != "":
			_set_layer("acc_body", "res://assets/portrait/%s_m.png" % acc_id)
		if hat_id != "":
			_set_layer("hat", "res://assets/portrait/%s_m.png" % hat_id)

	var coat_tr: TextureRect = _layers["coat"]
	if coat_id != "" and dye_id != "original" and DYE_PALETTES.has(dye_id) and _dye_mat != null:
		var cols: Array = DYE_PALETTES[dye_id]
		_dye_mat.set_shader_parameter("dark_col", cols[0])
		_dye_mat.set_shader_parameter("mid_col", cols[1])
		_dye_mat.set_shader_parameter("light_col", cols[2])
		coat_tr.material = _dye_mat
	else:
		coat_tr.material = null


func show_npc(npc_id: String) -> void:
	_stage.visible = false
	_npc_tex.visible = true
	var p := "res://assets/npc/%s_portrait.png" % npc_id
	_npc_tex.texture = load(p) if ResourceLoader.exists(p) else null


func _set_layer(lname: String, path: String) -> void:
	var tr: TextureRect = _layers[lname]
	if path != "" and ResourceLoader.exists(path):
		tr.texture = load(path)
	else:
		tr.texture = null
