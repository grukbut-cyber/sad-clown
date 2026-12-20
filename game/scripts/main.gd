extends Node2D

const VIEW_W := 216
const VIEW_H := 468

# World nodes
var world_root: Node2D
var bg_sprite: Sprite2D
var decor_sprites: Dictionary = {}
var lantern_sprite: Sprite2D
var lantern_glow: Sprite2D
var door_sprite: Sprite2D
var gold_motes: CPUParticles2D
var ambient_layer: Node2D
var _ambient_glows: Array = []
var _npc_sprites: Array = []
var _ambient_t: float = 0.0
var props_layer: Node2D
var player: PlayerIso
var cam: Camera2D
var tap_ripple: Node2D
var _ripple_pos: Vector2 = Vector2.ZERO
var _ripple_t: float = 1.0

# Audio (v0.4 dual BGM + extra tactile SFX)
var bgm_player: AudioStreamPlayer
var _bgm_streams: Dictionary = {}
var _current_bgm_key: String = ""
var sfx_players: Array = []
var _sfx_idx: int = 0
var _sfx_streams: Dictionary = {}
var _audio_started: bool = false
var _step_sfx_accum: float = 0.0

# Interactive hotspots in active zone: Array of {rect: Rect2, label: String, action: Callable}
var hotspots: Array = []
var midway_step_accum: float = 0.0
var encounter_cooldown: float = 0.0
var last_encounter_id: String = ""

# UI layer
var ui_layer: CanvasLayer
var color_scheme_layer: CanvasLayer
var color_scheme_rect: ColorRect
var color_scheme_mat: ShaderMaterial
var hud_root: Control
var zone_label: Label
var token_label: Label
var mute_btn: Button
var decor_btn: Button
var toast_panel: PanelContainer
var toast_label: Label
var toast_timer: float = 0.0

# Overlays
var creator_overlay: Control
var dialogue_overlay: Control
var wardrobe_overlay: Control
var decorate_overlay: Control
var map_overlay: Control
var tutorial_overlay: Control
var guide_overlay: Control
var journal_overlay: Control
var minigame_overlay: Control
var title_overlay: Control
var stage_show_overlay: Control
var postcard_overlay: Control
var rest_overlay: Control
var companion_overlay: Control
var gramophone_overlay: Control
var keepsake_wall_overlay: Control
var gala_overlay: Control
var curtain_call_overlay: Control
var transition_rect: ColorRect

# v0.5 Companion, Weather FX, Gramophone, Keepsake Wall & Starlight Gala sub-state
var companion_sprite: Sprite2D
var _comp_pos: Vector2 = Vector2(72, 326)
var _comp_hop: float = 0.0
var _comp_pet_idx: int = 0
var _comp_sparkle: Node2D
var _comp_sparkle_t: float = 0.0
# v0.8 Companions Everywhere, zone ambience & Circus Scrapbook
var _comp_last_player: Vector2 = Vector2.ZERO
var _comp_trail_dir: Vector2 = Vector2(0, 1)
var _comp_moving_t: float = 0.0
var _comp_react_t: float = 0.0
var _comp_react_kind: String = ""
var _comp_bubble: Node2D
var _comp_bubble_text: String = ""
var _comp_zone_pet_idx: int = 0
var _comp_last_zone: String = ""
var zone_ambience_fx: Node2D
var _stamp_check_t: float = 0.0
var _qa_companion_taps: int = 0
var weather_fx: Node2D
var _companion_list: VBoxContainer
var _gram_list: VBoxContainer
var _kw_list: VBoxContainer
var _kw_summary_lbl: Label
var _gala_beat_idx: int = 0
var _gala_title_lbl: Label
var _gala_body_lbl: Label
var _gala_speakers_hb: HBoxContainer
var _gala_portrait: PortraitView
var _gala_btn: Button
var _gala_curtain_btn: Button
var _gala_replay_mode: bool = false
var _fade_alpha: float = 0.0

# Journal sub-state
var _journal_tab: String = "bonds"
var _journal_tab_btns: Dictionary = {}
var _journal_list: VBoxContainer

# Mini-game sub-state (Lantern Ring Toss + Midnight Tarot)
var _mg_mode: String = "toss"
var _mg_tab_btns: Dictionary = {}
var _mg_toss_root: VBoxContainer
var _mg_tarot_root: VBoxContainer
var _toss_arena: Control
var _toss_cursor: float = 0.5
var _toss_dir: float = 1.0
var _toss_speed: float = 1.15
var _toss_active: bool = false
var _toss_left: int = 3
var _toss_score: int = 0
var _toss_result_lbl: Label
var _toss_info_lbl: Label
var _toss_btn: Button
var _toss_ring_anim: float = 0.0
var _toss_ring_x: float = 0.5
var _toss_last_hit: String = ""
var _tarot_drawn: bool = false
var _tarot_title_lbl: Label
var _tarot_desc_lbl: Label
var _tarot_cards_hb: HBoxContainer
var _tarot_again_btn: Button

# Tutorial sub-state
var _tut_step: int = 0
var _tut_title_lbl: Label
var _tut_body_lbl: Label
var _tut_step_lbl: Label
var _tut_next_btn: Button
var _tut_prev_btn: Button

# Guide sub-state
var _guide_stats_box: VBoxContainer

# Wardrobe/Shop sub-state
var ws_tab: String = "wardrobe"
var ws_slot: String = "all"
var ws_portrait: PortraitView
var ws_stats_box: VBoxContainer
var ws_list_box: VBoxContainer
var ws_token_lbl: Label

# Dialogue sub-state
var active_encounter: Dictionary = {}
var diag_resolved: bool = false
var _diag_gift_btn: Button
var _diag_gift_picker_open: bool = false

# Title Screen sub-state
var _title_continue_btn: Button
var _title_new_btn: Button
var _title_confirm_hb: HBoxContainer
var _title_snd_btn: Button
var _title_theme_btn: Button

# Rest / Night-Cycle sub-state
var _rest_title_lbl: Label
var _rest_body_lbl: Label
var _rest_btn: Button

# Journal header ref
var _journal_title_lbl: Label

# Stage Show sub-state
var _show_portrait: PortraitView
var _show_title_lbl: Label
var _show_body_lbl: Label
var _show_actions_box: VBoxContainer
var _show_act: Dictionary = {}
var _show_beat: int = 0

# Postcard Photo Mode sub-state
var _pc_bg: TextureRect
var _pc_portrait: PortraitView
var _pc_caption_lbl: Label
var _pc_scene_lbl: Label
var _pc_controls_bar: Control
var _pc_ui_hidden: bool = false
var _pc_scene_idx: int = 3
const POSTCARD_SCENES := [
	{"id": "home_cart", "name": "HOME CART", "tex": "res://assets/env/cart_bg.png"},
	{"id": "midway", "name": "LANTERN MIDWAY", "tex": "res://assets/env/midway_bg.png"},
	{"id": "fortune_tent", "name": "VELVET TENT", "tex": "res://assets/env/fortune_tent.png"},
	{"id": "big_top", "name": "MOONLIT BIG TOP", "tex": "res://assets/env/big_top.png"},
	{"id": "station", "name": "STARLIT STATION", "tex": "res://assets/env/station.png"},
]

# v0.6 Starlit Station overlays & sub-state
var map_btn: Button
var notice_board_overlay: Control
var _nb_progress_lbl: Label
var _nb_list_box: VBoxContainer
var postbox_overlay: Control
var _pb_selected_idx: int = 0
var _pb_portrait_tex: TextureRect
var _pb_from_lbl: Label
var _pb_subject_lbl: Label
var _pb_body_lbl: Label
var _pb_enclosure_lbl: Label
var _pb_collect_btn: Button
var _pb_archive_box: VBoxContainer
var banter_overlay: Control
var _bn_title_lbl: Label
var _bn_port_a_panel: PanelContainer
var _bn_port_b_panel: PanelContainer
var _bn_port_a_tex: TextureRect
var _bn_port_b_tex: TextureRect
var _bn_name_a_lbl: Label
var _bn_name_b_lbl: Label
var _bn_speaker_lbl: Label
var _bn_body_lbl: Label
var _bn_actions_box: VBoxContainer
var _bn_scene: Dictionary = {}
var _bn_step: int = 0
var _bn_finished: bool = false

# v0.7 Midnight Music Box Mini-Game overlay & sub-state
var music_box_overlay: Control
var _mb_round_lbl: Label
var _mb_status_lbl: Label
var _mb_bell_btns: Array = []
var _mb_bell_flashes: Array = [0.0, 0.0, 0.0, 0.0]
var _mb_action_btn: Button
var _mb_replay_btn: Button
var _mb_round: int = 1
var _mb_seq: Array = []
var _mb_player_pos: int = 0
var _mb_phase: String = "idle" # "demo", "input", "mistake", "round_win", "all_win"
var _mb_demo_idx: int = 0
var _mb_demo_timer: float = 0.0
var _mb_rounds_cleared: int = 0
var _mb_reward_claimed: bool = false


func _ready() -> void:
	_build_audio()
	_build_world()
	_build_ui()
	_build_color_scheme_filter()
	GameState.state_changed.connect(_on_state_changed)
	GameState.toast_requested.connect(show_toast)
	_sync_legacy_keepsakes()
	load_zone(GameState.current_zone, false)
	_refresh_hud()
	open_title_screen()
	_setup_qa_bridge()


func _process(delta: float) -> void:
	if encounter_cooldown > 0.0:
		encounter_cooldown = maxf(0.0, encounter_cooldown - delta)
	if toast_timer > 0.0:
		toast_timer -= delta
		if toast_timer <= 0.0 and toast_panel:
			toast_panel.visible = false
	if _ripple_t < 1.0 and tap_ripple:
		_ripple_t = minf(1.0, _ripple_t + delta * 2.4)
		tap_ripple.queue_redraw()
	_ambient_t += delta
	# Gentle procedural idle breathing on NPC sprites
	for item in _npc_sprites:
		var sp: Sprite2D = item["sp"]
		if is_instance_valid(sp):
			var bs: Vector2 = item["base_scale"]
			var ph: float = float(item["phase"])
			sp.scale = Vector2(bs.x, bs.y * (1.0 + sin(_ambient_t * 2.0 + ph) * 0.015))
	# Flickering lantern glow pools
	for g in _ambient_glows:
		var gsp: Sprite2D = g["sp"]
		if is_instance_valid(gsp):
			var ba: float = float(g["base_a"])
			var ph: float = float(g["phase"])
			var spd: float = float(g["speed"])
			var c: Color = g["color"]
			var flick := 0.86 + 0.10 * sin(_ambient_t * spd + ph) + 0.04 * sin(_ambient_t * (spd * 2.3) + ph * 1.7)
			gsp.modulate = Color(c.r, c.g, c.b, clampf(ba * flick, 0.0, 1.0))
	# Smooth quick zone fade transition
	if _fade_alpha > 0.0 and transition_rect:
		_fade_alpha = maxf(0.0, _fade_alpha - delta * 4.2)
		transition_rect.color.a = _fade_alpha
		transition_rect.visible = _fade_alpha > 0.01
	# Lantern Ring Toss oscillating cursor & ring arc animation
	if minigame_overlay and minigame_overlay.visible and _mg_mode == "toss" and _toss_arena:
		if _toss_active:
			_toss_cursor += _toss_dir * _toss_speed * delta
			if _toss_cursor >= 0.96:
				_toss_cursor = 0.96
				_toss_dir = -1.0
			elif _toss_cursor <= 0.04:
				_toss_cursor = 0.04
				_toss_dir = 1.0
		if _toss_ring_anim > 0.0:
			_toss_ring_anim = maxf(0.0, _toss_ring_anim - delta * 2.2)
		_toss_arena.queue_redraw()
	# v0.8 Companion follows behind the player in every zone
	_update_companion_follow(delta)
	if _comp_react_t > 0.0:
		_comp_react_t = maxf(0.0, _comp_react_t - delta)
		if _comp_bubble:
			_comp_bubble.queue_redraw()
	if zone_ambience_fx:
		zone_ambience_fx.queue_redraw()
	_stamp_check_t += delta
	if _stamp_check_t >= 0.6:
		_stamp_check_t = 0.0
		if GameState.created_character and (title_overlay == null or not title_overlay.visible):
			GameState.evaluate_stamps(true)
	if _comp_sparkle_t > 0.0 and _comp_sparkle:
		_comp_sparkle_t = maxf(0.0, _comp_sparkle_t - delta * 1.4)
		_comp_sparkle.queue_redraw()
	if weather_fx and GameState.current_weather != "clear":
		weather_fx.queue_redraw()
	if music_box_overlay and music_box_overlay.visible:
		_tick_music_box(delta)
	# Smooth camera follow in Lantern Midway (432px wide)
	if GameState.current_zone == "midway" and cam and player:
		var target_x := clampf(player.position.x, VIEW_W * 0.5, 432.0 - VIEW_W * 0.5)
		cam.position.x = lerpf(cam.position.x, target_x, minf(1.0, delta * 8.0))
		cam.position.y = VIEW_H * 0.5


func _input(event: InputEvent) -> void:
	if not _audio_started:
		if (event is InputEventMouseButton and event.pressed) or (event is InputEventScreenTouch and event.pressed) or (event is InputEventKey and event.pressed):
			_ensure_audio_started()


func _unhandled_input(event: InputEvent) -> void:
	if _any_overlay_open():
		return
	var screen_pos := Vector2.ZERO
	var clicked := false
	if event is InputEventScreenTouch and event.pressed:
		screen_pos = event.position
		clicked = true
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		# Avoid double-triggering when emulate_mouse_from_touch synthesizes a mouse event
		if event.device != InputEvent.DEVICE_ID_EMULATION:
			screen_pos = event.position
			clicked = true
	if not clicked:
		return
	# Ignore taps on top/bottom HUD strips using the actual event viewport position
	var vp_h := get_viewport_rect().size.y
	if screen_pos.y < 20.0 or screen_pos.y > vp_h - 28.0:
		return
	var click_pos := _screen_to_world(screen_pos)
	# Check direct tap on active Train Cart Companion first
	if companion_sprite and companion_sprite.visible:
		if click_pos.distance_to(companion_sprite.position + Vector2(0, -4)) <= 24.0:
			_pet_companion()
			return
	# Check interactive hotspots first
	for hs in hotspots:
		var r: Rect2 = hs["rect"]
		if r.has_point(click_pos):
			_play_sfx("tap")
			var cb: Callable = hs["action"]
			cb.call()
			return
	# Otherwise tap-to-walk in all 4 directions!
	if player:
		var dest := player.set_walk_target(click_pos)
		_spawn_tap_ripple(dest)


func _screen_to_world(screen_pos: Vector2) -> Vector2:
	# get_canvas_transform() already includes Camera2D's offset and stretch transform!
	return get_viewport().get_canvas_transform().affine_inverse() * screen_pos


func _spawn_tap_ripple(pos: Vector2) -> void:
	_ripple_pos = pos
	_ripple_t = 0.0
	if tap_ripple:
		tap_ripple.queue_redraw()


func _draw_tap_ripple() -> void:
	if _ripple_t >= 1.0 or tap_ripple == null:
		return
	var alpha := (1.0 - _ripple_t) * 0.85
	var rx := 4.0 + _ripple_t * 10.0
	var ry := 2.0 + _ripple_t * 5.0
	var col := Color(UIStyle.C_TWINKLE.r, UIStyle.C_TWINKLE.g, UIStyle.C_TWINKLE.b, alpha)
	var pts := PackedVector2Array()
	for i in range(17):
		var ang := float(i) / 16.0 * TAU
		pts.append(_ripple_pos + Vector2(cos(ang) * rx, sin(ang) * ry))
	tap_ripple.draw_polyline(pts, col, 1.0, false)
	if _ripple_t < 0.5:
		var core := Color(UIStyle.C_GLINT.r, UIStyle.C_GLINT.g, UIStyle.C_GLINT.b, (0.5 - _ripple_t) * 1.6)
		tap_ripple.draw_rect(Rect2(_ripple_pos - Vector2(1, 1), Vector2(2, 2)), core)


func _any_overlay_open() -> bool:
	for ov in [title_overlay, creator_overlay, dialogue_overlay, wardrobe_overlay, decorate_overlay, map_overlay, tutorial_overlay, guide_overlay, journal_overlay, minigame_overlay, stage_show_overlay, postcard_overlay, rest_overlay, companion_overlay, gramophone_overlay, keepsake_wall_overlay, gala_overlay, notice_board_overlay, postbox_overlay, banter_overlay, music_box_overlay, curtain_call_overlay]:
		if ov and ov.visible:
			return true
	return false


func _update_player_input_enabled() -> void:
	if player:
		player.input_enabled = not _any_overlay_open()


# =============================================================================
# AUDIO (COZY TWILIGHT WALTZ BGM + WARM SFX)
# =============================================================================

func _build_audio() -> void:
	bgm_player = AudioStreamPlayer.new()
	bgm_player.volume_db = -10.0
	for pair in [["home", "res://assets/audio/bgm_twilight_waltz.wav"], ["tent", "res://assets/audio/bgm_velvet_tent.wav"], ["nocturne", "res://assets/audio/bgm_starlight_nocturne.wav"]]:
		var key: String = pair[0]
		var path: String = pair[1]
		if ResourceLoader.exists(path):
			var st = load(path)
			if st is AudioStreamWAV:
				st.loop_mode = AudioStreamWAV.LOOP_FORWARD
				st.loop_begin = 0
				st.loop_end = int(st.get_length() * st.mix_rate)
			_bgm_streams[key] = st
	if _bgm_streams.has("tent"):
		bgm_player.stream = _bgm_streams["tent"]
		_current_bgm_key = "tent"
	elif _bgm_streams.has("home"):
		bgm_player.stream = _bgm_streams["home"]
		_current_bgm_key = "home"
	bgm_player.finished.connect(func():
		if _audio_started and not GameState.muted and bgm_player.stream:
			bgm_player.play()
	)
	add_child(bgm_player)

	for i in range(4):
		var sp := AudioStreamPlayer.new()
		sp.volume_db = -6.0
		add_child(sp)
		sfx_players.append(sp)

	for k in ["tap", "step", "lantern", "token", "cloth", "door", "choice", "applause", "gift", "tarot", "lullaby", "pet", "tea", "bell_0", "bell_1", "bell_2", "bell_3"]:
		var p := "res://assets/audio/sfx_%s.wav" % k
		if ResourceLoader.exists(p):
			_sfx_streams[k] = load(p)


func _apply_bgm_for_zone(zone_id: String) -> void:
	if GameState.bgm_preference != "auto" and _bgm_streams.has(GameState.bgm_preference):
		_switch_bgm(GameState.bgm_preference)
		return
	if zone_id == "station" and _bgm_streams.has("nocturne"):
		_switch_bgm("nocturne")
	elif zone_id == "fortune_tent" or zone_id == "big_top":
		_switch_bgm("tent")
	else:
		_switch_bgm("home")


func _switch_bgm(track_key: String) -> void:
	if not _bgm_streams.has(track_key):
		return
	if _current_bgm_key == track_key and bgm_player.stream == _bgm_streams[track_key]:
		return
	_current_bgm_key = track_key
	var was_playing := bgm_player.playing
	bgm_player.stop()
	bgm_player.stream = _bgm_streams[track_key]
	if (_audio_started or was_playing) and not GameState.muted:
		bgm_player.play()


func _ensure_audio_started() -> void:
	_audio_started = true
	AudioManager.start()
	if not GameState.muted and bgm_player and bgm_player.stream and not bgm_player.playing:
		bgm_player.play()


func _play_sfx(sfx_name: String, vol_db: float = -6.0) -> void:
	if GameState.muted or not _sfx_streams.has(sfx_name) or sfx_players.is_empty():
		return
	var sp: AudioStreamPlayer = sfx_players[_sfx_idx % sfx_players.size()]
	_sfx_idx += 1
	sp.stream = _sfx_streams[sfx_name]
	sp.volume_db = vol_db
	sp.play()


func _on_toggle_mute() -> void:
	GameState.set_muted(not GameState.muted)
	if GameState.muted:
		if bgm_player:
			bgm_player.stop()
		AudioManager.refresh_mute()
		show_toast("Audio muted.")
	else:
		AudioManager.refresh_mute()
		_audio_started = true
		if bgm_player and bgm_player.stream and not bgm_player.playing:
			bgm_player.play()
		_play_sfx("tap")
		show_toast("Audio on.")
	_refresh_hud()


# =============================================================================
# WORLD BUILDING & ZONES
# =============================================================================

func _build_world() -> void:
	world_root = Node2D.new()
	add_child(world_root)

	cam = Camera2D.new()
	cam.position = Vector2(VIEW_W * 0.5, VIEW_H * 0.5)
	cam.enabled = true
	add_child(cam)

	bg_sprite = Sprite2D.new()
	bg_sprite.centered = false
	bg_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(bg_sprite)

	for slot in ["curtains", "rug", "cushions", "shelf"]:
		var sp := Sprite2D.new()
		sp.centered = false
		sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		world_root.add_child(sp)
		decor_sprites[slot] = sp

	door_sprite = Sprite2D.new()
	door_sprite.centered = false
	door_sprite.position = Vector2(160, 198)
	door_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(door_sprite)

	ambient_layer = Node2D.new()
	world_root.add_child(ambient_layer)

	props_layer = Node2D.new()
	world_root.add_child(props_layer)

	tap_ripple = Node2D.new()
	tap_ripple.draw.connect(_draw_tap_ripple)
	world_root.add_child(tap_ripple)

	player = PlayerIso.new()
	player.position = Vector2(108, 298)
	player.stepped.connect(_on_player_stepped)
	world_root.add_child(player)

	companion_sprite = Sprite2D.new()
	companion_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	companion_sprite.visible = false
	world_root.add_child(companion_sprite)

	_comp_sparkle = Node2D.new()
	_comp_sparkle.draw.connect(_draw_comp_sparkle)
	world_root.add_child(_comp_sparkle)

	lantern_sprite = Sprite2D.new()
	lantern_sprite.centered = false
	lantern_sprite.position = Vector2(80, 68)
	lantern_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(lantern_sprite)

	lantern_glow = Sprite2D.new()
	lantern_glow.centered = true
	lantern_glow.position = Vector2(96, 102)
	lantern_glow.texture = load("res://assets/env/lantern_glow.png")
	lantern_glow.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(lantern_glow)

	gold_motes = CPUParticles2D.new()
	gold_motes.position = Vector2(108, 225)
	gold_motes.amount = 14
	gold_motes.lifetime = 3.2
	gold_motes.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	gold_motes.emission_rect_extents = Vector2(88, 95)
	gold_motes.direction = Vector2(0, -1)
	gold_motes.spread = 35.0
	gold_motes.gravity = Vector2(0, -2)
	gold_motes.initial_velocity_min = 2.0
	gold_motes.initial_velocity_max = 6.0
	gold_motes.scale_amount_min = 1.0
	gold_motes.scale_amount_max = 1.5
	gold_motes.color = UIStyle.C_TWINKLE
	world_root.add_child(gold_motes)

	weather_fx = Node2D.new()
	weather_fx.draw.connect(_draw_weather_fx)
	world_root.add_child(weather_fx)

	zone_ambience_fx = Node2D.new()
	zone_ambience_fx.draw.connect(_draw_zone_ambience)
	world_root.add_child(zone_ambience_fx)

	_comp_bubble = Node2D.new()
	_comp_bubble.draw.connect(_draw_comp_bubble)
	world_root.add_child(_comp_bubble)


func _add_ambient_glow(pos: Vector2, sc: float, col: Color, base_a: float, speed: float = 2.8, phase: float = 0.0) -> Sprite2D:
	var sp := Sprite2D.new()
	sp.texture = load("res://assets/env/lantern_glow.png")
	sp.position = pos
	sp.scale = Vector2(sc, sc)
	sp.modulate = Color(col.r, col.g, col.b, base_a)
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	ambient_layer.add_child(sp)
	_ambient_glows.append({"sp": sp, "base_a": base_a, "color": col, "speed": speed, "phase": phase})
	return sp


func _sync_legacy_keepsakes() -> void:
	if GameState.has_crowbar and not GameState.keepsakes.has("ks_rusty_crowbar"):
		GameState.keepsakes.append("ks_rusty_crowbar")
	if bool(GameState.unlocks.get("ledger_found", false)) and not GameState.keepsakes.has("ks_troupe_ledger"):
		GameState.keepsakes.append("ks_troupe_ledger")
	if bool(GameState.unlocks.get("curio_scrap", false)) and not GameState.keepsakes.has("ks_gilt_fabric"):
		GameState.keepsakes.append("ks_gilt_fabric")


func load_zone(zone_id: String, with_fade: bool = true) -> void:
	GameState.current_zone = zone_id
	GameState.save_game()
	hotspots.clear()
	_npc_sprites.clear()
	_ambient_glows.clear()
	for c in props_layer.get_children():
		c.queue_free()
	for c in ambient_layer.get_children():
		c.queue_free()
	if with_fade and transition_rect:
		_fade_alpha = 0.88
		transition_rect.color.a = _fade_alpha
		transition_rect.visible = true

	for sp in decor_sprites.values():
		sp.visible = false
	lantern_sprite.visible = false
	lantern_glow.visible = false
	door_sprite.visible = false
	midway_step_accum = 0.0
	_ripple_t = 1.0
	if tap_ripple:
		tap_ripple.queue_redraw()

	if zone_id == "home_cart":
		bg_sprite.texture = load("res://assets/env/cart_bg.png")
		cam.position = Vector2(VIEW_W * 0.5, VIEW_H * 0.5)
		player.zone_scale = 1.0
		player.refresh_appearance()
		player.set_bounds_diamond(Vector2(108, 308), 58.0, 32.0)
		player.position = Vector2(108, 314)
		for sp in decor_sprites.values():
			sp.visible = true
		lantern_sprite.visible = true
		door_sprite.visible = true
		_refresh_cart_visuals()

		hotspots.append({
			"rect": Rect2(74, 70, 44, 54),
			"label": "Lantern",
			"action": func():
				GameState.lantern_on = not GameState.lantern_on
				GameState.save_game()
				_play_sfx("lantern")
				_refresh_cart_visuals()
				show_toast("Amber lantern lit." if GameState.lantern_on else "Lantern dimmed to moonlight.")
		})
		hotspots.append({
			"rect": Rect2(8, 168, 34, 66),
			"label": "Mirror",
			"action": func(): open_creator(false)
		})
		hotspots.append({
			"rect": Rect2(138, 316, 68, 66),
			"label": "Wardrobe Trunk",
			"action": func(): open_wardrobe_shop("wardrobe")
		})
		hotspots.append({
			"rect": Rect2(158, 196, 50, 76),
			"label": "Right-Corner Door",
			"action": func(): _interact_right_door()
		})
		hotspots.append({
			"rect": Rect2(10, 266, 56, 58),
			"label": "Rest Until Next Night",
			"action": func(): open_rest_night()
		})
		# v0.5 Antique Gramophone (Music Box)
		_add_prop("res://assets/env/prop_gramophone.png", Vector2(132, 168))
		hotspots.append({
			"rect": Rect2(114, 146, 36, 38),
			"label": "Antique Gramophone",
			"action": func(): open_gramophone()
		})
		# v0.5 Midnight Tea Kettle (Nightly Cozy Buff)
		_add_prop("res://assets/env/prop_tea_kettle.png", Vector2(82, 234))
		hotspots.append({
			"rect": Rect2(64, 214, 36, 36),
			"label": "Midnight Tea Kettle",
			"action": func(): _on_brew_tea()
		})
		# v0.5 Companion Cushion / Perch (Moon Ottoman)
		hotspots.append({
			"rect": Rect2(16, 334, 48, 48),
			"label": "Companion Perch",
			"action": func(): open_companion_picker()
		})
		_add_world_hint("MIRROR", Vector2(26, 168))
		_add_world_hint("MUSIC", Vector2(132, 146))
		_add_world_hint("TEA" if GameState.nightly_tea_brewed else "TEA*", Vector2(82, 214))
		_add_world_hint("REST", Vector2(36, 266))
		_add_world_hint("PET", Vector2(40, 336))
		_add_world_hint("DOOR", Vector2(182, 196))
		_add_world_hint("TRUNK", Vector2(172, 376))
		if GameState.lantern_on:
			_add_ambient_glow(Vector2(96, 114), 0.95, Color(1.0, 0.78, 0.42), 0.24, 2.9, 0.4)
		_add_ambient_glow(Vector2(44, 152), 0.55, Color(0.72, 0.74, 1.0), 0.12, 1.4, 2.1)

	elif zone_id == "second_cart":
		bg_sprite.texture = load("res://assets/env/cart2_bg.png")
		cam.position = Vector2(VIEW_W * 0.5, VIEW_H * 0.5)
		player.zone_scale = 1.0
		player.refresh_appearance()
		player.set_bounds_diamond(Vector2(108, 308), 58.0, 32.0)
		player.position = Vector2(82, 310)
		for sp in decor_sprites.values():
			sp.visible = true
		_refresh_cart_visuals()
		gold_motes.emitting = true

		# Return door to Home Cart
		hotspots.append({
			"rect": Rect2(14, 164, 38, 72),
			"label": "Return Door",
			"action": func():
				_play_sfx("door")
				load_zone("home_cart")
		})
		_add_world_hint("HOME", Vector2(34, 162))
		_add_ambient_glow(Vector2(108, 108), 0.9, Color(1.0, 0.76, 0.44), 0.22, 2.5, 1.1)
		_add_ambient_glow(Vector2(110, 260), 0.55, Color(0.95, 0.78, 0.45), 0.16, 3.1, 2.6)

		# v0.5 Keepsake Wall Gallery on the back-right wall
		_add_prop("res://assets/env/prop_keepsake_wall.png", Vector2(156, 148))
		_add_world_hint("KEEPSAKES", Vector2(156, 124))
		hotspots.append({
			"rect": Rect2(130, 118, 54, 56),
			"label": "Keepsake Wall",
			"action": func(): open_keepsake_wall()
		})

		# Antique Keepsake Chest & Old Troupe Ledger (Second Cart Discovery Beat!)
		_add_prop("res://assets/env/prop_ledger_chest.png", Vector2(110, 266))
		var ledger_tag := "LEDGER" if bool(GameState.unlocks.get("ledger_found", false)) else "CHEST!"
		_add_world_hint(ledger_tag, Vector2(110, 246))
		hotspots.append({
			"rect": Rect2(92, 246, 36, 36),
			"label": "Troupe Ledger",
			"action": func():
				if bool(GameState.unlocks.get("ledger_found", false)):
					show_toast("The old troupe's velvet ledger rests safely here.")
				else:
					start_encounter_by_id("second_cart_ledger")
		})

		# Crescent Clown Hat on velvet pedestal
		if not bool(GameState.unlocks.get("hat_crescent", false)):
			_add_prop("res://assets/env/prop_crescent_hat.png", Vector2(158, 252))
			_add_world_hint("HAT!", Vector2(158, 232))
			hotspots.append({
				"rect": Rect2(138, 232, 42, 42),
				"label": "Crescent Clown Hat",
				"action": func():
					GameState.unlocks["hat_crescent"] = true
					GameState.grant_special_item("hat_crescent")
					_play_sfx("cloth")
					show_toast("Found & equipped Crescent Clown Hat! (+2 MOON, +1 BOLD)")
					load_zone("second_cart")
			})

		# Curio Scrap pickup
		if not bool(GameState.unlocks.get("curio_scrap", false)):
			_add_prop("res://assets/env/prop_curio_scrap.png", Vector2(66, 264))
			hotspots.append({
				"rect": Rect2(50, 248, 32, 32),
				"label": "Gilt Fabric Scrap",
				"action": func():
					GameState.unlocks["curio_scrap"] = true
					GameState.grant_keepsake("ks_gilt_fabric")
					GameState.save_game()
					_play_sfx("token")
					show_toast("Found Gilt Fabric! Unlocked new curtains & rug decor.")
					load_zone("second_cart", false)
			})

		# Curio Glass Jar pickup
		if not bool(GameState.unlocks.get("curio_glass", false)):
			_add_prop("res://assets/env/prop_curio_glass.png", Vector2(146, 320))
			hotspots.append({
				"rect": Rect2(130, 304, 32, 32),
				"label": "Starlight Bell Jar",
				"action": func():
					GameState.unlocks["curio_glass"] = true
					GameState.save_game()
					_play_sfx("token")
					show_toast("Found Starlight Jar! Unlocked star cushions & curio shelf.")
					load_zone("second_cart")
			})

	elif zone_id == "midway":
		bg_sprite.texture = load("res://assets/env/midway_bg.png")
		player.zone_scale = 0.82
		player.refresh_appearance()
		player.set_bounds_rect(Rect2(24, 246, 384, 144))
		player.position = Vector2(132, 322)
		cam.position = Vector2(clampf(player.position.x, VIEW_W * 0.5, 432.0 - VIEW_W * 0.5), VIEW_H * 0.5)
		gold_motes.emitting = true

		# Place wandering/standing adult circus NPCs along the twilight boardwalk
		var npc_spots := [
			{"id": "vesper", "pos": Vector2(78, 286), "tag": "VESPER"},
			{"id": "marlowe", "pos": Vector2(198, 294), "tag": "MARLOWE"},
			{"id": "nell", "pos": Vector2(304, 268), "tag": "NELL'S SHOP"},
			{"id": "bram", "pos": Vector2(374, 304), "tag": "BRAM"},
		]
		_add_ambient_glow(Vector2(76, 128), 1.0, Color(1.0, 0.75, 0.38), 0.22, 2.6, 0.3)
		_add_ambient_glow(Vector2(216, 118), 1.05, Color(1.0, 0.78, 0.42), 0.24, 3.0, 1.8)
		_add_ambient_glow(Vector2(358, 132), 1.0, Color(1.0, 0.72, 0.36), 0.22, 2.4, 3.4)
		var npc_idx := 0
		for ns in npc_spots:
			var sp := _add_prop("res://assets/npc/%s_s.png" % ns["id"], ns["pos"])
			sp.offset = Vector2(0, -46)
			sp.scale = Vector2(0.82, 0.82)
			_npc_sprites.append({"sp": sp, "base_scale": Vector2(0.82, 0.82), "phase": float(npc_idx) * 1.4})
			npc_idx += 1
			var stg := int(GameState.npc_stage.get(ns["id"], 1))
			var tag_txt: String = str(ns["tag"]) + (" *" if stg < 3 else "")
			_add_world_hint(tag_txt, ns["pos"] + Vector2(0, -86))
			var npc_id: String = ns["id"]
			hotspots.append({
				"rect": Rect2(ns["pos"] - Vector2(20, 58), Vector2(40, 64)),
				"label": ns["tag"],
				"action": func():
					var enc := GameState.get_npc_encounter(npc_id)
					if not enc.is_empty():
						open_dialogue(enc)
			})

		# v0.7 Midnight Music Box booth between Vesper & Marlowe
		_add_ambient_glow(Vector2(142, 260), 0.72, Color(0.86, 0.72, 1.0), 0.24, 2.8, 0.9)
		_add_prop("res://assets/env/prop_music_box.png", Vector2(142, 268))
		_add_world_hint("MUSIC BOX", Vector2(142, 240))
		hotspots.append({
			"rect": Rect2(120, 240, 44, 48),
			"label": "Midnight Music Box",
			"action": func(): open_music_box()
		})

		# Rusty Crowbar pickup near Bram's crates
		if not GameState.has_crowbar:
			_add_prop("res://assets/env/prop_crowbar.png", Vector2(394, 344))
			_add_world_hint("CROWBAR", Vector2(394, 324))
			hotspots.append({
				"rect": Rect2(378, 324, 32, 34),
				"label": "Rusty Crowbar",
				"action": func():
					GameState.has_crowbar = true
					GameState.grant_keepsake("ks_rusty_crowbar")
					GameState.save_game()
					_play_sfx("token")
					show_toast("Picked up Rusty Crowbar! You can pry open the Cart door now.")
					load_zone("midway", false)
			})

		# Moon Token pickups scattered along the Midway
		var token_spots := [
			{"id": "mid_tk_1", "pos": Vector2(46, 356)},
			{"id": "mid_tk_2", "pos": Vector2(236, 352)},
			{"id": "mid_tk_3", "pos": Vector2(342, 366)},
		]
		for ts in token_spots:
			if not bool(GameState.pickups_taken.get(ts["id"], false)):
				_add_prop("res://assets/env/prop_token.png", ts["pos"])
				var tid: String = ts["id"]
				hotspots.append({
					"rect": Rect2(ts["pos"] - Vector2(14, 14), Vector2(28, 28)),
					"label": "Moon Token",
					"action": func():
						GameState.pickups_taken[tid] = true
						var amt := 7 if GameState.current_weather == "starfall" else 5  # v0.9
						GameState.add_tokens(amt)
						GameState.record_favor_action("pickup")
						_play_sfx("token")
						show_toast("Found +%d Moon Tokens!%s" % [amt, " (+2 Starfall!)" if amt > 4 else ""])
						load_zone("midway", false)
				})

	elif zone_id == "fortune_tent":
		bg_sprite.texture = load("res://assets/env/fortune_tent.png")
		cam.position = Vector2(VIEW_W * 0.5, VIEW_H * 0.5)
		player.zone_scale = 0.94
		player.refresh_appearance()
		player.set_bounds_diamond(Vector2(108, 336), 64.0, 38.0)
		player.position = Vector2(108, 344)
		gold_motes.emitting = true

		# Candlelit fortune table, canopy lantern, and ring toss booth warm glow pools
		_add_ambient_glow(Vector2(102, 108), 0.95, Color(1.0, 0.78, 0.42), 0.25, 2.7, 0.5)
		_add_ambient_glow(Vector2(54, 184), 0.85, Color(1.0, 0.68, 0.36), 0.26, 3.4, 1.9)
		_add_ambient_glow(Vector2(168, 174), 0.85, Color(1.0, 0.76, 0.40), 0.26, 2.3, 3.1)

		# Sable (Tarot Reader) beside the candlelit table
		var sable_pos := Vector2(54, 286)
		var sable_sp := _add_prop("res://assets/npc/sable_s.png", sable_pos)
		sable_sp.offset = Vector2(0, -46)
		sable_sp.scale = Vector2(0.88, 0.88)
		_npc_sprites.append({"sp": sable_sp, "base_scale": Vector2(0.88, 0.88), "phase": 0.4})
		var s_stg := int(GameState.npc_stage.get("sable", 1))
		_add_world_hint("SABLE" + (" *" if s_stg < 3 else ""), sable_pos + Vector2(0, -88))
		hotspots.append({
			"rect": Rect2(sable_pos - Vector2(22, 62), Vector2(44, 68)),
			"label": "Sable",
			"action": func():
				var enc := GameState.get_npc_encounter("sable")
				if not enc.is_empty():
					open_dialogue(enc)
		})

		# Pietro (Lantern Booth Host) beside the Ring Toss booth
		var pietro_pos := Vector2(164, 274)
		var pietro_sp := _add_prop("res://assets/npc/pietro_s.png", pietro_pos)
		pietro_sp.offset = Vector2(0, -46)
		pietro_sp.scale = Vector2(0.88, 0.88)
		_npc_sprites.append({"sp": pietro_sp, "base_scale": Vector2(0.88, 0.88), "phase": 2.2})
		var p_stg := int(GameState.npc_stage.get("pietro", 1))
		_add_world_hint("PIETRO" + (" *" if p_stg < 3 else ""), pietro_pos + Vector2(0, -88))
		hotspots.append({
			"rect": Rect2(pietro_pos - Vector2(22, 62), Vector2(44, 68)),
			"label": "Pietro",
			"action": func():
				var enc := GameState.get_npc_encounter("pietro")
				if not enc.is_empty():
					open_dialogue(enc)
		})

		# Interactive Tarot Table & Lantern Ring Toss Booth stations
		_add_world_hint("TAROT", Vector2(56, 152))
		hotspots.append({
			"rect": Rect2(14, 150, 82, 66),
			"label": "Midnight Tarot Table",
			"action": func(): open_minigame("tarot")
		})

		_add_world_hint("RING TOSS", Vector2(166, 128))
		hotspots.append({
			"rect": Rect2(130, 126, 78, 76),
			"label": "Lantern Ring Toss Booth",
			"action": func(): open_minigame("toss")
		})

	elif zone_id == "big_top":
		bg_sprite.texture = load("res://assets/env/big_top.png")
		cam.position = Vector2(VIEW_W * 0.5, VIEW_H * 0.5)
		player.zone_scale = 0.94
		player.refresh_appearance()
		player.set_bounds_diamond(Vector2(108, 304), 66.0, 42.0)
		player.position = Vector2(108, 344)
		gold_motes.emitting = true

		# Golden spotlight & canopy lantern glows
		_add_ambient_glow(Vector2(108, 92), 1.15, Color(1.0, 0.80, 0.44), 0.28, 2.2, 0.2)
		_add_ambient_glow(Vector2(108, 274), 1.35, Color(1.0, 0.78, 0.42), 0.22, 1.8, 1.3)
		_add_ambient_glow(Vector2(34, 134), 0.75, Color(1.0, 0.72, 0.36), 0.22, 3.0, 2.1)
		_add_ambient_glow(Vector2(182, 134), 0.75, Color(1.0, 0.72, 0.36), 0.22, 2.6, 3.5)

		# Cheering troupe regulars at ringside (all interactive for chat & gifting!)
		var ringside := [
			{"id": "vesper", "tag": "VESPER", "pos": Vector2(36, 268)},
			{"id": "marlowe", "tag": "MARLOWE", "pos": Vector2(180, 268)},
			{"id": "pietro", "tag": "PIETRO", "pos": Vector2(174, 346)},
		]
		var r_idx := 0
		for rs in ringside:
			var rsp := _add_prop("res://assets/npc/%s_s.png" % rs["id"], rs["pos"])
			rsp.offset = Vector2(0, -46)
			rsp.scale = Vector2(0.84, 0.84)
			_npc_sprites.append({"sp": rsp, "base_scale": Vector2(0.84, 0.84), "phase": float(r_idx) * 1.6})
			r_idx += 1
			_add_world_hint(str(rs["tag"]), rs["pos"] + Vector2(0, -84))
			var rnid: String = str(rs["id"])
			hotspots.append({
				"rect": Rect2(rs["pos"] - Vector2(20, 58), Vector2(40, 64)),
				"label": str(rs["tag"]),
				"action": func():
					var enc := GameState.get_npc_encounter(rnid)
					if not enc.is_empty():
						open_dialogue(enc)
			})

		# Interactive Center Ring Spotlight -> Midnight Stage Show!
		_add_world_hint("STAGE SHOW", Vector2(108, 232))
		hotspots.append({
			"rect": Rect2(74, 238, 68, 56),
			"label": "Midnight Stage Show",
			"action": func(): open_stage_show()
		})

		# v0.5 Starlight Gala Banner & Hotspot under the starry canopy
		if GameState.is_starlight_gala_unlocked():
			_add_prop("res://assets/env/prop_gala_banner.png", Vector2(108, 146))
			_add_ambient_glow(Vector2(108, 146), 1.1, Color(1.0, 0.85, 0.45), 0.30, 3.2, 0.8)
			_add_world_hint("STARLIGHT GALA", Vector2(108, 126))
			hotspots.append({
				"rect": Rect2(54, 122, 108, 48),
				"label": "Starlight Gala",
				"action": func(): open_starlight_gala()
			})
		else:
			_add_world_hint("GALA (LOCKED)", Vector2(108, 134))
			hotspots.append({
				"rect": Rect2(60, 122, 96, 36),
				"label": "Starlight Gala (Locked)",
				"action": func(): show_toast("Starlight Gala: " + GameState.get_gala_progress_text())
			})

	elif zone_id == "station":
		GameState.ensure_nightly_favors()
		GameState.ensure_nightly_mail()
		bg_sprite.texture = load("res://assets/env/station.png")
		cam.position = Vector2(VIEW_W * 0.5, VIEW_H * 0.5)
		player.zone_scale = 0.94
		player.refresh_appearance()
		player.set_bounds_diamond(Vector2(104, 306), 66.0, 46.0)
		player.position = Vector2(104, 328)
		gold_motes.emitting = true

		# Warm flickering lamppost & antique station clock glow pools
		_add_ambient_glow(Vector2(25, 200), 0.90, Color(1.0, 0.76, 0.38), 0.28, 2.5, 0.3)
		_add_ambient_glow(Vector2(96, 178), 0.90, Color(1.0, 0.76, 0.38), 0.26, 2.8, 1.7)
		_add_ambient_glow(Vector2(192, 196), 0.90, Color(1.0, 0.76, 0.38), 0.28, 2.3, 3.0)
		_add_ambient_glow(Vector2(128, 178), 0.85, Color(1.0, 0.84, 0.52), 0.22, 1.6, 0.9)

		# 1. Interactive Troupe Notice Board (left)
		var claimable := GameState.get_claimable_favor_count()
		if claimable > 0:
			_add_ambient_glow(Vector2(48, 240), 0.95, Color(1.0, 0.86, 0.44), 0.28, 3.8, 0.4)
		_add_world_hint("NOTICE" + (" !" if claimable > 0 else ""), Vector2(48, 196))
		hotspots.append({
			"rect": Rect2(14, 198, 66, 94),
			"label": "Troupe Notice Board",
			"action": func(): open_notice_board()
		})

		# 2. Interactive Brass Troupe Postbox (right)
		var unread_mail := GameState.get_unread_mail_count()
		if unread_mail > 0:
			_add_ambient_glow(Vector2(174, 248), 1.05, Color(1.0, 0.88, 0.46), 0.34, 4.2, 1.1)
		_add_world_hint(("MAIL (%d)" % unread_mail) if unread_mail > 0 else "POSTBOX", Vector2(174, 198))
		hotspots.append({
			"rect": Rect2(146, 200, 58, 102),
			"label": "Brass Troupe Postbox",
			"action": func(): open_postbox()
		})

		# 3. Tonight's Two-Character Banter Duo (standing side-by-side under the station clock!)
		var banter := GameState.get_tonight_banter()
		var b_done := GameState.is_tonight_banter_done()
		var pos_a := Vector2(96, 266)
		var pos_b := Vector2(124, 272)
		var sp_a := _add_prop("res://assets/npc/%s_s.png" % str(banter["npc_a"]), pos_a)
		sp_a.offset = Vector2(0, -46)
		sp_a.scale = Vector2(0.84, 0.84)
		_npc_sprites.append({"sp": sp_a, "base_scale": Vector2(0.84, 0.84), "phase": 0.5})
		var sp_b := _add_prop("res://assets/npc/%s_s.png" % str(banter["npc_b"]), pos_b)
		sp_b.offset = Vector2(0, -46)
		sp_b.scale = Vector2(0.84, 0.84)
		_npc_sprites.append({"sp": sp_b, "base_scale": Vector2(0.84, 0.84), "phase": 2.1})
		if not b_done:
			_add_ambient_glow(Vector2(110, 260), 0.95, Color(1.0, 0.82, 0.48), 0.24, 2.9, 2.4)
		var duo_hint := "BANTER *" if not b_done else ("%s & %s" % [str(banter["name_a"]), str(banter["name_b"])])
		_add_world_hint(duo_hint, Vector2(110, 184))
		hotspots.append({
			"rect": Rect2(76, 206, 72, 76),
			"label": "Troupe Banter",
			"action": func(): open_banter()
		})

	# v0.8 Companion follows in every zone & BGM / ambience per zone
	_refresh_companion_sprite()
	AudioManager.set_zone(zone_id)
	if weather_fx:
		weather_fx.queue_redraw()
	_apply_bgm_for_zone(zone_id)

	_refresh_hud()


func _add_prop(tex_path: String, pos: Vector2) -> Sprite2D:
	var sp := Sprite2D.new()
	sp.texture = load(tex_path)
	sp.position = pos
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	props_layer.add_child(sp)
	return sp


func _add_world_hint(text: String, pos: Vector2) -> void:
	var badge := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.08, 0.05, 0.15, 0.78)
	sb.border_color = Color(0.58, 0.44, 0.20, 0.78)
	sb.set_border_width_all(1)
	sb.content_margin_left = 4
	sb.content_margin_right = 4
	sb.content_margin_top = 1
	sb.content_margin_bottom = 1
	badge.add_theme_stylebox_override("panel", sb)
	badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := UIStyle.make_label(text, UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_CENTER)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	badge.add_child(l)
	var sc := 0.80
	badge.scale = Vector2(sc, sc)
	var raw_w := maxi(30, text.length() * 7 + 10)
	badge.size = Vector2(raw_w, 14)
	badge.position = Vector2(roundf(pos.x - raw_w * sc * 0.5), roundf(pos.y - 5))
	props_layer.add_child(badge)


func _refresh_cart_visuals() -> void:
	if GameState.current_zone != "home_cart" and GameState.current_zone != "second_cart":
		return
	var dec := GameState.get_decor_for_zone(GameState.current_zone)
	for slot in ["curtains", "rug", "cushions", "shelf"]:
		var val: String = str(dec.get(slot, ""))
		var p := "res://assets/env/decor_%s_%s.png" % [slot, val]
		var sp: Sprite2D = decor_sprites[slot]
		sp.texture = load(p) if ResourceLoader.exists(p) else null
	if GameState.current_zone == "home_cart":
		lantern_sprite.texture = load("res://assets/env/lantern_%s.png" % ("on" if GameState.lantern_on else "off"))
		lantern_glow.visible = GameState.lantern_on
		gold_motes.emitting = GameState.lantern_on
		door_sprite.texture = load("res://assets/env/door_%s.png" % ("open" if GameState.second_cart_unlocked else "blocked"))


func _interact_right_door() -> void:
	var res := GameState.try_unlock_second_cart()
	show_toast(res["msg"])
	if res["ok"]:
		_play_sfx("door")
		_refresh_cart_visuals()
		load_zone("second_cart")


func _on_player_stepped(dist: float) -> void:
	_step_sfx_accum += dist
	if _step_sfx_accum >= 28.0:
		_step_sfx_accum = 0.0
		_play_sfx("step", -14.0)
	if GameState.current_zone != "midway" or encounter_cooldown > 0.0:
		return
	midway_step_accum += dist
	if midway_step_accum >= 180.0:
		midway_step_accum = 0.0
		encounter_cooldown = 16.0
		trigger_random_midway_encounter()


func trigger_random_midway_encounter() -> void:
	var pool := GameState.get_random_midway_encounters()
	if pool.is_empty():
		return
	var idx := randi() % pool.size()
	if str(pool[idx].get("id", "")) == last_encounter_id and pool.size() > 1:
		idx = (idx + 1) % pool.size()
	last_encounter_id = str(pool[idx].get("id", ""))
	open_dialogue(pool[idx])


func start_encounter_by_id(enc_id: String) -> void:
	for enc in GameState.encounters:
		if str(enc.get("id", "")) == enc_id:
			open_dialogue(enc)
			return


# =============================================================================
# UI & OVERLAYS
# =============================================================================

func _build_ui() -> void:
	ui_layer = CanvasLayer.new()
	add_child(ui_layer)

	# --- HUD ---
	hud_root = Control.new()
	hud_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui_layer.add_child(hud_root)

	# Top bar (compact, crisp, zero overlap at 216px width)
	var top_bar := PanelContainer.new()
	top_bar.position = Vector2(0, 0)
	top_bar.size = Vector2(VIEW_W, 18)
	top_bar.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_BRASS, 1, 2))
	hud_root.add_child(top_bar)

	var top_hb := HBoxContainer.new()
	top_hb.add_theme_constant_override("separation", 2)
	top_bar.add_child(top_hb)

	zone_label = UIStyle.make_title_label("HOME CART", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 10)
	zone_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	zone_label.clip_text = true
	top_hb.add_child(zone_label)

	var help_btn := UIStyle.make_button("?", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 1)
	help_btn.add_theme_font_size_override("font_size", 10)
	help_btn.custom_minimum_size = Vector2(14, 12)
	help_btn.pressed.connect(func():
		_play_sfx("tap")
		open_guide()
	)
	top_hb.add_child(help_btn)

	mute_btn = UIStyle.make_button("SND", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_PALE, 1)
	mute_btn.add_theme_font_size_override("font_size", 10)
	mute_btn.custom_minimum_size = Vector2(22, 12)
	mute_btn.pressed.connect(_on_toggle_mute)
	top_hb.add_child(mute_btn)

	var theme_btn := UIStyle.make_button("THEME", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_PALE, 1)
	theme_btn.add_theme_font_size_override("font_size", 10)
	theme_btn.custom_minimum_size = Vector2(34, 12)
	theme_btn.pressed.connect(_on_cycle_theme)
	top_hb.add_child(theme_btn)

	var tk_icon := TextureRect.new()
	tk_icon.texture = load("res://assets/ui/icon_token.png")
	tk_icon.custom_minimum_size = Vector2(10, 10)
	tk_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tk_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	top_hb.add_child(tk_icon)

	token_label = UIStyle.make_label("16", UIStyle.C_GLINT, HORIZONTAL_ALIGNMENT_RIGHT)
	token_label.custom_minimum_size = Vector2(14, 10)
	top_hb.add_child(token_label)

	# Toast banner
	toast_panel = PanelContainer.new()
	toast_panel.position = Vector2(6, 22)
	toast_panel.size = Vector2(VIEW_W - 12, 24)
	toast_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 3))
	toast_panel.visible = false
	toast_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud_root.add_child(toast_panel)
	toast_label = UIStyle.make_label("", UIStyle.C_GLINT, HORIZONTAL_ALIGNMENT_CENTER, true)
	toast_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	toast_panel.add_child(toast_label)

	# Bottom bar (5 crisp mobile touch buttons with zero overlap at 216px width)
	var bot_bar := PanelContainer.new()
	bot_bar.position = Vector2(0, VIEW_H - 28)
	bot_bar.size = Vector2(VIEW_W, 28)
	bot_bar.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 2))
	hud_root.add_child(bot_bar)

	var bot_hb := HBoxContainer.new()
	bot_hb.add_theme_constant_override("separation", 2)
	bot_bar.add_child(bot_hb)

	var b_map := UIStyle.make_button("MAP", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 1)
	map_btn = b_map
	b_map.add_theme_font_size_override("font_size", 10)
	b_map.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_map.pressed.connect(func():
		_play_sfx("tap")
		open_map()
	)
	bot_hb.add_child(b_map)

	var b_jrnl := UIStyle.make_button("JOURNAL", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 1)
	b_jrnl.add_theme_font_size_override("font_size", 10)
	b_jrnl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_jrnl.size_flags_stretch_ratio = 1.45
	b_jrnl.pressed.connect(func():
		_play_sfx("tap")
		open_journal("bonds")
	)
	bot_hb.add_child(b_jrnl)

	var b_bag := UIStyle.make_button("BAG", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 1)
	b_bag.add_theme_font_size_override("font_size", 10)
	b_bag.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_bag.pressed.connect(func():
		_play_sfx("tap")
		open_wardrobe_shop("wardrobe")
	)
	bot_hb.add_child(b_bag)

	var b_shop := UIStyle.make_button("SHOP", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 1)
	b_shop.add_theme_font_size_override("font_size", 10)
	b_shop.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_shop.pressed.connect(func():
		_play_sfx("tap")
		open_wardrobe_shop("shop")
	)
	bot_hb.add_child(b_shop)

	decor_btn = UIStyle.make_button("DECOR", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 1)
	decor_btn.add_theme_font_size_override("font_size", 10)
	decor_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	decor_btn.size_flags_stretch_ratio = 1.15
	decor_btn.pressed.connect(func():
		_play_sfx("tap")
		if GameState.current_zone == "home_cart" or GameState.current_zone == "second_cart":
			open_decorate()
		else:
			open_creator(false)
	)
	bot_hb.add_child(decor_btn)

	# Build all overlays (title & guide on top cleanly)
	_build_creator_overlay()
	_build_dialogue_overlay()
	_build_wardrobe_shop_overlay()
	_build_decorate_overlay()
	_build_map_overlay()
	_build_journal_overlay()
	_build_minigame_overlay()
	_build_stage_show_overlay()
	_build_postcard_overlay()
	_build_rest_overlay()
	_build_companion_overlay()
	_build_gramophone_overlay()
	_build_keepsake_wall_overlay()
	_build_gala_overlay()
	_build_notice_board_overlay()
	_build_postbox_overlay()
	_build_banter_overlay()
	_build_music_box_overlay()
	_build_tutorial_overlay()
	_build_title_overlay()
	_build_curtain_call_overlay()
	_build_guide_overlay()

	# Smooth quick zone fade curtain
	transition_rect = ColorRect.new()
	transition_rect.position = Vector2.ZERO
	transition_rect.size = Vector2(VIEW_W, VIEW_H)
	transition_rect.color = Color(0.03, 0.02, 0.07, 0.0)
	transition_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	transition_rect.visible = false
	ui_layer.add_child(transition_rect)


func show_toast(msg: String) -> void:
	toast_label.text = msg
	toast_panel.visible = true
	toast_timer = 3.2


func _refresh_hud() -> void:
	var names := {
		"home_cart": "HOME",
		"second_cart": "2ND CART",
		"midway": "MIDWAY",
		"fortune_tent": "FORTUNE",
		"big_top": "BIG TOP",
		"station": "STATION",
	}
	var winfo := GameState.get_weather_info()
	var wbadge := str(winfo.get("badge", ""))
	if wbadge != "":
		zone_label.text = "%s N%d %s" % [names.get(GameState.current_zone, "CIRCUS"), GameState.night_count, wbadge]
	else:
		zone_label.text = "%s - N%d" % [names.get(GameState.current_zone, "CIRCUS"), GameState.night_count]
	token_label.text = str(GameState.tokens)
	if mute_btn:
		mute_btn.text = "OFF" if GameState.muted else "SND"
	if _title_snd_btn:
		_title_snd_btn.text = "OFF" if GameState.muted else "SND"
	decor_btn.text = "DECOR" if (GameState.current_zone == "home_cart" or GameState.current_zone == "second_cart") else "LOOK"
	if map_btn:
		var has_station_ping := (GameState.get_unread_mail_count() > 0 or GameState.get_claimable_favor_count() > 0)
		map_btn.text = "MAP*" if has_station_ping else "MAP"


func _on_state_changed() -> void:
	_refresh_hud()
	_refresh_cart_visuals()
	_refresh_companion_sprite()
	if wardrobe_overlay and wardrobe_overlay.visible:
		_refresh_wardrobe_shop()
	if guide_overlay and guide_overlay.visible:
		_refresh_guide()
	if journal_overlay and journal_overlay.visible:
		_refresh_journal()
	if notice_board_overlay and notice_board_overlay.visible:
		_refresh_notice_board()
	if postbox_overlay and postbox_overlay.visible:
		_refresh_postbox()


func _close_all_overlays() -> void:
	_toss_active = false
	_diag_gift_picker_open = false
	_mb_phase = "idle"
	for ov in [title_overlay, creator_overlay, dialogue_overlay, wardrobe_overlay, decorate_overlay, map_overlay, tutorial_overlay, guide_overlay, journal_overlay, minigame_overlay, stage_show_overlay, postcard_overlay, rest_overlay, companion_overlay, gramophone_overlay, keepsake_wall_overlay, gala_overlay, notice_board_overlay, postbox_overlay, banter_overlay, music_box_overlay, curtain_call_overlay]:
		if ov:
			ov.visible = false
	_update_player_input_enabled()


# -----------------------------------------------------------------------------
# 1. CHARACTER CREATOR OVERLAY
# -----------------------------------------------------------------------------

var _creator_portrait: PortraitView
var _creator_demeanor_lbl: Label
var _creator_val_labels: Dictionary = {}
var _creator_confirm_btn: Button
var _creator_first_time: bool = false


func _build_creator_overlay() -> void:
	creator_overlay = PanelContainer.new()
	creator_overlay.position = Vector2.ZERO
	creator_overlay.size = Vector2(VIEW_W, VIEW_H)
	creator_overlay.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	creator_overlay.visible = false
	ui_layer.add_child(creator_overlay)

	var c_root := Control.new()
	c_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	creator_overlay.add_child(c_root)

	var c_bg := TextureRect.new()
	c_bg.texture = load("res://assets/env/dialogue_bg.png")
	c_bg.stretch_mode = TextureRect.STRETCH_SCALE
	c_bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	c_bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	c_root.add_child(c_bg)

	var hdr_bar := PanelContainer.new()
	hdr_bar.position = Vector2(6, 6)
	hdr_bar.size = Vector2(VIEW_W - 12, 18)
	hdr_bar.add_theme_stylebox_override("panel", UIStyle.make_panel_box(Color(0.09, 0.06, 0.16, 0.88), UIStyle.C_GOLD, 1, 3))
	c_root.add_child(hdr_bar)
	var ch_hb := HBoxContainer.new()
	hdr_bar.add_child(ch_hb)
	var ch_lbl := UIStyle.make_title_label("CREATE YOUR CLOWN", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	ch_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ch_hb.add_child(ch_lbl)
	var ch_theme := UIStyle.make_button("THEME", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_PALE, 1)
	ch_theme.add_theme_font_size_override("font_size", 10)
	ch_theme.custom_minimum_size = Vector2(36, 12)
	ch_theme.pressed.connect(_on_cycle_theme)
	ch_hb.add_child(ch_theme)

	_creator_portrait = PortraitView.new()
	_creator_portrait.position = Vector2(18, 25)
	_creator_portrait.size = Vector2(180, 240)
	c_root.add_child(_creator_portrait)
	_creator_demeanor_lbl = UIStyle.make_label("DEMEANOR: WISTFUL & TENDER", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER)
	_creator_demeanor_lbl.add_theme_font_size_override("font_size", 9)
	_creator_demeanor_lbl.position = Vector2(8, 266)
	_creator_demeanor_lbl.size = Vector2(VIEW_W - 16, 11)
	c_root.add_child(_creator_demeanor_lbl)

	var ctrl_panel := PanelContainer.new()
	ctrl_panel.position = Vector2(6, 279)
	ctrl_panel.size = Vector2(VIEW_W - 12, VIEW_H - 284)
	ctrl_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(Color(0.09, 0.06, 0.16, 0.90), UIStyle.C_GOLD, 1, 4))
	c_root.add_child(ctrl_panel)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 2)
	ctrl_panel.add_child(vb)

	var rows := [
		{"key": "gender", "label": "BODY"},
		{"key": "build", "label": "BUILD"},
		{"key": "height", "label": "HEIGHT"},
		{"key": "ratio", "label": "BUST"},
		{"key": "tone", "label": "PAINT"},
		{"key": "hair", "label": "HAIR"},
		{"key": "hair_color", "label": "COLOR"},
		{"key": "makeup", "label": "MAKEUP"},
	]
	for r in rows:
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 3)
		vb.add_child(hb)

		var lbl := UIStyle.make_label(r["label"], UIStyle.C_PALE)
		lbl.custom_minimum_size = Vector2(44, 13)
		hb.add_child(lbl)

		var b_prev := UIStyle.make_button("<", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_TWINKLE, 1)
		b_prev.custom_minimum_size = Vector2(18, 14)
		var k: String = r["key"]
		b_prev.pressed.connect(func():
			_play_sfx("tap")
			_cycle_look(k, -1)
		)
		hb.add_child(b_prev)

		var val_lbl := UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_CENTER)
		val_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hb.add_child(val_lbl)
		_creator_val_labels[k] = val_lbl

		var b_next := UIStyle.make_button(">", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_TWINKLE, 1)
		b_next.custom_minimum_size = Vector2(18, 14)
		b_next.pressed.connect(func():
			_play_sfx("tap")
			_cycle_look(k, 1)
		)
		hb.add_child(b_next)

	_creator_confirm_btn = UIStyle.make_button("ENTER TRAIN CART", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 4)
	_creator_confirm_btn.custom_minimum_size = Vector2(160, 19)
	_creator_confirm_btn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_creator_confirm_btn.pressed.connect(func():
		_play_sfx("choice")
		GameState.created_character = true
		GameState.save_game()
		_close_all_overlays()
		if _creator_first_time and not GameState.tutorial_done:
			open_tutorial(0)
		else:
			show_toast("Look saved! Tap ? anytime for the guide.")
	)
	vb.add_child(_creator_confirm_btn)


func open_creator(first_time: bool) -> void:
	_close_all_overlays()
	_creator_first_time = first_time
	_creator_confirm_btn.text = "ENTER TRAIN CART" if first_time else "SAVE & RETURN"
	_refresh_creator()
	creator_overlay.visible = true
	_update_player_input_enabled()


func _cycle_look(key: String, delta: int) -> void:
	var cat := GameState.catalog
	if key == "gender":
		GameState.set_look_field("gender", "male" if str(GameState.look["gender"]) == "female" else "female")
	else:
		var count := 3
		if key == "build": count = cat.get("builds", []).size()
		elif key == "ratio": count = cat.get("ratios", []).size()
		elif key == "height": count = cat.get("heights", []).size()
		elif key == "hair": count = cat.get("hair_styles", []).size()
		elif key == "hair_color": count = cat.get("hair_colors", []).size()
		elif key == "makeup": count = cat.get("makeups", []).size()
		var cur := int(GameState.look.get(key, 0))
		GameState.set_look_field(key, (cur + delta + count) % count)
	_refresh_creator()


func _refresh_creator() -> void:
	_creator_portrait.show_player()
	if _creator_demeanor_lbl:
		_creator_demeanor_lbl.text = "DEMEANOR: " + GameState.get_demeanor_label()
	var cat := GameState.catalog
	var lk := GameState.look
	_creator_val_labels["gender"].text = "Female" if str(lk["gender"]) == "female" else "Male"
	var b_arr: Array = cat.get("builds", ["Petite","Hourglass","Curvy","Voluptuous","Full-Figured"])
	_creator_val_labels["build"].text = str(b_arr[int(lk["build"]) % b_arr.size()])
	var h_arr: Array = cat.get("heights", ["Petite","Average","Tall"])
	_creator_val_labels["height"].text = str(h_arr[int(lk["height"]) % h_arr.size()])
	var r_arr: Array = cat.get("ratios", ["Subtle","Natural","Full","Dramatic"])
	_creator_val_labels["ratio"].text = str(r_arr[int(lk["ratio"]) % r_arr.size()])
	_creator_val_labels["tone"].text = str(cat.get("tones", ["Lantern","Warm","Moon"])[int(lk["tone"])]).replace(" paint", "")
	var hs_arr: Array = cat.get("hair_styles", ["Hair"])
	_creator_val_labels["hair"].text = str(hs_arr[int(lk["hair"]) % hs_arr.size()])
	var hc_arr: Array = cat.get("hair_colors", [])
	_creator_val_labels["hair_color"].text = str(hc_arr[int(lk["hair_color"]) % hc_arr.size()]["name"]) if hc_arr.size() > 0 else "Color"
	var mk_arr: Array = cat.get("makeups", ["Makeup"])
	_creator_val_labels["makeup"].text = str(mk_arr[int(lk["makeup"]) % mk_arr.size()])


# -----------------------------------------------------------------------------
# 2. DIALOGUE & ENCOUNTER OVERLAY
# -----------------------------------------------------------------------------

var _diag_portrait: PortraitView
var _diag_speaker_lbl: Label
var _diag_body_lbl: Label
var _diag_choices_box: VBoxContainer
var _diag_stats_box: VBoxContainer
var _diag_wardrobe_hb: HBoxContainer


func _build_dialogue_overlay() -> void:
	dialogue_overlay = Control.new()
	dialogue_overlay.position = Vector2.ZERO
	dialogue_overlay.size = Vector2(VIEW_W, VIEW_H)
	dialogue_overlay.visible = false
	ui_layer.add_child(dialogue_overlay)

	var bg := TextureRect.new()
	bg.texture = load("res://assets/env/dialogue_bg.png")
	bg.stretch_mode = TextureRect.STRETCH_SCALE
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	dialogue_overlay.add_child(bg)

	_diag_portrait = PortraitView.new()
	_diag_portrait.position = Vector2(6, 106)
	_diag_portrait.size = Vector2(138, 160)
	dialogue_overlay.add_child(_diag_portrait)

	var stats_panel := PanelContainer.new()
	stats_panel.position = Vector2(114, 16)
	stats_panel.size = Vector2(96, 114)
	stats_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 4))
	dialogue_overlay.add_child(stats_panel)

	var svb := VBoxContainer.new()
	svb.add_theme_constant_override("separation", 3)
	stats_panel.add_child(svb)
	svb.add_child(UIStyle.make_label("STATS (?)", UIStyle.C_TWINKLE))
	_diag_stats_box = VBoxContainer.new()
	_diag_stats_box.add_theme_constant_override("separation", 2)
	svb.add_child(_diag_stats_box)
	svb.add_child(UIStyle.make_label("WARDROBE", UIStyle.C_TWINKLE))
	_diag_wardrobe_hb = HBoxContainer.new()
	_diag_wardrobe_hb.add_theme_constant_override("separation", 2)
	svb.add_child(_diag_wardrobe_hb)

	var dbox := PanelContainer.new()
	dbox.position = Vector2(6, 266)
	dbox.size = Vector2(VIEW_W - 12, 194)
	dbox.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 6))
	dialogue_overlay.add_child(dbox)

	var dvb := VBoxContainer.new()
	dvb.add_theme_constant_override("separation", 5)
	dbox.add_child(dvb)

	_diag_body_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true)
	_diag_body_lbl.custom_minimum_size = Vector2(190, 46)
	dvb.add_child(_diag_body_lbl)

	_diag_choices_box = VBoxContainer.new()
	_diag_choices_box.add_theme_constant_override("separation", 4)
	dvb.add_child(_diag_choices_box)

	var tab := PanelContainer.new()
	tab.position = Vector2(14, 254)
	tab.size = Vector2(102, 16)
	tab.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 2))
	dialogue_overlay.add_child(tab)
	_diag_speaker_lbl = UIStyle.make_label("CLOWN", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER)
	tab.add_child(_diag_speaker_lbl)

	_diag_gift_btn = UIStyle.make_button("GIFT", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 1)
	_diag_gift_btn.position = Vector2(146, 248)
	_diag_gift_btn.size = Vector2(58, 16)
	_diag_gift_btn.custom_minimum_size = Vector2(58, 16)
	_diag_gift_btn.visible = false
	_diag_gift_btn.pressed.connect(func():
		_play_sfx("tap")
		_toggle_dialogue_gift_picker()
	)
	dialogue_overlay.add_child(_diag_gift_btn)


func _is_giftable_npc(npc_id: String) -> bool:
	return npc_id in ["vesper", "marlowe", "bram", "nell", "sable", "pietro"]


func _update_diag_gift_btn() -> void:
	if not _diag_gift_btn:
		return
	var nid := str(active_encounter.get("npc_id", ""))
	var can_gift := _is_giftable_npc(nid) and GameState.get_total_gifts() > 0
	_diag_gift_btn.visible = can_gift
	_diag_gift_btn.text = "BACK" if _diag_gift_picker_open else "GIFT (%d)" % GameState.get_total_gifts()


func _toggle_dialogue_gift_picker() -> void:
	if _diag_gift_picker_open:
		_diag_gift_picker_open = false
		open_dialogue(active_encounter)
		return
	_diag_gift_picker_open = true
	_update_diag_gift_btn()
	var nid := str(active_encounter.get("npc_id", ""))
	_diag_body_lbl.text = "Offer a Curio Gift to %s? Favorite gifts grant +2 Bond XP!" % nid.capitalize()
	for c in _diag_choices_box.get_children():
		c.queue_free()
	var gifts_arr: Array = GameState.catalog.get("gifts", [])
	for g in gifts_arr:
		var gid: String = str(g["id"])
		var cnt := GameState.get_gift_count(gid)
		if cnt <= 0:
			continue
		var gname: String = str(g["name"])
		var b := UIStyle.make_button("> %s (x%d)" % [gname, cnt], UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 3)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.pressed.connect(func(): _on_give_dialogue_gift(nid, gid))
		_diag_choices_box.add_child(b)
	var b_cancel := UIStyle.make_button("Never mind", UIStyle.C_MIDNIGHT, UIStyle.C_BRASS, UIStyle.C_PALE, 3)
	b_cancel.pressed.connect(func():
		_play_sfx("tap")
		_diag_gift_picker_open = false
		open_dialogue(active_encounter)
	)
	_diag_choices_box.add_child(b_cancel)


func _on_give_dialogue_gift(npc_id: String, gift_id: String) -> void:
	var res := GameState.give_gift(npc_id, gift_id)
	_diag_gift_picker_open = false
	if not bool(res.get("ok", false)):
		return
	_play_sfx("gift")
	var tag := "FAVORITE GIFT! +%d Bond" % int(res.get("xp", 2)) if bool(res.get("is_fav", false)) else "WARM GIFT! +%d Bond" % int(res.get("xp", 1))
	var bmsg := str(res.get("bond_msg", ""))
	_diag_body_lbl.text = "%s\n(%s%s)" % [str(res.get("reaction", "")), tag, (" - " + bmsg) if bmsg != "" else ""]
	_update_diag_gift_btn()
	for c in _diag_choices_box.get_children():
		c.queue_free()
	var b_cont := UIStyle.make_button("Continue talking", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 4)
	b_cont.pressed.connect(func():
		_play_sfx("tap")
		open_dialogue(active_encounter)
	)
	_diag_choices_box.add_child(b_cont)
	var b_done := UIStyle.make_button("Leave", UIStyle.C_MIDNIGHT, UIStyle.C_BRASS, UIStyle.C_PALE, 3)
	b_done.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	_diag_choices_box.add_child(b_done)


func open_dialogue(enc: Dictionary) -> void:
	_close_all_overlays()
	active_encounter = enc
	diag_resolved = false
	_diag_gift_picker_open = false
	_diag_portrait.show_npc(str(enc.get("npc_id", "vesper")))
	var spk := str(enc.get("speaker", "CLOWN"))
	if str(enc.get("kind", "")) == "npc":
		spk += " (%d/3)" % int(enc.get("stage", 1))
	_diag_speaker_lbl.text = spk
	_refresh_diag_stats_panel()

	var greeting := str(enc.get("greeting", ""))
	var eq_vals := GameState.equipped.values()
	for rx in enc.get("outfit_reactions", []):
		if eq_vals.has(str(rx.get("item", ""))):
			greeting = str(rx.get("line", greeting))
			break
	var weather_line := _get_weather_banter(str(enc.get("npc_id", "")))
	if str(enc.get("kind", "")) == "npc" and weather_line != "":
		_diag_body_lbl.text = weather_line + "\n\n" + greeting
	else:
		_diag_body_lbl.text = greeting

	for c in _diag_choices_box.get_children():
		c.queue_free()
	var choices: Array = enc.get("choices", [])
	for i in range(choices.size()):
		var ch: Dictionary = choices[i]
		var prefix := "> " if i == 0 else "  "
		var txt_col := UIStyle.C_AMBER if i == 0 else UIStyle.C_PALE
		var tag := ""
		if ch.has("stat_check"):
			var sc: Dictionary = ch["stat_check"]
			tag = " [%s %d]" % [str(sc["stat"]).to_upper(), int(sc["min"])]
		var b := UIStyle.make_button(prefix + str(ch["label"]) + tag, UIStyle.C_MIDNIGHT, UIStyle.C_NIGHT, txt_col, 3)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		var choice_ref: Dictionary = ch
		b.pressed.connect(func(): _resolve_choice(choice_ref))
		_diag_choices_box.add_child(b)

	_update_diag_gift_btn()
	dialogue_overlay.visible = true
	_update_player_input_enabled()


func _refresh_diag_stats_panel() -> void:
	for c in _diag_stats_box.get_children():
		c.queue_free()
	var st := GameState.get_stats()
	var open_g := func():
		_play_sfx("tap")
		open_guide()
	_diag_stats_box.add_child(UIStyle.make_stat_row("MOON", st["moon"], UIStyle.C_TWILIGHT, 28, open_g))
	_diag_stats_box.add_child(UIStyle.make_stat_row("TEARS", st["tears"], UIStyle.C_TEAR, 28, open_g))
	_diag_stats_box.add_child(UIStyle.make_stat_row("COZY", st["cozy"], UIStyle.C_AMBER, 28, open_g))
	_diag_stats_box.add_child(UIStyle.make_stat_row("BOLD", st["bold"], UIStyle.C_BURNT, 28, open_g))

	for c in _diag_wardrobe_hb.get_children():
		c.queue_free()
	for slot in ["hat", "accessory", "coat", "bottom"]:
		var box := PanelContainer.new()
		box.custom_minimum_size = Vector2(18, 18)
		var iid := str(GameState.equipped.get(slot, ""))
		box.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD if iid != "" else UIStyle.C_PLUM, 1, 1))
		if iid != "":
			var ic := TextureRect.new()
			var ip := "res://assets/ui/icons/%s.png" % iid
			if ResourceLoader.exists(ip):
				ic.texture = load(ip)
			ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			box.add_child(ic)
		_diag_wardrobe_hb.add_child(box)


func _resolve_choice(ch: Dictionary) -> void:
	_play_sfx("choice")
	var act := str(ch.get("action", ""))
	if act == "open_shop":
		open_wardrobe_shop("shop")
		return
	if act == "open_atelier":
		open_wardrobe_shop("atelier")
		return
	if act == "open_tarot":
		open_minigame("tarot")
		return
	if act == "open_ring_toss":
		open_minigame("toss")
		return
	var passed := true
	if ch.has("stat_check"):
		var sc: Dictionary = ch["stat_check"]
		var st := GameState.get_stats()
		passed = int(st.get(str(sc["stat"]), 0)) >= int(sc["min"])

	var out_text := str(ch["success_text"] if passed else ch["fail_text"])
	var rew: Dictionary = ch["success_reward"] if passed else ch["fail_reward"]
	var got_tk := int(rew.get("tokens", 0))
	if got_tk > 0:
		GameState.add_tokens(got_tk)
		_play_sfx("token")
		out_text += "
(+%d Moon Tokens)" % got_tk
	if rew.has("stat_bonus"):
		GameState.add_stat_bonuses(rew["stat_bonus"])
		for k in rew["stat_bonus"].keys():
			out_text += " (+%d %s)" % [int(rew["stat_bonus"][k]), str(k).to_upper()]
	if rew.has("unlock"):
		var uk := str(rew["unlock"])
		GameState.unlocks[uk] = true
		if uk == "ledger_found":
			GameState.grant_keepsake("ks_troupe_ledger")
		GameState.save_game()

	var enc_kind := str(active_encounter.get("kind", ""))
	var nid := str(active_encounter.get("npc_id", ""))
	var advanced := false
	if bool(ch.get("advances_stage", false)) and enc_kind == "npc" and nid != "":
		GameState.advance_npc_stage(nid)
		advanced = true
	if (enc_kind == "npc" or enc_kind == "bond") and nid != "":
		if enc_kind == "bond":
			GameState.bond_rewards_claimed[nid + "_beat_seen"] = true
		var b_pts := int(rew.get("bond", 1))
		var b_msg := GameState.add_bond(nid, b_pts)
		GameState.record_favor_action("chat")
		out_text += "\n(+%d %s Bond)" % [b_pts, nid.capitalize()]
		if b_msg != "":
			out_text += "\n" + b_msg

	_diag_body_lbl.text = out_text
	_refresh_diag_stats_panel()
	for c in _diag_choices_box.get_children():
		c.queue_free()
	var cont := UIStyle.make_button("> Continue", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 4)
	cont.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
		if advanced or rew.has("unlock"):
			load_zone(GameState.current_zone)
	)
	_diag_choices_box.add_child(cont)


# -----------------------------------------------------------------------------
# 3. WARDROBE, SHOP, LOOK & STATS OVERLAY
# -----------------------------------------------------------------------------

var _ws_tab_btns: Dictionary = {}
var _ws_slot_bar: HBoxContainer


func _build_wardrobe_shop_overlay() -> void:
	wardrobe_overlay = PanelContainer.new()
	wardrobe_overlay.position = Vector2(4, 20)
	wardrobe_overlay.size = Vector2(VIEW_W - 8, VIEW_H - 50)
	wardrobe_overlay.custom_minimum_size = Vector2(VIEW_W - 8, VIEW_H - 50)
	wardrobe_overlay.clip_contents = true
	wardrobe_overlay.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 4))
	wardrobe_overlay.visible = false
	ui_layer.add_child(wardrobe_overlay)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 3)
	wardrobe_overlay.add_child(vb)

	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 2)
	vb.add_child(tabs)
	for tdef in [["wardrobe", "BAG"], ["shop", "SHOP"], ["atelier", "DYE"], ["gifts", "GIFT"], ["stats", "INFO"]]:
		var b := UIStyle.make_button(tdef[1], UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 1)
		b.add_theme_font_size_override("font_size", 9)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var tid: String = tdef[0]
		b.pressed.connect(func():
			_play_sfx("tap")
			ws_tab = tid
			ws_slot = "all"
			_refresh_wardrobe_shop()
		)
		tabs.add_child(b)
		_ws_tab_btns[tid] = b

	var b_close := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 2)
	b_close.custom_minimum_size = Vector2(18, 16)
	b_close.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	tabs.add_child(b_close)

	var upper := HBoxContainer.new()
	upper.add_theme_constant_override("separation", 4)
	vb.add_child(upper)

	var pf := PanelContainer.new()
	pf.custom_minimum_size = Vector2(84, 112)
	pf.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 1))
	upper.add_child(pf)
	var pbg := TextureRect.new()
	pbg.texture = load("res://assets/env/dialogue_bg.png")
	pbg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	pbg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pbg.set_anchors_preset(Control.PRESET_FULL_RECT)
	pbg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	pf.add_child(pbg)
	ws_portrait = PortraitView.new()
	ws_portrait.custom_minimum_size = Vector2(80, 108)
	pf.add_child(ws_portrait)

	var right_vb := VBoxContainer.new()
	right_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_vb.add_theme_constant_override("separation", 3)
	upper.add_child(right_vb)

	ws_token_lbl = UIStyle.make_label("TOKENS: 16", UIStyle.C_TWINKLE)
	right_vb.add_child(ws_token_lbl)

	ws_stats_box = VBoxContainer.new()
	ws_stats_box.add_theme_constant_override("separation", 2)
	right_vb.add_child(ws_stats_box)

	var quick_hb := HBoxContainer.new()
	quick_hb.add_theme_constant_override("separation", 3)
	right_vb.add_child(quick_hb)
	var b_look := UIStyle.make_button("LOOK", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_PALE, 1)
	b_look.add_theme_font_size_override("font_size", 9)
	b_look.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_look.pressed.connect(func():
		_play_sfx("tap")
		open_creator(false)
	)
	quick_hb.add_child(b_look)
	var b_pc := UIStyle.make_button("POSTCARD", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 1)
	b_pc.add_theme_font_size_override("font_size", 9)
	b_pc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_pc.pressed.connect(func():
		_play_sfx("tap")
		open_postcard()
	)
	quick_hb.add_child(b_pc)

	_ws_slot_bar = HBoxContainer.new()
	_ws_slot_bar.add_theme_constant_override("separation", 2)
	vb.add_child(_ws_slot_bar)
	for sdef in [["all", "ALL"], ["coat", "COAT"], ["bottom", "BOT"], ["hat", "HAT"], ["accessory", "ACC"]]:
		var sb := UIStyle.make_button(sdef[1], UIStyle.C_DEEP, UIStyle.C_NIGHT, UIStyle.C_PALE, 1)
		sb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var sid: String = sdef[0]
		sb.pressed.connect(func():
			_play_sfx("tap")
			ws_slot = sid
			_refresh_wardrobe_shop()
		)
		_ws_slot_bar.add_child(sb)

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(sc)

	ws_list_box = VBoxContainer.new()
	ws_list_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ws_list_box.add_theme_constant_override("separation", 3)
	sc.add_child(ws_list_box)


func open_wardrobe_shop(tab: String = "wardrobe") -> void:
	_close_all_overlays()
	ws_tab = tab
	ws_slot = "all"
	_refresh_wardrobe_shop()
	wardrobe_overlay.visible = true
	_update_player_input_enabled()


func _refresh_wardrobe_shop() -> void:
	ws_portrait.show_player()
	ws_token_lbl.text = "TOKENS: %d" % GameState.tokens
	for k in _ws_tab_btns.keys():
		var btn: Button = _ws_tab_btns[k]
		btn.add_theme_stylebox_override("normal", UIStyle.make_panel_box(
			UIStyle.C_BURGUNDY if k == ws_tab else UIStyle.C_DEEP,
			UIStyle.C_GOLD if k == ws_tab else UIStyle.C_BRASS, 1, 2))

	for c in ws_stats_box.get_children():
		c.queue_free()
	var st := GameState.get_stats()
	var open_g := func():
		_play_sfx("tap")
		open_guide()
	ws_stats_box.add_child(UIStyle.make_stat_row("MOON", st["moon"], UIStyle.C_TWILIGHT, 36, open_g))
	ws_stats_box.add_child(UIStyle.make_stat_row("TEARS", st["tears"], UIStyle.C_TEAR, 36, open_g))
	ws_stats_box.add_child(UIStyle.make_stat_row("COZY", st["cozy"], UIStyle.C_AMBER, 36, open_g))
	ws_stats_box.add_child(UIStyle.make_stat_row("BOLD", st["bold"], UIStyle.C_BURNT, 36, open_g))
	var dem_lbl := UIStyle.make_label("MOOD: " + GameState.get_demeanor().to_upper(), UIStyle.C_TWINKLE)
	dem_lbl.add_theme_font_size_override("font_size", 9)
	dem_lbl.clip_text = true
	dem_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ws_stats_box.add_child(dem_lbl)

	_ws_slot_bar.visible = (ws_tab == "wardrobe" or ws_tab == "shop")
	for c in ws_list_box.get_children():
		c.queue_free()

	if ws_tab == "atelier":
		ws_list_box.add_child(UIStyle.make_label("NELL'S STITCH & DYE ATELIER", UIStyle.C_TWINKLE))
		ws_list_box.add_child(UIStyle.make_label("Dye your equipped coat & ruff live, or add handmade accessories!", UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))
		var dye_short := {
			"original": "Original",
			"indigo": "Indigo",
			"crimson": "Crimson",
			"brass": "Brass",
			"silver": "Silver",
			"rose": "Rose",
		}
		var dye_grid := GridContainer.new()
		dye_grid.columns = 2
		dye_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dye_grid.add_theme_constant_override("h_separation", 3)
		dye_grid.add_theme_constant_override("v_separation", 3)
		ws_list_box.add_child(dye_grid)
		for d in GameState.catalog.get("dyes", []):
			var did: String = str(d.get("id", "original"))
			var dname: String = str(dye_short.get(did, d.get("name", did)))
			var dprice := int(d.get("price", 0))
			var owned_d := GameState.is_dye_owned(did)
			var active_d := (GameState.coat_dye == did)
			var dcard := PanelContainer.new()
			dcard.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			dcard.clip_contents = true
			dcard.add_theme_stylebox_override("panel", UIStyle.make_panel_box(
				UIStyle.C_NIGHT if active_d else UIStyle.C_DEEP,
				UIStyle.C_GOLD if active_d else UIStyle.C_PLUM, 1, 2))
			dye_grid.add_child(dcard)
			var dhb := HBoxContainer.new()
			dhb.add_theme_constant_override("separation", 2)
			dcard.add_child(dhb)
			var sw := ColorRect.new()
			sw.color = Color(str(d.get("swatch", "5C437F")))
			sw.custom_minimum_size = Vector2(8, 13)
			dhb.add_child(sw)
			var dlbl := UIStyle.make_label(dname, UIStyle.C_GLINT if active_d else UIStyle.C_MOON)
			dlbl.add_theme_font_size_override("font_size", 9)
			dlbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			dlbl.clip_text = true
			dhb.add_child(dlbl)
			var btn_txt := "ON" if active_d else ("DYE" if owned_d else "%dT" % dprice)
			var can_b := owned_d or GameState.tokens >= dprice
			var db := UIStyle.make_button(btn_txt,
				UIStyle.C_BURGUNDY if (active_d or (not owned_d and can_b)) else (UIStyle.C_MIDNIGHT if owned_d else UIStyle.C_VOID),
				UIStyle.C_GOLD if can_b else UIStyle.C_NIGHT,
				UIStyle.C_GLINT if active_d else (UIStyle.C_TWINKLE if can_b else UIStyle.C_PLUM), 1)
			db.add_theme_font_size_override("font_size", 9)
			db.custom_minimum_size = Vector2(22, 14)
			db.pressed.connect(func():
				var res := GameState.buy_or_apply_dye(did)
				if bool(res.get("ok", false)):
					if bool(res.get("bought", false)):
						_play_sfx("token")
					_play_sfx("cloth")
					ws_portrait.show_player()
				else:
					_play_sfx("tap")
			)
			dhb.add_child(db)

		ws_list_box.add_child(UIStyle.make_label("HANDMADE ACCESSORIES", UIStyle.C_TWINKLE))
		for item in GameState.catalog.get("items", []):
			if not bool(item.get("atelier", false)):
				continue
			var iid: String = str(item["id"])
			var owned_a := GameState.owned_items.has(iid)
			var is_eq_a := (str(GameState.equipped.get("accessory", "")) == iid)
			var arow := PanelContainer.new()
			arow.add_theme_stylebox_override("panel", UIStyle.make_panel_box(
				UIStyle.C_NIGHT if is_eq_a else UIStyle.C_DEEP,
				UIStyle.C_GOLD if is_eq_a else UIStyle.C_PLUM, 1, 2))
			ws_list_box.add_child(arow)
			var ahb := HBoxContainer.new()
			ahb.add_theme_constant_override("separation", 3)
			arow.add_child(ahb)
			var aic := TextureRect.new()
			var aip := "res://assets/ui/icons/%s.png" % iid
			if ResourceLoader.exists(aip):
				aic.texture = load(aip)
			aic.custom_minimum_size = Vector2(18, 18)
			aic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			aic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			ahb.add_child(aic)
			var ainfo := VBoxContainer.new()
			ainfo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ainfo.add_theme_constant_override("separation", 1)
			ahb.add_child(ainfo)
			var anl := UIStyle.make_label(str(item["name"]), UIStyle.C_GLINT if is_eq_a else UIStyle.C_MOON)
			anl.clip_text = true
			ainfo.add_child(anl)
			var ast_parts: PackedStringArray = []
			var astats: Dictionary = item.get("stats", {})
			for sk in astats.keys():
				ast_parts.append("+%d %s" % [int(astats[sk]), str(sk).to_upper()])
			ainfo.add_child(UIStyle.make_label(" ".join(ast_parts), UIStyle.C_AMBER))
			if owned_a:
				var ab := UIStyle.make_button("ON" if is_eq_a else "WEAR", UIStyle.C_BURGUNDY if is_eq_a else UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, UIStyle.C_GLINT, 2)
				ab.custom_minimum_size = Vector2(30, 16)
				ab.pressed.connect(func():
					_play_sfx("cloth")
					GameState.equip_item(iid)
				)
				ahb.add_child(ab)
			else:
				var aprice := int(item.get("price", 0))
				var acan := GameState.tokens >= aprice
				var ab := UIStyle.make_button("%dT" % aprice, UIStyle.C_BURGUNDY if acan else UIStyle.C_VOID, UIStyle.C_GOLD if acan else UIStyle.C_NIGHT, UIStyle.C_TWINKLE if acan else UIStyle.C_PLUM, 2)
				ab.custom_minimum_size = Vector2(30, 16)
				ab.pressed.connect(func():
					if GameState.buy_item(iid):
						_play_sfx("token")
						_play_sfx("cloth")
					else:
						_play_sfx("tap")
				)
				ahb.add_child(ab)
		return

	if ws_tab == "gifts":
		ws_list_box.add_child(UIStyle.make_label("NELL'S CURIO GIFTS - Give to any troupe friend when talking!", UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))
		for g in GameState.catalog.get("gifts", []):
			var gid: String = str(g["id"])
			var gname: String = str(g["name"])
			var price := int(g.get("price", 5))
			var owned_cnt := GameState.get_gift_count(gid)
			var row := PanelContainer.new()
			row.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD if owned_cnt > 0 else UIStyle.C_PLUM, 1, 2))
			ws_list_box.add_child(row)
			var hb := HBoxContainer.new()
			hb.add_theme_constant_override("separation", 3)
			row.add_child(hb)
			var ic := TextureRect.new()
			var ip := "res://assets/ui/icons/%s.png" % gid
			if ResourceLoader.exists(ip):
				ic.texture = load(ip)
			ic.custom_minimum_size = Vector2(16, 16)
			ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			hb.add_child(ic)
			var info := VBoxContainer.new()
			info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			info.add_theme_constant_override("separation", 1)
			hb.add_child(info)
			var nl := UIStyle.make_label(gname + ((" (x%d)" % owned_cnt) if owned_cnt > 0 else ""), UIStyle.C_GLINT if owned_cnt > 0 else UIStyle.C_MOON)
			nl.clip_text = true
			info.add_child(nl)
			var hl := UIStyle.make_label(str(g.get("hint", "")), UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_LEFT, true)
			info.add_child(hl)
			var can_buy := GameState.tokens >= price
			var b := UIStyle.make_button("%dT" % price, UIStyle.C_BURGUNDY if can_buy else UIStyle.C_VOID, UIStyle.C_GOLD if can_buy else UIStyle.C_NIGHT, UIStyle.C_TWINKLE if can_buy else UIStyle.C_PLUM, 2)
			b.custom_minimum_size = Vector2(30, 16)
			b.pressed.connect(func():
				if GameState.buy_gift(gid):
					_play_sfx("token")
				else:
					_play_sfx("tap")
			)
			hb.add_child(b)
		return

	if ws_tab == "stats":
		ws_list_box.add_child(UIStyle.make_label("KEY ITEMS & STORIES", UIStyle.C_TWINKLE))
		ws_list_box.add_child(UIStyle.make_label("- Rusty Crowbar: " + ("OWNED" if GameState.has_crowbar else "In Midway"), UIStyle.C_MOON))
		ws_list_box.add_child(UIStyle.make_label("- Second Cart: " + ("OPEN" if GameState.second_cart_unlocked else "Blocked"), UIStyle.C_MOON))
		ws_list_box.add_child(UIStyle.make_label("- Troupe Ledger: " + ("FOUND" if bool(GameState.unlocks.get("ledger_found", false)) else "In 2nd Cart"), UIStyle.C_MOON))
		ws_list_box.add_child(UIStyle.make_label("- Crescent Hat: " + ("FOUND" if bool(GameState.unlocks.get("hat_crescent", false)) else "Hidden"), UIStyle.C_MOON))
		ws_list_box.add_child(UIStyle.make_label("- Vesper %d/3 | Marlowe %d/3" % [int(GameState.npc_stage.get("vesper", 1)), int(GameState.npc_stage.get("marlowe", 1))], UIStyle.C_PALE))
		ws_list_box.add_child(UIStyle.make_label("- Bram %d/3   | Nell %d/3" % [int(GameState.npc_stage.get("bram", 1)), int(GameState.npc_stage.get("nell", 1))], UIStyle.C_PALE))
		ws_list_box.add_child(UIStyle.make_label("- Sable %d/3  | Pietro %d/3" % [int(GameState.npc_stage.get("sable", 1)), int(GameState.npc_stage.get("pietro", 1))], UIStyle.C_PALE))
		ws_list_box.add_child(UIStyle.make_label("- Keepsakes: %d / %d" % [GameState.keepsakes.size(), GameState.catalog.get("keepsakes", []).size()], UIStyle.C_GOLD))
		ws_list_box.add_child(UIStyle.make_label("- Wardrobe Owned: %d items" % GameState.owned_items.size(), UIStyle.C_AMBER))
		ws_list_box.add_child(UIStyle.make_label("- Version: Sad Clown v1.0", UIStyle.C_TWINKLE))
		var b_cc := UIStyle.make_button("CURTAIN CALL & CREDITS", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 4)
		b_cc.custom_minimum_size = Vector2(0, 22)
		b_cc.pressed.connect(func():
			_play_sfx("choice")
			open_curtain_call(false)
		)
		ws_list_box.add_child(b_cc)
		_build_save_backup_section()
		return

	var items: Array = GameState.catalog.get("items", [])
	for item in items:
		var iid: String = item["id"]
		var slot: String = item["slot"]
		if ws_slot != "all" and slot != ws_slot:
			continue
		var owned := GameState.owned_items.has(iid)
		if ws_tab == "wardrobe" and not owned:
			continue
		if ws_tab == "shop" and (bool(item.get("starter", false)) or bool(item.get("special", false)) or bool(item.get("bond_only", false))):
			continue

		var row := PanelContainer.new()
		var is_eq := str(GameState.equipped.get(slot, "")) == iid
		row.add_theme_stylebox_override("panel", UIStyle.make_panel_box(
			UIStyle.C_NIGHT if is_eq else UIStyle.C_DEEP,
			UIStyle.C_GOLD if is_eq else UIStyle.C_PLUM, 1, 2))
		ws_list_box.add_child(row)

		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 3)
		row.add_child(hb)

		var ic := TextureRect.new()
		var ip := "res://assets/ui/icons/%s.png" % iid
		if ResourceLoader.exists(ip):
			ic.texture = load(ip)
		ic.custom_minimum_size = Vector2(16, 16)
		ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		hb.add_child(ic)

		var info := VBoxContainer.new()
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		info.add_theme_constant_override("separation", 1)
		hb.add_child(info)
		var nl := UIStyle.make_label(str(item["name"]), UIStyle.C_GLINT if is_eq else UIStyle.C_MOON)
		nl.clip_text = true
		info.add_child(nl)

		var st_parts: PackedStringArray = []
		var istats: Dictionary = item.get("stats", {})
		for sk in istats.keys():
			st_parts.append("+%d %s" % [int(istats[sk]), str(sk).to_upper()])
		info.add_child(UIStyle.make_label(" ".join(st_parts), UIStyle.C_AMBER))

		if ws_tab == "wardrobe":
			var b := UIStyle.make_button("ON" if is_eq else "WEAR", UIStyle.C_BURGUNDY if is_eq else UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, UIStyle.C_GLINT, 2)
			b.custom_minimum_size = Vector2(30, 16)
			b.pressed.connect(func():
				_play_sfx("cloth")
				GameState.equip_item(iid)
			)
			hb.add_child(b)
		else:
			if owned:
				var b := UIStyle.make_button("ON" if is_eq else "WEAR", UIStyle.C_NIGHT, UIStyle.C_TWILIGHT, UIStyle.C_PALE, 2)
				b.custom_minimum_size = Vector2(30, 16)
				b.pressed.connect(func():
					_play_sfx("cloth")
					GameState.equip_item(iid)
				)
				hb.add_child(b)
			else:
				var price := int(item.get("price", 0))
				var can_buy := GameState.tokens >= price
				var b := UIStyle.make_button("%dT" % price, UIStyle.C_BURGUNDY if can_buy else UIStyle.C_VOID, UIStyle.C_GOLD if can_buy else UIStyle.C_NIGHT, UIStyle.C_TWINKLE if can_buy else UIStyle.C_PLUM, 2)
				b.custom_minimum_size = Vector2(30, 16)
				b.pressed.connect(func():
					if GameState.buy_item(iid):
						_play_sfx("token")
						_play_sfx("cloth")
					else:
						_play_sfx("tap")
				)
				hb.add_child(b)


# -----------------------------------------------------------------------------
# 4. DECORATE OVERLAY (Works in BOTH Home Train Cart AND Second Cart!)
# -----------------------------------------------------------------------------

var _decor_list: VBoxContainer
var _decor_title: Label


func _build_decorate_overlay() -> void:
	decorate_overlay = PanelContainer.new()
	decorate_overlay.position = Vector2(10, 280)
	decorate_overlay.size = Vector2(VIEW_W - 20, 142)
	decorate_overlay.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 5))
	decorate_overlay.visible = false
	ui_layer.add_child(decorate_overlay)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 4)
	decorate_overlay.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	_decor_title = UIStyle.make_label("DECORATE CART", UIStyle.C_TWINKLE)
	_decor_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(_decor_title)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(16, 14)
	bx.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(bx)

	_decor_list = VBoxContainer.new()
	_decor_list.add_theme_constant_override("separation", 4)
	vb.add_child(_decor_list)


func open_decorate() -> void:
	_close_all_overlays()
	_decor_title.text = "DECORATE 2ND CART" if GameState.current_zone == "second_cart" else "DECORATE HOME CART"
	_refresh_decorate()
	decorate_overlay.visible = true
	_update_player_input_enabled()


func _refresh_decorate() -> void:
	for c in _decor_list.get_children():
		c.queue_free()
	var dec_cat: Dictionary = GameState.catalog.get("decor", {})
	var active_dec := GameState.get_decor_for_zone(GameState.current_zone)
	for slot in ["curtains", "rug", "cushions", "shelf"]:
		var opts: Array = dec_cat.get(slot, [])
		var unlocked_opts: Array = []
		for o in opts:
			if GameState.is_decor_unlocked(o):
				unlocked_opts.append(o)
		var cur_id := str(active_dec.get(slot, ""))
		var cur_name := cur_id
		var cur_idx := 0
		for i in range(unlocked_opts.size()):
			if str(unlocked_opts[i]["id"]) == cur_id:
				cur_idx = i
				cur_name = str(unlocked_opts[i]["name"])
				break

		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 3)
		_decor_list.add_child(hb)

		var lbl := UIStyle.make_label(slot.to_upper(), UIStyle.C_PALE)
		lbl.custom_minimum_size = Vector2(54, 14)
		hb.add_child(lbl)

		var val_btn := UIStyle.make_button(cur_name, UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 2)
		val_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var s_key: String = slot
		var next_idx := (cur_idx + 1) % maxi(1, unlocked_opts.size())
		var next_id := str(unlocked_opts[next_idx]["id"]) if unlocked_opts.size() > 0 else cur_id
		val_btn.pressed.connect(func():
			_play_sfx("cloth")
			GameState.set_decor(s_key, next_id, GameState.current_zone)
			_refresh_decorate()
		)
		hb.add_child(val_btn)


# -----------------------------------------------------------------------------
# 5. MAP OVERLAY
# -----------------------------------------------------------------------------

var _map_box: VBoxContainer


func _build_map_overlay() -> void:
	map_overlay = PanelContainer.new()
	map_overlay.position = Vector2(14, 48)
	map_overlay.size = Vector2(VIEW_W - 28, 336)
	map_overlay.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 6))
	map_overlay.visible = false
	ui_layer.add_child(map_overlay)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	map_overlay.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	var title := UIStyle.make_label("FAST TRAVEL TICKET", UIStyle.C_TWINKLE)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(16, 14)
	bx.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(bx)

	_map_box = VBoxContainer.new()
	_map_box.add_theme_constant_override("separation", 6)
	vb.add_child(_map_box)


func open_map() -> void:
	_close_all_overlays()
	for c in _map_box.get_children():
		c.queue_free()

	var zones := [
		{"id": "home_cart", "name": "HOME TRAIN CART", "desc": "Your cozy cart & mirror", "locked": false},
		{"id": "second_cart", "name": "SECOND CART", "desc": "Troupe ledger & decor" if GameState.second_cart_unlocked else "Blocked (Crowbar / BOLD 4)", "locked": not GameState.second_cart_unlocked},
		{"id": "midway", "name": "LANTERN MIDWAY", "desc": "Night circus, shop & NPCs", "locked": false},
		{"id": "fortune_tent", "name": "VELVET FORTUNE TENT", "desc": "Tarot, Lantern Toss, Sable & Pietro", "locked": false},
		{"id": "big_top", "name": "MOONLIT BIG TOP", "desc": "Center ring, Midnight Show & troupe", "locked": false},
		{"id": "station", "name": "STARLIT STATION", "desc": _station_map_desc(), "locked": false},
	]
	for z in zones:
		var zid: String = z["id"]
		var is_cur := GameState.current_zone == zid
		var b := UIStyle.make_button(
			("> " if is_cur else "") + z["name"] + "
" + z["desc"],
			UIStyle.C_BURGUNDY if is_cur else UIStyle.C_DEEP,
			UIStyle.C_GOLD if not z["locked"] else UIStyle.C_NIGHT,
			UIStyle.C_GLINT if is_cur else (UIStyle.C_MOON if not z["locked"] else UIStyle.C_PLUM),
			4
		)
		b.disabled = bool(z["locked"])
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.pressed.connect(func():
			_play_sfx("door")
			_close_all_overlays()
			load_zone(zid)
		)
		_map_box.add_child(b)

	map_overlay.visible = true
	_update_player_input_enabled()


# -----------------------------------------------------------------------------
# 6. COZY INTERACTIVE TUTORIAL OVERLAY (4 STEPS, SKIPPABLE & REPLAYABLE)
# -----------------------------------------------------------------------------

const TUTORIAL_STEPS := [
	{
		"title": "WELCOME TO YOUR CART",
		"body": "Tap anywhere on the rug to walk in any direction.

Tap the glowing LANTERN to toggle warm light, or tap THEME (top right) to switch color moods anytime.",
	},
	{
		"title": "YOUR FOUR STATS",
		"body": "MOON: Mystery, night intuition & hidden things.
TEARS: Melancholy grace, empathy & persuasion.
COZY: Warmth, charm & easing weary souls.
BOLD: Courage, sharp banter & stuck doors.",
	},
	{
		"title": "WARDROBE & TOKENS",
		"body": "Clothes aren't just pretty - coats, hats & charms boost your stats and change how folks greet you!

Spend Moon Tokens at SHOP (Nell's Boutique) or swap room decor in DECOR.",
	},
	{
		"title": "EXPLORE MIDWAY",
		"body": "Tap MAP to visit Lantern Midway, meet all 4 circus regulars across 3-part stories, earn tokens, and find a way past the jammed SECOND CART door!

Tap ? top-right anytime for hints.",
	},
]


func _build_tutorial_overlay() -> void:
	tutorial_overlay = Control.new()
	tutorial_overlay.position = Vector2.ZERO
	tutorial_overlay.size = Vector2(VIEW_W, VIEW_H)
	tutorial_overlay.visible = false
	ui_layer.add_child(tutorial_overlay)

	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.03, 0.09, 0.62)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	tutorial_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(10, 124)
	card.size = Vector2(VIEW_W - 20, 210)
	card.custom_minimum_size = Vector2(VIEW_W - 20, 210)
	card.clip_contents = true
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 7))
	tutorial_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	_tut_title_lbl = UIStyle.make_title_label("WELCOME", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	_tut_title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tut_title_lbl.clip_text = true
	hdr.add_child(_tut_title_lbl)

	var skip_btn := UIStyle.make_button("SKIP", UIStyle.C_DEEP, UIStyle.C_PLUM, UIStyle.C_PALE, 2)
	skip_btn.pressed.connect(func():
		_play_sfx("tap")
		GameState.set_tutorial_done(true)
		tutorial_overlay.visible = false
		_update_player_input_enabled()
	)
	hdr.add_child(skip_btn)

	_tut_body_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true)
	_tut_body_lbl.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(_tut_body_lbl)

	var nav := HBoxContainer.new()
	nav.add_theme_constant_override("separation", 4)
	vb.add_child(nav)

	_tut_prev_btn = UIStyle.make_button("< BACK", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_PALE, 3)
	_tut_prev_btn.pressed.connect(func():
		_play_sfx("tap")
		_tut_step = maxi(0, _tut_step - 1)
		_refresh_tutorial()
	)
	nav.add_child(_tut_prev_btn)

	_tut_step_lbl = UIStyle.make_label("1 / 4", UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_CENTER)
	_tut_step_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nav.add_child(_tut_step_lbl)

	_tut_next_btn = UIStyle.make_button("NEXT >", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 3)
	_tut_next_btn.pressed.connect(func():
		_play_sfx("choice")
		if _tut_step + 1 >= TUTORIAL_STEPS.size():
			GameState.set_tutorial_done(true)
			tutorial_overlay.visible = false
			_update_player_input_enabled()
			show_toast("Have fun! Tap ? anytime for the stat guide.")
		else:
			_tut_step += 1
			_refresh_tutorial()
	)
	nav.add_child(_tut_next_btn)


func open_tutorial(step: int = 0) -> void:
	_close_all_overlays()
	_tut_step = clampi(step, 0, TUTORIAL_STEPS.size() - 1)
	_refresh_tutorial()
	tutorial_overlay.visible = true
	_update_player_input_enabled()


func _refresh_tutorial() -> void:
	var st: Dictionary = TUTORIAL_STEPS[_tut_step]
	_tut_title_lbl.text = str(st["title"])
	_tut_body_lbl.text = str(st["body"])
	_tut_step_lbl.text = "%d / %d" % [_tut_step + 1, TUTORIAL_STEPS.size()]
	_tut_prev_btn.disabled = (_tut_step == 0)
	_tut_next_btn.text = "PLAY!" if (_tut_step + 1 >= TUTORIAL_STEPS.size()) else "NEXT >"


# -----------------------------------------------------------------------------
# 7. ALWAYS-ACCESSIBLE "?" STAT GUIDE & CONTROLS POPUP
# -----------------------------------------------------------------------------

func _build_guide_overlay() -> void:
	guide_overlay = Control.new()
	guide_overlay.position = Vector2.ZERO
	guide_overlay.size = Vector2(VIEW_W, VIEW_H)
	guide_overlay.visible = false
	ui_layer.add_child(guide_overlay)

	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.03, 0.09, 0.68)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.gui_input.connect(func(ev: InputEvent):
		if (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT) or (ev is InputEventScreenTouch and ev.pressed):
			_play_sfx("tap")
			guide_overlay.visible = false
			_update_player_input_enabled()
	)
	guide_overlay.add_child(dim)

	var panel := PanelContainer.new()
	panel.position = Vector2(8, 36)
	panel.size = Vector2(VIEW_W - 16, VIEW_H - 76)
	panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 6))
	guide_overlay.add_child(panel)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 5)
	panel.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	var title := UIStyle.make_title_label("CIRCUS GUIDE & STATS", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(22, 18)
	bx.pressed.connect(func():
		_play_sfx("tap")
		guide_overlay.visible = false
		_update_player_input_enabled()
	)
	hdr.add_child(bx)

	_guide_stats_box = VBoxContainer.new()
	_guide_stats_box.add_theme_constant_override("separation", 4)
	_guide_stats_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(_guide_stats_box)

	var replay_btn := UIStyle.make_button("REPLAY COZY TUTORIAL", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_TWINKLE, 3)
	replay_btn.pressed.connect(func():
		_play_sfx("tap")
		open_tutorial(0)
	)
	vb.add_child(replay_btn)


func open_guide() -> void:
	_refresh_guide()
	guide_overlay.visible = true
	_update_player_input_enabled()


func _refresh_guide() -> void:
	for c in _guide_stats_box.get_children():
		c.queue_free()
	var st := GameState.get_stats()
	var defs := [
		["MOON", st["moon"], UIStyle.C_TWILIGHT, "Mystery, night intuition & noticing hidden things."],
		["TEARS", st["tears"], UIStyle.C_TEAR, "Melancholy grace, empathy & heartfelt persuasion."],
		["COZY", st["cozy"], UIStyle.C_AMBER, "Warmth, charm & putting weary souls at ease."],
		["BOLD", st["bold"], UIStyle.C_BURNT, "Courage, sharp banter & prying open stuck doors."],
	]
	for d in defs:
		var box := PanelContainer.new()
		box.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_PLUM, 1, 3))
		var bvb := VBoxContainer.new()
		bvb.add_theme_constant_override("separation", 1)
		box.add_child(bvb)
		bvb.add_child(UIStyle.make_stat_row(d[0], d[1], d[2], 66))
		bvb.add_child(UIStyle.make_label(d[3], UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))
		_guide_stats_box.add_child(box)

	_guide_stats_box.add_child(UIStyle.make_label(
		"TIPS: Wear coats, hats & charms in BAG/SHOP to raise stats for dialogue checks. Find the Crowbar in Midway (or reach BOLD 4) to open the 2nd Cart!",
		UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true
	))


# -----------------------------------------------------------------------------
# 8. LIVE 4-SCHEME COLOR FILTER
# -----------------------------------------------------------------------------

func _build_color_scheme_filter() -> void:
	color_scheme_layer = CanvasLayer.new()
	color_scheme_layer.layer = 10
	add_child(color_scheme_layer)

	var bbc := BackBufferCopy.new()
	bbc.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	color_scheme_layer.add_child(bbc)

	color_scheme_rect = ColorRect.new()
	color_scheme_rect.position = Vector2.ZERO
	color_scheme_rect.size = Vector2(VIEW_W + 2, VIEW_H + 2)
	color_scheme_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	color_scheme_mat = ShaderMaterial.new()
	color_scheme_mat.shader = load("res://shaders/color_scheme.gdshader")
	color_scheme_rect.material = color_scheme_mat
	color_scheme_layer.add_child(color_scheme_rect)
	_apply_color_scheme()


func _apply_color_scheme() -> void:
	if color_scheme_mat == null:
		return
	var idx := GameState.COLOR_SCHEMES.find(GameState.color_scheme)
	color_scheme_mat.set_shader_parameter("scheme_id", float(maxi(0, idx)))
	if color_scheme_rect:
		color_scheme_rect.queue_redraw()


func _on_cycle_theme() -> void:
	_play_sfx("tap")
	var scheme := GameState.cycle_color_scheme()
	_apply_color_scheme()
	var pretty: String = str(GameState.COLOR_SCHEME_NAMES.get(scheme, scheme.capitalize()))
	show_toast("Theme: %s" % pretty)


# -----------------------------------------------------------------------------
# 9. TROUPE JOURNAL & BONDS OVERLAY (v0.3)
# -----------------------------------------------------------------------------

func _build_journal_overlay() -> void:
	journal_overlay = PanelContainer.new()
	journal_overlay.position = Vector2(4, 20)
	journal_overlay.size = Vector2(VIEW_W - 8, VIEW_H - 50)
	journal_overlay.custom_minimum_size = Vector2(VIEW_W - 8, VIEW_H - 50)
	journal_overlay.clip_contents = true
	journal_overlay.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 5))
	journal_overlay.visible = false
	ui_layer.add_child(journal_overlay)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 4)
	journal_overlay.add_child(vb)

	var hdr := HBoxContainer.new()
	hdr.add_theme_constant_override("separation", 4)
	vb.add_child(hdr)
	_journal_title_lbl = UIStyle.make_title_label("TROUPE JOURNAL - NIGHT 1", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 10)
	_journal_title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(_journal_title_lbl)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(16, 14)
	bx.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(bx)

	var tab_hb := HBoxContainer.new()
	tab_hb.add_theme_constant_override("separation", 4)
	vb.add_child(tab_hb)
	for td in [["bonds", "BONDS"], ["keepsakes", "KEEPSAKES"], ["scrapbook", "SCRAPBOOK"]]:
		var key: String = td[0]
		var btn := UIStyle.make_button(td[1], UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 2)
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.pressed.connect(func():
			_play_sfx("tap")
			_journal_tab = key
			_refresh_journal()
		)
		tab_hb.add_child(btn)
		_journal_tab_btns[key] = btn

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(sc)

	_journal_list = VBoxContainer.new()
	_journal_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_journal_list.add_theme_constant_override("separation", 4)
	sc.add_child(_journal_list)


func open_journal(tab: String = "bonds") -> void:
	_close_all_overlays()
	_journal_tab = tab
	_refresh_journal()
	journal_overlay.visible = true
	_update_player_input_enabled()


func _refresh_journal() -> void:
	if _journal_title_lbl:
		if _journal_tab == "scrapbook":
			_journal_title_lbl.text = "CIRCUS SCRAPBOOK - N%d" % GameState.night_count
		else:
			_journal_title_lbl.text = "TROUPE JOURNAL - NIGHT %d" % GameState.night_count
	for k in _journal_tab_btns.keys():
		var btn: Button = _journal_tab_btns[k]
		btn.add_theme_stylebox_override("normal", UIStyle.make_panel_box(
			UIStyle.C_BURGUNDY if k == _journal_tab else UIStyle.C_DEEP,
			UIStyle.C_GOLD if k == _journal_tab else UIStyle.C_BRASS, 1, 2))

	for c in _journal_list.get_children():
		c.queue_free()

	if _journal_tab == "bonds":
		var winfo := GameState.get_weather_info()
		var status_card := PanelContainer.new()
		status_card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_NIGHT, UIStyle.C_GOLD, 1, 3))
		_journal_list.add_child(status_card)
		var svb := VBoxContainer.new()
		svb.add_theme_constant_override("separation", 1)
		status_card.add_child(svb)
		svb.add_child(UIStyle.make_label("TONIGHT: %s" % str(winfo["name"]).to_upper(), UIStyle.C_TWINKLE))
		svb.add_child(UIStyle.make_label(str(winfo["bonus"]), UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_LEFT, true))
		svb.add_child(UIStyle.make_label("STARLIGHT GALA: " + GameState.get_gala_progress_text(), UIStyle.C_GLINT if GameState.is_starlight_gala_unlocked() else UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))
		_journal_list.add_child(UIStyle.make_label(
			"Talk to troupe regulars & play Fortune Tent games to deepen bonds. Rank 2 unlocks a wearable gift; Rank 3 unlocks cart decor!",
			UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))
		var npcs: Array = GameState.catalog.get("npcs", [])
		for n in npcs:
			var nid: String = str(n.get("id", ""))
			var prog := GameState.get_bond_progress_to_next(nid)
			var rank: int = int(prog["rank"])
			var frac: float = float(prog["frac"])

			var card := PanelContainer.new()
			card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(
				UIStyle.C_NIGHT if rank >= 2 else UIStyle.C_DEEP,
				UIStyle.C_GOLD if rank >= 2 else UIStyle.C_PLUM, 1, 3))
			_journal_list.add_child(card)

			var hb := HBoxContainer.new()
			hb.add_theme_constant_override("separation", 4)
			card.add_child(hb)

			var p_path := "res://assets/portrait/npc_%s.png" % nid
			if ResourceLoader.exists(p_path):
				var tr := TextureRect.new()
				tr.texture = load(p_path)
				tr.custom_minimum_size = Vector2(30, 36)
				tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
				tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
				hb.add_child(tr)

			var iv := VBoxContainer.new()
			iv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			iv.add_theme_constant_override("separation", 2)
			hb.add_child(iv)

			var moons := ""
			for mi in range(3):
				moons += "O " if mi < rank else ". "
			var top_l := UIStyle.make_label("%s  [%s] (%d/3)" % [str(n.get("name", "")).to_upper(), moons.strip_edges(), rank], UIStyle.C_TWINKLE)
			iv.add_child(top_l)
			iv.add_child(UIStyle.make_label(str(n.get("role", "")), UIStyle.C_AMBER))

			# Bond progress bar
			var bar_bg := ColorRect.new()
			bar_bg.color = UIStyle.C_VOID
			bar_bg.custom_minimum_size = Vector2(120, 5)
			var bar_fill := ColorRect.new()
			bar_fill.color = UIStyle.C_GOLD if rank >= 2 else UIStyle.C_TWILIGHT
			bar_fill.position = Vector2(1, 1)
			bar_fill.size = Vector2(maxf(2.0, 118.0 * frac), 3)
			bar_bg.add_child(bar_fill)
			iv.add_child(bar_bg)

			iv.add_child(UIStyle.make_label(str(n.get("blurb", "")), UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))
			var wr_name := str(GameState.BOND_WEARABLE_REWARDS.get(nid, {}).get("name", "Gift"))
			var dr_name := str(GameState.BOND_DECOR_REWARDS.get(nid, {}).get("name", "Decor"))
			var perk_txt := "R2: %s%s | R3: %s%s" % [
				wr_name, " [OK]" if rank >= 2 else "",
				dr_name, " [OK]" if rank >= 3 else "",
			]
			iv.add_child(UIStyle.make_label(perk_txt, UIStyle.C_GLINT if rank >= 2 else UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))
	elif _journal_tab == "scrapbook":
		_build_scrapbook_tab()
	else:
		var ks_list: Array = GameState.catalog.get("keepsakes", [])
		_journal_list.add_child(UIStyle.make_label(
			"KEEPSAKES: %d/%d | TOSS: %d | TAROT: %d | CHIME: %d/3" % [
				GameState.keepsakes.size(), ks_list.size(),
				int(GameState.minigame_stats.get("toss_best", 0)),
				int(GameState.minigame_stats.get("tarot_drawn", 0)),
				int(GameState.minigame_stats.get("music_box_best", 0)),
			], UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, true))
		for k in ks_list:
			var kid: String = str(k.get("id", ""))
			var found := GameState.keepsakes.has(kid)
			var card := PanelContainer.new()
			card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(
				UIStyle.C_NIGHT if found else UIStyle.C_DEEP,
				UIStyle.C_GOLD if found else UIStyle.C_PLUM, 1, 4))
			_journal_list.add_child(card)
			var kv := VBoxContainer.new()
			kv.add_theme_constant_override("separation", 2)
			card.add_child(kv)
			if found:
				kv.add_child(UIStyle.make_label("* " + str(k.get("name", "")).to_upper(), UIStyle.C_GLINT))
				kv.add_child(UIStyle.make_label("From: " + str(k.get("source", "")), UIStyle.C_AMBER))
				kv.add_child(UIStyle.make_label(str(k.get("desc", "")), UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))
			else:
				kv.add_child(UIStyle.make_label("??? (UNDISCOVERED)", UIStyle.C_PALE))
				kv.add_child(UIStyle.make_label("Hint: Explore " + str(k.get("source", "the circus")), UIStyle.C_PLUM, HORIZONTAL_ALIGNMENT_LEFT, true))


# -----------------------------------------------------------------------------
# 10. VELVET FORTUNE TENT MINI-GAMES (LANTERN RING TOSS & MIDNIGHT TAROT)
# -----------------------------------------------------------------------------

const TAROT_ARCANA := [
	{"name": "THE VELVET MOON", "stat": "moon", "tokens": 5, "bond": 2, "ks": "ks_velvet_moon", "reading": "Sable smiles: 'Quiet magic follows you tonight. Trust the softest lantern on the rail.'"},
	{"name": "THE MIDNIGHT TRAIN", "stat": "bold", "tokens": 5, "bond": 2, "ks": "ks_midnight_train", "reading": "Sable taps the copper border: 'An unscheduled door is ready to swing wide for a bold hand.'"},
	{"name": "THE SILVER JESTER", "stat": "tears", "tokens": 6, "bond": 2, "ks": "ks_silver_jester", "reading": "Sable murmurs: 'Laughter and ache wear the same painted grin - both make you beloved here.'"},
	{"name": "THE LANTERN MOTH", "stat": "cozy", "tokens": 4, "bond": 1, "ks": "ks_lantern_moth", "reading": "Sable grins dryly: 'You are drawn to warm lamps and velvet chairs. Hardly a flaw.'"},
	{"name": "THE PAPER CROWN", "stat": "bold", "tokens": 5, "bond": 1, "ks": "ks_paper_crown", "reading": "Sable winks: 'Royalty in a traveling circus belongs to whoever brings the warmest tea.'"},
	{"name": "THE QUIET PIERROT", "stat": "tears", "tokens": 4, "bond": 1, "ks": "", "reading": "Sable nods softly: 'Pause between acts. Even the moon rests behind clouds sometimes.'"},
]


func _build_minigame_overlay() -> void:
	minigame_overlay = PanelContainer.new()
	minigame_overlay.position = Vector2(4, 22)
	minigame_overlay.size = Vector2(VIEW_W - 8, VIEW_H - 54)
	minigame_overlay.custom_minimum_size = Vector2(VIEW_W - 8, VIEW_H - 54)
	minigame_overlay.clip_contents = true
	minigame_overlay.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 5))
	minigame_overlay.visible = false
	ui_layer.add_child(minigame_overlay)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 5)
	minigame_overlay.add_child(vb)

	var hdr := HBoxContainer.new()
	hdr.add_theme_constant_override("separation", 4)
	vb.add_child(hdr)
	var title := UIStyle.make_title_label("FORTUNE TENT", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(16, 14)
	bx.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(bx)

	var tab_hb := HBoxContainer.new()
	tab_hb.add_theme_constant_override("separation", 4)
	vb.add_child(tab_hb)
	for td in [["toss", "LANTERN TOSS"], ["tarot", "MIDNIGHT TAROT"]]:
		var key: String = td[0]
		var btn := UIStyle.make_button(td[1], UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 2)
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.pressed.connect(func():
			_play_sfx("tap")
			_switch_minigame_mode(key)
		)
		tab_hb.add_child(btn)
		_mg_tab_btns[key] = btn

	# --- A. Pietro's Lantern Ring Toss ---
	_mg_toss_root = VBoxContainer.new()
	_mg_toss_root.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_mg_toss_root.add_theme_constant_override("separation", 5)
	vb.add_child(_mg_toss_root)

	_mg_toss_root.add_child(UIStyle.make_label(
		"PIETRO'S BOOTH: Tap TOSS when the brass ring crosses the glowing center lantern!",
		UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))

	_toss_info_lbl = UIStyle.make_label("RINGS LEFT: 3  |  ROUND: 0 TK", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER)
	_mg_toss_root.add_child(_toss_info_lbl)

	_toss_arena = Control.new()
	_toss_arena.custom_minimum_size = Vector2(VIEW_W - 22, 138)
	_toss_arena.mouse_filter = Control.MOUSE_FILTER_STOP
	_toss_arena.draw.connect(_draw_toss_arena)
	_toss_arena.gui_input.connect(func(ev: InputEvent):
		if (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT) or (ev is InputEventScreenTouch and ev.pressed):
			if _toss_active:
				_on_toss_ring()
	)
	_mg_toss_root.add_child(_toss_arena)

	_toss_result_lbl = UIStyle.make_label("Ready! Aim for the gold bullseye lantern.", UIStyle.C_GLINT, HORIZONTAL_ALIGNMENT_CENTER, true)
	_toss_result_lbl.custom_minimum_size = Vector2(0, 34)
	_mg_toss_root.add_child(_toss_result_lbl)

	_toss_btn = UIStyle.make_button("TOSS BRASS RING!", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 5)
	_toss_btn.pressed.connect(_on_toss_ring)
	_mg_toss_root.add_child(_toss_btn)

	# --- B. Sable's Midnight Tarot ---
	_mg_tarot_root = VBoxContainer.new()
	_mg_tarot_root.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_mg_tarot_root.add_theme_constant_override("separation", 6)
	vb.add_child(_mg_tarot_root)

	_mg_tarot_root.add_child(UIStyle.make_label(
		"SABLE'S TABLE: Choose one of three candlelit arcana cards to reveal your midnight fortune.",
		UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))

	_tarot_cards_hb = HBoxContainer.new()
	_tarot_cards_hb.add_theme_constant_override("separation", 5)
	_tarot_cards_hb.custom_minimum_size = Vector2(0, 118)
	_mg_tarot_root.add_child(_tarot_cards_hb)

	_tarot_title_lbl = UIStyle.make_title_label("PICK A CARD", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER, 11)
	_mg_tarot_root.add_child(_tarot_title_lbl)

	_tarot_desc_lbl = UIStyle.make_label(
		"Each reading awards Moon Tokens, a small stat whisper, Sable Bond, and rare Journal Keepsakes.",
		UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_CENTER, true)
	_tarot_desc_lbl.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_mg_tarot_root.add_child(_tarot_desc_lbl)

	_tarot_again_btn = UIStyle.make_button("SHUFFLE & DRAW AGAIN", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 4)
	_tarot_again_btn.pressed.connect(func():
		_play_sfx("choice")
		_reset_tarot_table()
	)
	_mg_tarot_root.add_child(_tarot_again_btn)


func open_minigame(mode: String = "toss") -> void:
	_close_all_overlays()
	_switch_minigame_mode(mode)
	minigame_overlay.visible = true
	_update_player_input_enabled()


func _switch_minigame_mode(mode: String) -> void:
	_mg_mode = mode
	for k in _mg_tab_btns.keys():
		var btn: Button = _mg_tab_btns[k]
		btn.add_theme_stylebox_override("normal", UIStyle.make_panel_box(
			UIStyle.C_BURGUNDY if k == mode else UIStyle.C_DEEP,
			UIStyle.C_GOLD if k == mode else UIStyle.C_BRASS, 1, 2))
	_mg_toss_root.visible = (mode == "toss")
	_mg_tarot_root.visible = (mode == "tarot")
	if mode == "toss":
		_reset_toss_round()
	else:
		_toss_active = false
		_reset_tarot_table()


func _reset_toss_round() -> void:
	_toss_left = 3
	_toss_score = 0
	_toss_cursor = 0.15
	_toss_dir = 1.0
	_toss_speed = 1.12
	_toss_active = true
	_toss_ring_anim = 0.0
	_toss_last_hit = ""
	_toss_info_lbl.text = "RINGS LEFT: 3  |  ROUND: 0 TK"
	_toss_result_lbl.text = "Tap TOSS when the brass ring aligns with the gold center lantern!"
	_toss_btn.text = "TOSS BRASS RING!"
	if _toss_arena:
		_toss_arena.queue_redraw()


func _on_toss_ring() -> void:
	if not _toss_active:
		_play_sfx("tap")
		_reset_toss_round()
		return
	_play_sfx("lantern")
	_toss_left -= 1
	_toss_ring_x = _toss_cursor
	_toss_ring_anim = 1.0
	var dist := absf(_toss_cursor - 0.5)
	var earned := 1
	var bond_gain := 1
	if dist <= 0.095:
		earned = 7
		bond_gain = 2
		_toss_last_hit = "BULLSEYE! +7 Moon Tokens!"
		_play_sfx("token")
		if randf() < 0.5:
			GameState.add_stat_bonuses({"bold": 1})
			_toss_last_hit += " (+1 BOLD)"
		if not GameState.keepsakes.has("ks_lantern_moth"):
			GameState.grant_keepsake("ks_lantern_moth")
		elif not GameState.keepsakes.has("ks_paper_crown"):
			GameState.grant_keepsake("ks_paper_crown")
		elif not GameState.keepsakes.has("ks_silver_jester"):
			GameState.grant_keepsake("ks_silver_jester")
	elif dist <= 0.23:
		earned = 4
		bond_gain = 1
		_toss_last_hit = "WARM RING! +4 Moon Tokens!"
		_play_sfx("token")
	else:
		earned = 1
		bond_gain = 0
		_toss_last_hit = "CLINK! +1 Token - steady wrist!"

	_toss_score += earned
	GameState.add_tokens(earned)
	if bond_gain > 0:
		GameState.add_bond("pietro", bond_gain)
	_toss_speed = minf(1.65, _toss_speed + 0.16)
	_toss_info_lbl.text = "RINGS LEFT: %d  |  ROUND: %d TK" % [_toss_left, _toss_score]
	_toss_result_lbl.text = _toss_last_hit

	if _toss_left <= 0:
		_toss_active = false
		GameState.minigame_stats["toss_played"] = int(GameState.minigame_stats.get("toss_played", 0)) + 1
		GameState.record_favor_action("toss")
		if _toss_score > int(GameState.minigame_stats.get("toss_best", 0)):
			GameState.minigame_stats["toss_best"] = _toss_score
		var fest_txt := ""
		if GameState.current_weather == "lantern_festival":
			_toss_score += 3
			GameState.add_tokens(3)
			fest_txt = " (+3 Festival!)"
		GameState.save_game()
		_toss_result_lbl.text = "ROUND DONE! Won %d Moon Tokens%s!\nPietro cheers: 'Encore anytime!'" % [_toss_score, fest_txt]
		_toss_btn.text = "PLAY ANOTHER ROUND"


func _draw_toss_arena() -> void:
	if not _toss_arena:
		return
	var sz := _toss_arena.size
	var w := sz.x
	var h := sz.y
	# Velvet booth backdrop
	_toss_arena.draw_rect(Rect2(0, 0, w, h), Color(0.06, 0.04, 0.12, 1.0))
	_toss_arena.draw_rect(Rect2(1, 1, w - 2, h - 2), UIStyle.C_BRASS, false, 1.0)

	# Hanging bar + 3 warm glowing carnival lanterns
	_toss_arena.draw_line(Vector2(10, 14), Vector2(w - 10, 14), UIStyle.C_BRASS, 2.0)
	var lanterns := [
		{"x": w * 0.22, "r": 11.0, "col": Color(0.82, 0.50, 0.24)},
		{"x": w * 0.50, "r": 15.0, "col": Color(1.0, 0.84, 0.42)},
		{"x": w * 0.78, "r": 11.0, "col": Color(0.82, 0.50, 0.24)},
	]
	for lt in lanterns:
		var lx: float = lt["x"]
		var lr: float = lt["r"]
		var lcol: Color = lt["col"]
		_toss_arena.draw_line(Vector2(lx, 14), Vector2(lx, 42 - lr), UIStyle.C_BRASS, 1.0)
		_toss_arena.draw_circle(Vector2(lx, 48), lr + 7.0, Color(lcol.r, lcol.g, lcol.b, 0.18))
		_toss_arena.draw_circle(Vector2(lx, 48), lr, lcol)
		_toss_arena.draw_circle(Vector2(lx, 48), lr * 0.5, Color(1.0, 0.96, 0.80))

	# Timing rail at bottom
	var rail_y := h - 32.0
	var rail_x0 := 14.0
	var rail_w := w - 28.0
	_toss_arena.draw_rect(Rect2(rail_x0, rail_y - 6, rail_w, 12), Color(0.14, 0.09, 0.22))
	# Warm inner zone
	_toss_arena.draw_rect(Rect2(rail_x0 + rail_w * 0.27, rail_y - 5, rail_w * 0.46, 10), Color(0.62, 0.34, 0.18))
	# Gold bullseye zone
	_toss_arena.draw_rect(Rect2(rail_x0 + rail_w * 0.405, rail_y - 6, rail_w * 0.19, 12), UIStyle.C_GOLD)
	_toss_arena.draw_rect(Rect2(rail_x0, rail_y - 6, rail_w, 12), UIStyle.C_MOON, false, 1.0)

	# Oscillating brass ring cursor
	var cx := rail_x0 + rail_w * _toss_cursor
	_toss_arena.draw_circle(Vector2(cx, rail_y), 8.0, UIStyle.C_TWINKLE)
	_toss_arena.draw_circle(Vector2(cx, rail_y), 4.5, Color(0.10, 0.06, 0.18))

	# Animated flying ring arc on toss
	if _toss_ring_anim > 0.0:
		var t := 1.0 - _toss_ring_anim
		var rx := rail_x0 + rail_w * _toss_ring_x
		var ry := lerpf(rail_y, 48.0, t) - sin(t * PI) * 24.0
		_toss_arena.draw_arc(Vector2(rx, ry), 10.0 - t * 2.0, 0.0, TAU, 20, UIStyle.C_GLINT, 2.0)


func _reset_tarot_table() -> void:
	_tarot_drawn = false
	_tarot_title_lbl.text = "CHOOSE A CARD"
	_tarot_desc_lbl.text = "Tap any of the three glowing velvet cards on Sable's table."
	_tarot_again_btn.visible = false
	for c in _tarot_cards_hb.get_children():
		c.queue_free()
	var numerals := ["I", "II", "III"]
	for i in range(3):
		var b := UIStyle.make_button("\n*\n%s\n*" % numerals[i], UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 4)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_vertical = Control.SIZE_EXPAND_FILL
		var card_idx := i
		b.pressed.connect(func(): _on_pick_tarot_card(card_idx))
		_tarot_cards_hb.add_child(b)


func _on_pick_tarot_card(idx: int) -> void:
	if _tarot_drawn:
		return
	_tarot_drawn = true
	_play_sfx("tarot")
	var pick: Dictionary = TAROT_ARCANA[randi() % TAROT_ARCANA.size()]
	var tk := int(pick["tokens"])
	var nightly_bonus := false
	if not GameState.nightly_tarot_bonus_used:
		GameState.nightly_tarot_bonus_used = true
		tk += 2
		nightly_bonus = true
	if GameState.current_weather == "lantern_festival":
		tk += 3
	var stat_k := str(pick["stat"])
	var b_pts := int(pick["bond"])
	var ks_id := str(pick["ks"])

	GameState.add_tokens(tk)
	GameState.add_stat_bonuses({stat_k: 1})
	GameState.add_bond("sable", b_pts)
	GameState.minigame_stats["tarot_drawn"] = int(GameState.minigame_stats.get("tarot_drawn", 0)) + 1
	GameState.record_favor_action("tarot")
	var got_ks := false
	if ks_id != "":
		got_ks = GameState.grant_keepsake(ks_id)
	GameState.save_game()
	_play_sfx("token")

	for i in range(_tarot_cards_hb.get_child_count()):
		var btn: Button = _tarot_cards_hb.get_child(i)
		if i == idx:
			btn.text = "*\nDRAWN\n*"
			btn.add_theme_stylebox_override("normal", UIStyle.make_panel_box(UIStyle.C_BURGUNDY, UIStyle.C_GLINT, 1, 4))
		else:
			btn.disabled = true

	_tarot_title_lbl.text = str(pick["name"])
	var extra := "\n(+%d Tokens%s, +1 %s, +%d Sable Bond%s)" % [
		tk, " incl. Nightly Bonus" if nightly_bonus else "", stat_k.to_upper(), b_pts,
		", New Keepsake!" if got_ks else "",
	]
	_tarot_desc_lbl.text = str(pick["reading"]) + extra
	_tarot_again_btn.visible = true


# =============================================================================
# v0.4 COZY ILLUSTRATED TITLE SCREEN
# =============================================================================

func _build_title_overlay() -> void:
	title_overlay = Control.new()
	title_overlay.position = Vector2.ZERO
	title_overlay.size = Vector2(VIEW_W, VIEW_H)
	title_overlay.visible = false
	ui_layer.add_child(title_overlay)

	var bg := TextureRect.new()
	bg.texture = load("res://assets/env/big_top.png")
	bg.position = Vector2.ZERO
	bg.size = Vector2(VIEW_W, VIEW_H)
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	title_overlay.add_child(bg)

	# Cozy twilight vignette for crisp title readability
	var vig := ColorRect.new()
	vig.position = Vector2.ZERO
	vig.size = Vector2(VIEW_W, VIEW_H)
	vig.color = Color(0.04, 0.02, 0.09, 0.56)
	title_overlay.add_child(vig)

	# Top-right quick THEME & SND buttons right on Title Screen
	var top_hb := HBoxContainer.new()
	top_hb.position = Vector2(VIEW_W - 88, 10)
	top_hb.size = Vector2(80, 18)
	top_hb.add_theme_constant_override("separation", 4)
	title_overlay.add_child(top_hb)

	_title_snd_btn = UIStyle.make_button("SND", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 2)
	_title_snd_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_title_snd_btn.pressed.connect(_on_toggle_mute)
	top_hb.add_child(_title_snd_btn)

	_title_theme_btn = UIStyle.make_button("THEME", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 2)
	_title_theme_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_title_theme_btn.pressed.connect(_on_cycle_theme)
	top_hb.add_child(_title_theme_btn)

	# Vintage gilded title card
	var card := PanelContainer.new()
	card.position = Vector2(14, 108)
	card.size = Vector2(VIEW_W - 28, 86)
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(Color(0.08, 0.04, 0.14, 0.88), UIStyle.C_GOLD, 2, 8))
	title_overlay.add_child(card)

	var cvb := VBoxContainer.new()
	cvb.alignment = BoxContainer.ALIGNMENT_CENTER
	cvb.add_theme_constant_override("separation", 4)
	card.add_child(cvb)

	var star_lbl := UIStyle.make_label("*  *  *", UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_CENTER)
	cvb.add_child(star_lbl)

	var title_lbl := UIStyle.make_title_label("SAD CLOWN", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER, 20)
	cvb.add_child(title_lbl)

	var sub_lbl := UIStyle.make_label("A Twilight Circus Keepsake", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_CENTER)
	cvb.add_child(sub_lbl)

	# Action buttons stack
	var btn_box := VBoxContainer.new()
	btn_box.position = Vector2(24, 272)
	btn_box.size = Vector2(VIEW_W - 48, 156)
	btn_box.add_theme_constant_override("separation", 7)
	title_overlay.add_child(btn_box)

	_title_continue_btn = UIStyle.make_button("CONTINUE (NIGHT 1)", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 6)
	_title_continue_btn.custom_minimum_size = Vector2(0, 28)
	_title_continue_btn.pressed.connect(func():
		_ensure_audio_started()
		_play_sfx("choice")
		_close_all_overlays()
		load_zone(GameState.current_zone, true)
		if not GameState.tutorial_done and GameState.current_zone == "home_cart":
			open_tutorial(0)
	)
	btn_box.add_child(_title_continue_btn)

	_title_new_btn = UIStyle.make_button("NEW GAME", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_MOON, 6)
	_title_new_btn.custom_minimum_size = Vector2(0, 26)
	_title_new_btn.pressed.connect(func():
		_ensure_audio_started()
		_play_sfx("tap")
		if GameState.created_character:
			_title_confirm_hb.visible = true
		else:
			_close_all_overlays()
			open_creator(true)
	)
	btn_box.add_child(_title_new_btn)

	_title_confirm_hb = HBoxContainer.new()
	_title_confirm_hb.add_theme_constant_override("separation", 4)
	_title_confirm_hb.visible = false
	btn_box.add_child(_title_confirm_hb)

	var b_yes := UIStyle.make_button("START FRESH", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 4)
	b_yes.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_yes.pressed.connect(func():
		_play_sfx("choice")
		GameState.reset_for_new_game()
		_title_confirm_hb.visible = false
		_close_all_overlays()
		load_zone("home_cart", false)
		open_creator(true)
	)
	_title_confirm_hb.add_child(b_yes)

	var b_no := UIStyle.make_button("KEEP SAVE", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_PALE, 4)
	b_no.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_no.pressed.connect(func():
		_play_sfx("tap")
		_title_confirm_hb.visible = false
	)
	_title_confirm_hb.add_child(b_no)

	var b_title_cc := UIStyle.make_button("CURTAIN CALL / CREDITS", UIStyle.C_MIDNIGHT, UIStyle.C_BRASS, UIStyle.C_TWINKLE, 5)
	b_title_cc.custom_minimum_size = Vector2(0, 24)
	b_title_cc.pressed.connect(func():
		_ensure_audio_started()
		_play_sfx("choice")
		open_curtain_call(true)
	)
	btn_box.add_child(b_title_cc)

	var foot := UIStyle.make_label("v1.0 - Archadia Twilight Troupe", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER)
	foot.position = Vector2(0, VIEW_H - 20)
	foot.size = Vector2(VIEW_W, 14)
	title_overlay.add_child(foot)


func open_title_screen() -> void:
	_close_all_overlays()
	_title_confirm_hb.visible = false
	_title_continue_btn.visible = GameState.created_character
	_title_continue_btn.text = "CONTINUE (NIGHT %d)" % GameState.night_count
	_title_snd_btn.text = "OFF" if GameState.muted else "SND"
	_switch_bgm("tent")
	title_overlay.visible = true
	_update_player_input_enabled()


# =============================================================================
# v0.4 REST UNTIL NEXT NIGHT (COZY BEDTIME LOOP)
# =============================================================================

func _build_rest_overlay() -> void:
	rest_overlay = Control.new()
	rest_overlay.position = Vector2.ZERO
	rest_overlay.size = Vector2(VIEW_W, VIEW_H)
	rest_overlay.visible = false
	ui_layer.add_child(rest_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.08, 0.92)
	rest_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(16, 138)
	card.size = Vector2(VIEW_W - 32, 184)
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 10))
	rest_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 10)
	card.add_child(vb)

	_rest_title_lbl = UIStyle.make_title_label("TWILIGHT LULLABY", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER, 13)
	vb.add_child(_rest_title_lbl)

	_rest_body_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_CENTER, true)
	vb.add_child(_rest_body_lbl)

	_rest_btn = UIStyle.make_button("WAKE TO NEW NIGHT", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 6)
	_rest_btn.pressed.connect(func():
		_play_sfx("lantern")
		_close_all_overlays()
		load_zone("home_cart", true)
		show_toast("Night %d begins! Tarot & Big Top nightly bonuses refreshed." % GameState.night_count)
	)
	vb.add_child(_rest_btn)


func open_rest_night() -> void:
	_close_all_overlays()
	var old_n := GameState.night_count
	var new_n := GameState.rest_until_next_night()
	encounter_cooldown = 0.0
	_play_sfx("lullaby")
	var winfo := GameState.get_weather_info()
	_rest_title_lbl.text = "NIGHT %d ENDS..." % old_n
	_rest_body_lbl.text = "Lanterns dim across the rails as the velvet curtains settle.\n\nNight %d: %s!\n%s\n(%s)" % [new_n, str(winfo["name"]), str(winfo["desc"]), str(winfo["bonus"])]
	_rest_btn.text = "WAKE TO NIGHT %d" % new_n
	rest_overlay.visible = true
	_update_player_input_enabled()


# =============================================================================
# v0.4 MIDNIGHT STAGE SHOW (MOONLIT BIG TOP CENTER RING)
# =============================================================================

const STAGE_ACTS := [
	{
		"id": "mime",
		"name": "Moonlit Mime",
		"stat": "moon",
		"desc": "Trace a silver crescent in the quiet spotlight.",
		"beats": [
			"You step onto the burgundy carpet and catch an invisible falling star in both gloved hands. The whole big top hushes.",
			"Vesper leans forward on the bleacher rail, smiling softly: \"Look at that stillness - pure midnight poetry.\"",
			"Sable whispers from the shadows as you release the star upward: \"Even the lantern moths stopped to watch.\"",
		],
	},
	{
		"id": "soliloquy",
		"name": "Velvet Soliloquy",
		"stat": "tears",
		"desc": "Speak a bittersweet clown's monologue to the dome.",
		"beats": [
			"Beneath the golden beam, you recite a tender tale of trains that travel only when the moon is half-full.",
			"Marlowe wipes his eyes with a soot-stained cuff: \"Gets me right in the ribs every single time.\"",
			"Nell dabs a silk handkerchief and calls out warmly: \"Bravo, darling - not a dry eye in the bleachers!\"",
		],
	},
	{
		"id": "waltz",
		"name": "Lantern Waltz",
		"stat": "cozy",
		"desc": "Spin a warm, inviting dance with brass lantern light.",
		"beats": [
			"You sweep across the sawdust circle in an easy, unhurried waltz, trailing ribbons of warm amber glow.",
			"Bram taps a steady beat against the wooden bleacher with his boot: \"Now that's a rhythm that warms the bones.\"",
			"Pietro beams with both arms flung wide: \"Magnificent! Like a hearth fire dancing under the stars!\"",
		],
	},
	{
		"id": "bow",
		"name": "Starlit Bow",
		"stat": "bold",
		"desc": "Command the ring with a fearless theatrical flourish.",
		"beats": [
			"You stride to dead center, tip your chin to the starry canvas dome, and sweep into an unforgettable theatrical bow!",
			"Pietro leaps to his feet cheering: \"WHAT PRESENCE! WHAT FLAIR! Give them the spotlight, everyone!\"",
			"Vesper and Marlowe clap in unison as golden dust drifts down from the high rafters around you.",
		],
	},
]


func _build_stage_show_overlay() -> void:
	stage_show_overlay = PanelContainer.new()
	stage_show_overlay.position = Vector2(6, 22)
	stage_show_overlay.size = Vector2(VIEW_W - 12, VIEW_H - 54)
	stage_show_overlay.custom_minimum_size = Vector2(VIEW_W - 12, VIEW_H - 54)
	stage_show_overlay.clip_contents = true
	stage_show_overlay.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 6))
	stage_show_overlay.visible = false
	ui_layer.add_child(stage_show_overlay)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 5)
	stage_show_overlay.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	_show_title_lbl = UIStyle.make_title_label("MIDNIGHT STAGE SHOW", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 10)
	_show_title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(_show_title_lbl)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(16, 14)
	bx.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(bx)

	# Spotlight stage frame with player's customized adult clown portrait
	var pf := PanelContainer.new()
	pf.custom_minimum_size = Vector2(188, 126)
	pf.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 2))
	vb.add_child(pf)
	var pbg := TextureRect.new()
	pbg.texture = load("res://assets/env/big_top.png")
	pbg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	pbg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pbg.set_anchors_preset(Control.PRESET_FULL_RECT)
	pbg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	pf.add_child(pbg)
	_show_portrait = PortraitView.new()
	_show_portrait.custom_minimum_size = Vector2(180, 120)
	pf.add_child(_show_portrait)

	_show_body_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true)
	_show_body_lbl.custom_minimum_size = Vector2(186, 62)
	vb.add_child(_show_body_lbl)

	_show_actions_box = VBoxContainer.new()
	_show_actions_box.add_theme_constant_override("separation", 4)
	vb.add_child(_show_actions_box)


func open_stage_show() -> void:
	_close_all_overlays()
	_show_portrait.show_player()
	_show_title_lbl.text = "MIDNIGHT STAGE SHOW"
	var bonus_note := " (Nightly First-Show Bonus Ready!)" if not GameState.nightly_show_bonus_used else ""
	_show_body_lbl.text = "Step into the golden center ring! Pick one of four cozy acts to perform for the whole troupe.%s" % bonus_note
	for c in _show_actions_box.get_children():
		c.queue_free()
	var st := GameState.get_stats()
	for act in STAGE_ACTS:
		var a_ref: Dictionary = act
		var sk: String = str(act["stat"])
		var b := UIStyle.make_button(
			"%s [%s %d]\n%s" % [str(act["name"]), sk.to_upper(), int(st.get(sk, 1)), str(act["desc"])],
			UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 4
		)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.pressed.connect(func(): _start_stage_act(a_ref))
		_show_actions_box.add_child(b)
	stage_show_overlay.visible = true
	_update_player_input_enabled()


func _start_stage_act(act: Dictionary) -> void:
	_play_sfx("choice")
	_show_act = act
	_show_beat = 0
	_render_stage_beat()


func _render_stage_beat() -> void:
	var beats: Array = _show_act.get("beats", [])
	_show_title_lbl.text = "%s (%d/3)" % [str(_show_act.get("name", "ACT")).to_upper(), _show_beat + 1]
	_show_body_lbl.text = str(beats[_show_beat])
	for c in _show_actions_box.get_children():
		c.queue_free()
	if _show_beat < beats.size() - 1:
		var b_next := UIStyle.make_button("NEXT BEAT >", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 5)
		b_next.pressed.connect(func():
			_play_sfx("tap")
			_show_beat += 1
			_render_stage_beat()
		)
		_show_actions_box.add_child(b_next)
	else:
		var b_fin := UIStyle.make_button("TAKE YOUR FINAL BOW!", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 5)
		b_fin.pressed.connect(func(): _finish_stage_show())
		_show_actions_box.add_child(b_fin)


func _finish_stage_show() -> void:
	_play_sfx("applause")
	var st := GameState.get_stats()
	var sk: String = str(_show_act.get("stat", "cozy"))
	var stat_val := int(st.get(sk, 1))
	var eq_count := 0
	for slot in GameState.equipped.keys():
		if str(GameState.equipped[slot]) != "":
			eq_count += 1
	var score := stat_val * 2 + eq_count
	var rating := "GENTLE APPLAUSE"
	var tokens_won := 5
	if score >= 10:
		rating = "STANDING OVATION!"
		tokens_won = 10
		GameState.stage_ovations += 1
	elif score >= 7:
		rating = "WARM ENCORE!"
		tokens_won = 7

	var nightly_txt := ""
	if not GameState.nightly_show_bonus_used:
		GameState.nightly_show_bonus_used = true
		tokens_won += 3
		nightly_txt = " (+3 Nightly Bonus!)"
	if GameState.current_weather == "starfall":
		tokens_won += 2
		nightly_txt += " (+2 Starfall!)"
	elif GameState.current_weather == "lantern_festival":
		tokens_won += 3
		nightly_txt += " (+3 Festival!)"

	GameState.stage_shows_played += 1
	GameState.add_tokens(tokens_won)
	GameState.record_favor_action("show")
	for nid in ["vesper", "marlowe", "bram", "nell", "sable", "pietro"]:
		GameState.add_bond(nid, 1)

	var ks_notes: PackedStringArray = []
	if GameState.grant_keepsake("ks_spotlight_ribbon"):
		ks_notes.append("The Spotlight Ribbon")
	if (rating == "STANDING OVATION!" or GameState.stage_shows_played >= 2) and GameState.grant_keepsake("ks_encore_rose"):
		ks_notes.append("Encore Rose")
	GameState.save_game()

	_show_title_lbl.text = rating
	var ks_line := ("\nNew Keepsake: " + ", ".join(ks_notes) + "!") if ks_notes.size() > 0 else ""
	_show_body_lbl.text = "The bleachers erupt in warm cheers from Vesper, Marlowe, Bram, Nell, Sable & Pietro!\n\nEarned +%d Moon Tokens%s and +1 Bond XP with the whole troupe!%s" % [tokens_won, nightly_txt, ks_line]

	for c in _show_actions_box.get_children():
		c.queue_free()
	var b_again := UIStyle.make_button("PERFORM ANOTHER ACT", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 4)
	b_again.pressed.connect(func():
		_play_sfx("tap")
		open_stage_show()
	)
	_show_actions_box.add_child(b_again)
	var b_done := UIStyle.make_button("LEAVE THE RING", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 4)
	b_done.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	_show_actions_box.add_child(b_done)


# =============================================================================
# v0.4 KEEPSAKE POSTCARD / PHOTO MODE
# =============================================================================

func _build_postcard_overlay() -> void:
	postcard_overlay = Control.new()
	postcard_overlay.position = Vector2.ZERO
	postcard_overlay.size = Vector2(VIEW_W, VIEW_H)
	postcard_overlay.visible = false
	ui_layer.add_child(postcard_overlay)

	var backdrop_dim := ColorRect.new()
	backdrop_dim.position = Vector2.ZERO
	backdrop_dim.size = Vector2(VIEW_W, VIEW_H)
	backdrop_dim.color = Color(0.03, 0.02, 0.07, 0.96)
	postcard_overlay.add_child(backdrop_dim)

	# Full vintage gilded postcard frame
	var outer := PanelContainer.new()
	outer.position = Vector2(8, 16)
	outer.size = Vector2(VIEW_W - 16, VIEW_H - 60)
	outer.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 6))
	postcard_overlay.add_child(outer)

	var inner := Control.new()
	inner.set_anchors_preset(Control.PRESET_FULL_RECT)
	outer.add_child(inner)

	_pc_bg = TextureRect.new()
	_pc_bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	_pc_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_pc_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_pc_bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	inner.add_child(_pc_bg)

	# Soft gradient shade so clown portrait pops cleanly
	var shade := ColorRect.new()
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.color = Color(0.05, 0.03, 0.11, 0.34)
	inner.add_child(shade)

	# Top vintage postcard header banner
	var hdr_box := PanelContainer.new()
	hdr_box.position = Vector2(8, 10)
	hdr_box.size = Vector2(VIEW_W - 44, 34)
	hdr_box.add_theme_stylebox_override("panel", UIStyle.make_panel_box(Color(0.08, 0.04, 0.14, 0.88), UIStyle.C_GOLD, 1, 4))
	inner.add_child(hdr_box)

	var hdr_vb := VBoxContainer.new()
	hdr_vb.alignment = BoxContainer.ALIGNMENT_CENTER
	hdr_box.add_child(hdr_vb)
	var pc_title := UIStyle.make_title_label("SAD CLOWN", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER, 12)
	hdr_vb.add_child(pc_title)
	_pc_scene_lbl = UIStyle.make_label("MOONLIT BIG TOP", UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_CENTER)
	hdr_vb.add_child(_pc_scene_lbl)

	# Centered customized adult clown portrait
	_pc_portrait = PortraitView.new()
	_pc_portrait.position = Vector2(18, 72)
	_pc_portrait.size = Vector2(VIEW_W - 64, 240)
	inner.add_child(_pc_portrait)

	# Vintage bottom caption banner
	var cap_box := PanelContainer.new()
	cap_box.position = Vector2(8, VIEW_H - 122)
	cap_box.size = Vector2(VIEW_W - 44, 36)
	cap_box.add_theme_stylebox_override("panel", UIStyle.make_panel_box(Color(0.08, 0.04, 0.14, 0.90), UIStyle.C_GOLD, 1, 4))
	inner.add_child(cap_box)
	_pc_caption_lbl = UIStyle.make_label("GREETINGS FROM THE TWILIGHT CIRCUS - NIGHT 1", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER, true)
	cap_box.add_child(_pc_caption_lbl)

	# Tap-to-restore button (only active when UI is hidden so screenshots are 100% clean!)
	var tap_restore := Button.new()
	tap_restore.set_anchors_preset(Control.PRESET_FULL_RECT)
	tap_restore.flat = true
	tap_restore.modulate = Color(1, 1, 1, 0)
	tap_restore.pressed.connect(func():
		if _pc_ui_hidden:
			_pc_ui_hidden = false
			_pc_controls_bar.visible = true
	)
	inner.add_child(tap_restore)

	# Bottom control strip (hidden when HIDE UI is tapped)
	_pc_controls_bar = PanelContainer.new()
	_pc_controls_bar.position = Vector2(8, VIEW_H - 36)
	_pc_controls_bar.size = Vector2(VIEW_W - 16, 28)
	_pc_controls_bar.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 3))
	postcard_overlay.add_child(_pc_controls_bar)

	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 3)
	_pc_controls_bar.add_child(hb)

	var b_sc := UIStyle.make_button("SCENE", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 2)
	b_sc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_sc.pressed.connect(func():
		_play_sfx("tap")
		_pc_scene_idx = (_pc_scene_idx + 1) % POSTCARD_SCENES.size()
		_refresh_postcard()
	)
	hb.add_child(b_sc)

	var b_th := UIStyle.make_button("THEME", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 2)
	b_th.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_th.pressed.connect(_on_cycle_theme)
	hb.add_child(b_th)

	var b_hide := UIStyle.make_button("HIDE UI", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 2)
	b_hide.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b_hide.pressed.connect(func():
		_play_sfx("tap")
		_pc_ui_hidden = true
		_pc_controls_bar.visible = false
	)
	hb.add_child(b_hide)

	var b_cl := UIStyle.make_button("X", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_GLINT, 2)
	b_cl.custom_minimum_size = Vector2(22, 18)
	b_cl.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hb.add_child(b_cl)


func open_postcard() -> void:
	_close_all_overlays()
	_pc_ui_hidden = false
	_pc_controls_bar.visible = true
	# Default to current zone's backdrop if available
	for i in range(POSTCARD_SCENES.size()):
		if str(POSTCARD_SCENES[i]["id"]) == GameState.current_zone:
			_pc_scene_idx = i
			break
	_refresh_postcard()
	postcard_overlay.visible = true
	_update_player_input_enabled()


func _refresh_postcard() -> void:
	var sc: Dictionary = POSTCARD_SCENES[_pc_scene_idx % POSTCARD_SCENES.size()]
	_pc_bg.texture = load(str(sc["tex"]))
	_pc_scene_lbl.text = str(sc["name"])
	_pc_portrait.show_player()
	_pc_caption_lbl.text = "GREETINGS FROM THE TWILIGHT CIRCUS - NIGHT %d" % GameState.night_count


# =============================================================================
# v0.5 COMPANION PETS, WEATHER FX, GRAMOPHONE, TEA, KEEPSAKE WALL & STARLIGHT GALA
# =============================================================================

func _refresh_companion_sprite() -> void:
	if not companion_sprite:
		return
	# v0.8: the active companion walks with you in every zone
	var cid := GameState.active_companion
	if cid == "" or not GameState.owned_companions.has(cid):
		if not GameState.owned_companions.is_empty():
			# default to the most recently adopted companion
			cid = str(GameState.owned_companions[-1])
			GameState.active_companion = cid
		else:
			companion_sprite.visible = false
			return
	var cdef := GameState.get_companion_def(cid)
	var spath := str(cdef.get("sprite", ""))
	if spath != "" and ResourceLoader.exists(spath):
		companion_sprite.texture = load(spath)
		companion_sprite.visible = true
		if _comp_pos == Vector2.ZERO or _comp_last_zone != GameState.current_zone:
			var pp := player.position if player else Vector2(108, 314)
			_comp_pos = pp + Vector2(-22.0 if pp.x > 108.0 else 22.0, 8.0)
			_comp_last_player = pp
		_comp_last_zone = GameState.current_zone
	else:
		companion_sprite.visible = false


func _draw_comp_sparkle() -> void:
	if _comp_sparkle_t <= 0.0 or not companion_sprite or not companion_sprite.visible:
		return
	var base := companion_sprite.position + Vector2(0, -14.0 - (1.0 - _comp_sparkle_t) * 14.0)
	var a := clampf(_comp_sparkle_t, 0.0, 1.0)
	var heart_c := Color(UIStyle.C_AMBER.r, UIStyle.C_AMBER.g, UIStyle.C_AMBER.b, a)
	var glint_c := Color(UIStyle.C_GLINT.r, UIStyle.C_GLINT.g, UIStyle.C_GLINT.b, a)
	_comp_sparkle.draw_circle(base + Vector2(-2.2, 0), 2.0, heart_c)
	_comp_sparkle.draw_circle(base + Vector2(2.2, 0), 2.0, heart_c)
	_comp_sparkle.draw_colored_polygon(PackedVector2Array([
		base + Vector2(-4.0, 0.6), base + Vector2(4.0, 0.6), base + Vector2(0.0, 5.2)
	]), heart_c)
	_comp_sparkle.draw_line(base + Vector2(-10, -2), base + Vector2(-6, -2), glint_c, 1.0)
	_comp_sparkle.draw_line(base + Vector2(-8, -4), base + Vector2(-8, 0), glint_c, 1.0)
	_comp_sparkle.draw_line(base + Vector2(6, -3), base + Vector2(10, -3), glint_c, 1.0)
	_comp_sparkle.draw_line(base + Vector2(8, -5), base + Vector2(8, -1), glint_c, 1.0)


func _draw_weather_fx() -> void:
	if not weather_fx:
		return
	var w := GameState.current_weather
	if w == "clear":
		return
	var span_w := 432.0 if GameState.current_zone == "midway" else float(VIEW_W)
	if w == "starfall":
		for i in range(4):
			var cycle := fmod(_ambient_t * (0.42 + i * 0.09) + i * 1.73, 2.8)
			if cycle < 0.75:
				var p := cycle / 0.75
				var sx := fmod(38.0 + i * 74.0 + floor(_ambient_t * 0.2) * 31.0, span_w - 30.0) + 15.0
				var sy := 24.0 + (i % 3) * 26.0
				var head := Vector2(sx + p * 52.0, sy + p * 28.0)
				var tail := head - Vector2(18.0, 10.0)
				var al := sin(p * PI) * 0.85
				weather_fx.draw_line(tail, head, Color(UIStyle.C_TWINKLE.r, UIStyle.C_TWINKLE.g, UIStyle.C_TWINKLE.b, al * 0.6), 1.0)
				weather_fx.draw_circle(head, 1.6, Color(UIStyle.C_GLINT.r, UIStyle.C_GLINT.g, UIStyle.C_GLINT.b, al))
		for j in range(6):
			var tx := fmod(22.0 + j * 41.0, span_w - 16.0) + 8.0
			var ty := 34.0 + (j % 4) * 24.0
			var tw := 0.35 + 0.55 * absf(sin(_ambient_t * 2.4 + j * 1.3))
			weather_fx.draw_circle(Vector2(tx, ty), 1.0, Color(UIStyle.C_GLINT.r, UIStyle.C_GLINT.g, UIStyle.C_GLINT.b, tw))
	elif w == "silver_fog":
		for i in range(5):
			var y := 150.0 + i * 56.0
			var drift := fmod(_ambient_t * (8.0 + i * 2.2) + i * 47.0, span_w + 110.0) - 55.0
			var col := Color(0.76, 0.80, 0.94, 0.085 + 0.025 * sin(_ambient_t * 1.2 + i))
			weather_fx.draw_rect(Rect2(drift - 54.0, y, 108.0, 18.0), col)
			weather_fx.draw_rect(Rect2(drift - 36.0, y - 5.0, 72.0, 10.0), Color(col.r, col.g, col.b, col.a * 0.7))
	elif w == "lantern_festival":
		for i in range(7):
			var x_base := fmod(24.0 + i * 54.0, span_w - 28.0) + 14.0
			var lx := x_base + sin(_ambient_t * 1.1 + i * 1.4) * 7.0
			var ly := 410.0 - fmod(_ambient_t * (14.0 + (i % 3) * 4.5) + i * 62.0, 380.0)
			var glow_a := 0.16 + 0.05 * sin(_ambient_t * 3.0 + i)
			weather_fx.draw_circle(Vector2(lx, ly), 7.5, Color(UIStyle.C_AMBER.r, UIStyle.C_AMBER.g, UIStyle.C_AMBER.b, glow_a))
			weather_fx.draw_rect(Rect2(lx - 2.5, ly - 3.5, 5.0, 6.5), Color(UIStyle.C_AMBER.r, UIStyle.C_AMBER.g, UIStyle.C_AMBER.b, 0.88))
			weather_fx.draw_rect(Rect2(lx - 1.5, ly - 2.0, 3.0, 3.5), Color(UIStyle.C_GLINT.r, UIStyle.C_GLINT.g, UIStyle.C_GLINT.b, 0.92))


func _get_weather_banter(npc_id: String) -> String:
	var w := GameState.current_weather
	if w == "clear":
		return ""
	var lines := {
		"starfall": {
			"vesper": "\"Did you see the shooting stars above the canopy? They always bring extra luck along the Midway.\"",
			"marlowe": "\"Starfall night! My lantern wicks practically light themselves when the sky rains gold.\"",
			"bram": "\"Clear cold rails and falling stars - best kind of night to keep the train cars humming.\"",
			"nell": "\"Oh, look at the sky! Starfall makes every velvet stitch shimmer like stage silk.\"",
			"sable": "\"Shooting stars cross the arcana tonight. Even the quiet cards want to speak.\"",
			"pietro": "\"Starfall over the Big Top! Step right up - the whole circus feels electric tonight!\"",
		},
		"silver_fog": {
			"vesper": "\"The silver fog turns the whole camp into a watercolor dream, doesn't it?\"",
			"marlowe": "\"Careful on the boardwalk in this mist - good thing my lamps cut right through it.\"",
			"bram": "\"Fog rolls off the old tracks like ghosts, though ours are all friendly.\"",
			"nell": "\"Silver mist suits a sad clown's silhouette wonderfully, darling.\"",
			"sable": "\"Ah, Silver Fog - the veil between memories and moonlight grows thin tonight.\"",
			"pietro": "\"Nothing cozier than warm booths glowing out of the silver fog!\"",
		},
		"lantern_festival": {
			"vesper": "\"Floating paper lanterns! Every troupe member sent one up for good fortune tonight.\"",
			"marlowe": "\"Lantern Festival is my favorite night of the season - look how warm the whole sky looks!\"",
			"bram": "\"Even I tied a ribbon to a lantern tonight. Extra tokens at the booths, too!\"",
			"nell": "\"Festival night! Everybody dresses their finest when the paper lanterns rise.\"",
			"sable": "\"A hundred tiny moons drifting upward - draw a card while the festival luck holds.\"",
			"pietro": "\"HAPPY LANTERN FESTIVAL! Bonus tokens on every game and show tonight!\"",
		},
	}
	return str(lines.get(w, {}).get(npc_id, ""))


func _on_brew_tea() -> void:
	var res := GameState.brew_midnight_tea()
	if bool(res.get("ok", false)):
		_play_sfx("tea")
		show_toast(str(res["msg"]))
		load_zone("home_cart", false)
	else:
		_play_sfx("tap")
		show_toast(str(res["msg"]))


# --- v0.5 Companion Picker Overlay ---

func _build_companion_overlay() -> void:
	companion_overlay = Control.new()
	companion_overlay.position = Vector2.ZERO
	companion_overlay.size = Vector2(VIEW_W, VIEW_H)
	companion_overlay.visible = false
	ui_layer.add_child(companion_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.06, 0.80)
	companion_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(8, 38)
	card.size = Vector2(VIEW_W - 16, VIEW_H - 76)
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 6))
	companion_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 5)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	var title := UIStyle.make_title_label("CART COMPANIONS", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var b_x := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_MOON, 2)
	b_x.custom_minimum_size = Vector2(20, 16)
	b_x.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(b_x)

	vb.add_child(UIStyle.make_label("Adopt a twilight friend! Your active companion walks with you through every corner of the troupe grounds. Tap them anytime for a cozy, place-flavored reaction.", UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(sc)

	_companion_list = VBoxContainer.new()
	_companion_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_companion_list.add_theme_constant_override("separation", 5)
	sc.add_child(_companion_list)


func open_companion_picker() -> void:
	_close_all_overlays()
	_refresh_companion_picker()
	companion_overlay.visible = true
	_update_player_input_enabled()


func _refresh_companion_picker() -> void:
	for c in _companion_list.get_children():
		c.queue_free()
	for comp in GameState.catalog.get("companions", []):
		var cid: String = str(comp["id"])
		var cname: String = str(comp["name"])
		var price: int = int(comp.get("price", 0))
		var owned: bool = GameState.owned_companions.has(cid)
		var is_active: bool = (GameState.active_companion == cid)

		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", UIStyle.make_panel_box(
			UIStyle.C_NIGHT if is_active else UIStyle.C_DEEP,
			UIStyle.C_GOLD if is_active else UIStyle.C_PLUM, 1, 4))
		_companion_list.add_child(row)

		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 5)
		row.add_child(hb)

		var ic := TextureRect.new()
		var sp := str(comp.get("sprite", ""))
		if sp != "" and ResourceLoader.exists(sp):
			ic.texture = load(sp)
		ic.custom_minimum_size = Vector2(28, 28)
		ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		hb.add_child(ic)

		var iv := VBoxContainer.new()
		iv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		iv.add_theme_constant_override("separation", 2)
		hb.add_child(iv)
		iv.add_child(UIStyle.make_label(cname.to_upper() + (" [ACTIVE]" if is_active else ""), UIStyle.C_GLINT if is_active else UIStyle.C_TWINKLE))
		iv.add_child(UIStyle.make_label(str(comp.get("desc", "")), UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))

		var b_txt := "PET!" if is_active else ("SELECT" if owned else ("FREE" if price == 0 else "%dT" % price))
		var b := UIStyle.make_button(b_txt, UIStyle.C_BURGUNDY if not is_active else UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 3)
		b.custom_minimum_size = Vector2(46, 20)
		b.pressed.connect(func():
			if is_active:
				_close_all_overlays()
				_pet_companion()
			else:
				if GameState.adopt_or_select_companion(cid):
					_play_sfx("pet")
					_refresh_companion_sprite()
					_refresh_companion_picker()
				else:
					_play_sfx("tap")
		)
		hb.add_child(b)


# --- v0.5 Antique Gramophone Music Box Overlay ---

func _build_gramophone_overlay() -> void:
	gramophone_overlay = Control.new()
	gramophone_overlay.position = Vector2.ZERO
	gramophone_overlay.size = Vector2(VIEW_W, VIEW_H)
	gramophone_overlay.visible = false
	ui_layer.add_child(gramophone_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.06, 0.80)
	gramophone_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(12, 74)
	card.size = Vector2(VIEW_W - 24, 294)
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 7))
	gramophone_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	var title := UIStyle.make_title_label("ANTIQUE GRAMOPHONE", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var b_x := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_MOON, 2)
	b_x.custom_minimum_size = Vector2(20, 16)
	b_x.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(b_x)

	vb.add_child(UIStyle.make_label("Spin any wax record across the entire circus, or let each room pick its mood.", UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))

	_gram_list = VBoxContainer.new()
	_gram_list.add_theme_constant_override("separation", 5)
	vb.add_child(_gram_list)

	var b_mb := UIStyle.make_button("PLAY MIDNIGHT MUSIC BOX", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 4)
	b_mb.pressed.connect(func():
		_play_sfx("choice")
		open_music_box()
	)
	vb.add_child(b_mb)


func open_gramophone() -> void:
	_close_all_overlays()
	_refresh_gramophone()
	gramophone_overlay.visible = true
	_update_player_input_enabled()


func _refresh_gramophone() -> void:
	for c in _gram_list.get_children():
		c.queue_free()
	var tracks := [
		{"id": "auto", "name": "Auto by Room", "sub": "Switches naturally between Cart & Tents"},
		{"id": "home", "name": "Twilight Waltz", "sub": "Cozy train cart lantern waltz"},
		{"id": "tent", "name": "Velvet Tent", "sub": "Celesta & harp fortune tent waltz"},
		{"id": "nocturne", "name": "Starlight Nocturne", "sub": "Dreamy music-box & bell nocturne (NEW!)"},
	]
	for tr in tracks:
		var tid: String = str(tr["id"])
		var active: bool = (GameState.bgm_preference == tid)
		var b := UIStyle.make_button(
			("%s%s\n%s" % ["* " if active else "  ", str(tr["name"]).to_upper(), str(tr["sub"])]),
			UIStyle.C_BURGUNDY if active else UIStyle.C_DEEP,
			UIStyle.C_GOLD if active else UIStyle.C_PLUM,
			UIStyle.C_GLINT if active else UIStyle.C_MOON, 4)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.pressed.connect(func():
			GameState.set_bgm_preference(tid)
			_apply_bgm_for_zone(GameState.current_zone)
			_play_sfx("choice")
			show_toast("Gramophone set to: " + str(tr["name"]))
			_refresh_gramophone()
		)
		_gram_list.add_child(b)


# --- v0.5 Second Cart Keepsake Wall Gallery Overlay ---

func _build_keepsake_wall_overlay() -> void:
	keepsake_wall_overlay = Control.new()
	keepsake_wall_overlay.position = Vector2.ZERO
	keepsake_wall_overlay.size = Vector2(VIEW_W, VIEW_H)
	keepsake_wall_overlay.visible = false
	ui_layer.add_child(keepsake_wall_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.06, 0.84)
	keepsake_wall_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(8, 28)
	card.size = Vector2(VIEW_W - 16, VIEW_H - 56)
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 6))
	keepsake_wall_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 4)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	var title := UIStyle.make_title_label("KEEPSAKE WALL", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var b_x := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_MOON, 2)
	b_x.custom_minimum_size = Vector2(20, 16)
	b_x.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(b_x)

	_kw_summary_lbl = UIStyle.make_label("", UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_LEFT, true)
	vb.add_child(_kw_summary_lbl)

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(sc)

	_kw_list = VBoxContainer.new()
	_kw_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_kw_list.add_theme_constant_override("separation", 4)
	sc.add_child(_kw_list)


func open_keepsake_wall() -> void:
	_close_all_overlays()
	var winfo := GameState.get_weather_info()
	var cdef := GameState.get_companion_def(GameState.active_companion)
	var comp_name := str(cdef.get("name", "None yet"))
	var gala_txt := "Celebrated!" if GameState.gala_completed else ("Ready in Big Top!" if GameState.is_starlight_gala_unlocked() else "Locked")
	var ks_all: Array = GameState.catalog.get("keepsakes", [])
	_kw_summary_lbl.text = "Night %d (%s)  |  Pet: %s\nGala: %s  |  Keepsakes: %d / %d" % [
		GameState.night_count, str(winfo["name"]), comp_name, gala_txt, GameState.keepsakes.size(), ks_all.size()
	]
	for c in _kw_list.get_children():
		c.queue_free()
	var ordered_ks: Array = []
	for k in ks_all:
		if GameState.keepsakes.has(str(k.get("id", ""))):
			ordered_ks.append(k)
	for k in ks_all:
		if not GameState.keepsakes.has(str(k.get("id", ""))):
			ordered_ks.append(k)
	for k in ordered_ks:
		var kid := str(k.get("id", ""))
		var found := GameState.keepsakes.has(kid)
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", UIStyle.make_panel_box(
			UIStyle.C_NIGHT if found else UIStyle.C_DEEP,
			UIStyle.C_GOLD if found else UIStyle.C_PLUM, 1, 4))
		_kw_list.add_child(p)
		var kv := VBoxContainer.new()
		kv.add_theme_constant_override("separation", 1)
		p.add_child(kv)
		if found:
			kv.add_child(UIStyle.make_label("* " + str(k.get("name", "")).to_upper(), UIStyle.C_GLINT))
			kv.add_child(UIStyle.make_label(str(k.get("desc", "")), UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))
		else:
			kv.add_child(UIStyle.make_label("[ EMPTY VELVET FRAME ]", UIStyle.C_PALE))
			kv.add_child(UIStyle.make_label("Source: " + str(k.get("source", "Circus")), UIStyle.C_PLUM))
	keepsake_wall_overlay.visible = true
	_update_player_input_enabled()


# --- v0.5 The Starlight Gala (Story Finale & Replayable Celebration) ---

const GALA_BEATS := [
	{
		"title": "THE STARLIGHT GALA",
		"speakers": ["vesper", "marlowe", "bram"],
		"body": "Golden bunting sways beneath the starry Big Top dome as all six troupe regulars gather in the center ring, holding warm lantern glasses aloft.\n\nVesper smiles softly: \"We've been waiting for a night like this. Welcome to the Archadia Twilight Troupe's Starlight Gala.\"",
		"btn": "RAISE YOUR LANTERN >",
	},
	{
		"title": "LEGEND OF ARCHADIA",
		"speakers": ["nell", "sable", "pietro"],
		"body": "Marlowe lifts his brass lamp while Bram taps a steady waltz on the ring rail. Sable turns a gilded card face-up in the candlelight.\n\n\"Long ago, the Archadia train stopped chasing daylight,\" Sable says. \"We built a lantern-lit home for wanderers, daydreamers, and sad clowns who still leave a light on for one another.\"",
		"btn": "HEAR THE TOAST >",
	},
	{
		"title": "A TOAST UNDER THE STARS",
		"speakers": ["vesper", "nell", "pietro"],
		"body": "Nell steps forward carrying a folded velvet coat stitched with starlight thread, while Pietro cushions a gleaming gilded crown on a burgundy pillow.\n\n\"You mended our carts, shared our stories, and lit up this ring,\" Pietro booms warmly. \"To the newest star of the Archadia Twilight Troupe!\"",
		"btn": "ACCEPT THE GALA GIFTS >",
	},
]


func _build_gala_overlay() -> void:
	gala_overlay = Control.new()
	gala_overlay.position = Vector2.ZERO
	gala_overlay.size = Vector2(VIEW_W, VIEW_H)
	gala_overlay.visible = false
	ui_layer.add_child(gala_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.08, 0.90)
	gala_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(8, 28)
	card.size = Vector2(VIEW_W - 16, VIEW_H - 56)
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 7))
	gala_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	_gala_title_lbl = UIStyle.make_title_label("STARLIGHT GALA", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	_gala_title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_gala_title_lbl.clip_text = true
	hdr.add_child(_gala_title_lbl)
	var b_x := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_MOON, 2)
	b_x.custom_minimum_size = Vector2(20, 16)
	b_x.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
	)
	hdr.add_child(b_x)

	_gala_speakers_hb = HBoxContainer.new()
	_gala_speakers_hb.alignment = BoxContainer.ALIGNMENT_CENTER
	_gala_speakers_hb.add_theme_constant_override("separation", 6)
	vb.add_child(_gala_speakers_hb)

	var p_wrap := CenterContainer.new()
	vb.add_child(p_wrap)
	_gala_portrait = PortraitView.new()
	_gala_portrait.custom_minimum_size = Vector2(110, 126)
	_gala_portrait.visible = false
	p_wrap.add_child(_gala_portrait)

	_gala_body_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true)
	_gala_body_lbl.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(_gala_body_lbl)

	_gala_curtain_btn = UIStyle.make_button("CURTAIN CALL & CREDITS", UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 5)
	_gala_curtain_btn.visible = false
	_gala_curtain_btn.pressed.connect(func():
		_play_sfx("choice")
		open_curtain_call(false)
	)
	vb.add_child(_gala_curtain_btn)

	_gala_btn = UIStyle.make_button("CONTINUE >", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 6)
	_gala_btn.pressed.connect(_on_gala_advance)
	vb.add_child(_gala_btn)


func open_starlight_gala() -> void:
	_close_all_overlays()
	_gala_beat_idx = 0
	_gala_replay_mode = GameState.gala_completed
	_play_sfx("applause")
	_render_gala_beat()
	gala_overlay.visible = true
	_update_player_input_enabled()


func _render_gala_beat() -> void:
	for c in _gala_speakers_hb.get_children():
		c.queue_free()
	if _gala_beat_idx < GALA_BEATS.size():
		var beat: Dictionary = GALA_BEATS[_gala_beat_idx]
		_gala_title_lbl.text = str(beat["title"])
		_gala_body_lbl.text = str(beat["body"])
		_gala_btn.text = str(beat["btn"])
		_gala_speakers_hb.visible = true
		_gala_portrait.visible = false
		if _gala_curtain_btn:
			_gala_curtain_btn.visible = false
		for nid in beat["speakers"]:
			var frame := PanelContainer.new()
			frame.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 2))
			var fv := VBoxContainer.new()
			fv.add_theme_constant_override("separation", 1)
			frame.add_child(fv)
			var tr := TextureRect.new()
			var p := "res://assets/npc/%s_portrait.png" % str(nid)
			if ResourceLoader.exists(p):
				tr.texture = load(p)
			tr.custom_minimum_size = Vector2(52, 62)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			fv.add_child(tr)
			fv.add_child(UIStyle.make_label(str(nid).to_upper(), UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER))
			_gala_speakers_hb.add_child(frame)
	else:
		var res := GameState.complete_starlight_gala()
		_play_sfx("applause")
		_gala_speakers_hb.visible = false
		_gala_portrait.visible = true
		_gala_portrait.show_player()
		if bool(res.get("first_time", false)):
			_gala_title_lbl.text = "STARLIGHT GALA!"
			_gala_body_lbl.text = "Confetti and lantern sparks drift down as all six regulars cheer!\n\nAwarded & Equipped:\n* Starlight Gala Coat (+2 MOON, +2 BOLD, +1 COZY)\n* Starlight Crown (+2 MOON, +2 BOLD)\n* Keepsake: The Archadia Seal\n\nReplay the Starlight Gala anytime under the Big Top!"
		else:
			_gala_title_lbl.text = "GALA ENCORE!"
			_gala_body_lbl.text = "Vesper, Marlowe, Bram, Nell, Sable, and Pietro raise their lantern glasses once more beneath the starry canopy!\n\nReceived +5 Moon Tokens Encore Gift from the Archadia Twilight Troupe!"
		if _gala_curtain_btn:
			_gala_curtain_btn.visible = true
		_gala_btn.text = "RETURN TO BIG TOP"


func _on_gala_advance() -> void:
	if _gala_beat_idx < GALA_BEATS.size():
		_gala_beat_idx += 1
		_play_sfx("choice")
		_render_gala_beat()
	else:
		_play_sfx("tap")
		_close_all_overlays()
		load_zone("big_top", false)


# =============================================================================
# v0.6 STARLIT STATION: NOTICE BOARD, BRASS POSTBOX & TWO-CHARACTER BANTER
# =============================================================================

func _station_map_desc() -> String:
	var unread := GameState.get_unread_mail_count()
	var ready := GameState.get_claimable_favor_count()
	var parts: PackedStringArray = []
	if unread > 0:
		parts.append("%d NEW MAIL" % unread)
	if ready > 0:
		parts.append("%d FAVOR READY" % ready)
	if not GameState.is_tonight_banter_done():
		parts.append("Duo Banter")
	if parts.is_empty():
		return "Notice Board, Postbox & Twilight Platform"
	return " | ".join(parts)


# --- 1. Troupe Notice Board Overlay (Nightly Favors) ---

func _build_notice_board_overlay() -> void:
	notice_board_overlay = Control.new()
	notice_board_overlay.position = Vector2.ZERO
	notice_board_overlay.size = Vector2(VIEW_W, VIEW_H)
	notice_board_overlay.visible = false
	ui_layer.add_child(notice_board_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.07, 0.84)
	notice_board_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(8, 34)
	card.size = Vector2(VIEW_W - 16, VIEW_H - 76)
	card.custom_minimum_size = Vector2(VIEW_W - 16, VIEW_H - 76)
	card.clip_contents = true
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 6))
	notice_board_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 5)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	var title := UIStyle.make_label("TROUPE NOTICE BOARD", UIStyle.C_TWINKLE)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(18, 16)
	bx.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
		if GameState.current_zone == "station":
			load_zone("station", false)
	)
	hdr.add_child(bx)

	_nb_progress_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true)
	vb.add_child(_nb_progress_lbl)

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(sc)

	_nb_list_box = VBoxContainer.new()
	_nb_list_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_nb_list_box.add_theme_constant_override("separation", 6)
	sc.add_child(_nb_list_box)


func open_notice_board() -> void:
	_close_all_overlays()
	GameState.ensure_nightly_favors()
	_refresh_notice_board()
	notice_board_overlay.visible = true
	_update_player_input_enabled()


func _refresh_notice_board() -> void:
	if not _nb_list_box:
		return
	for c in _nb_list_box.get_children():
		c.queue_free()

	var total_done := GameState.favors_completed_total
	var has_ticket := GameState.keepsakes.has("ks_rail_ticket")
	_nb_progress_lbl.text = "NIGHT %d FAVORS  |  BRASS RAIL TICKET: %s" % [
		GameState.night_count,
		"EARNED!" if has_ticket else ("%d / 3" % mini(total_done, 3)),
	]

	for i in range(GameState.nightly_favors.size()):
		var f: Dictionary = GameState.nightly_favors[i]
		var prog := int(f.get("progress", 0))
		var tgt := int(f.get("target", 1))
		var claimed := bool(f.get("claimed", false))
		var ready := (not claimed) and (prog >= tgt)

		var row_card := PanelContainer.new()
		var border_col := UIStyle.C_GLINT if ready else (UIStyle.C_BRASS if not claimed else UIStyle.C_NIGHT)
		var bg_col := UIStyle.C_BURGUNDY if ready else UIStyle.C_DEEP
		row_card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(bg_col, border_col, 1, 5))
		_nb_list_box.add_child(row_card)

		var rvb := VBoxContainer.new()
		rvb.add_theme_constant_override("separation", 3)
		row_card.add_child(rvb)

		var top_hb := HBoxContainer.new()
		rvb.add_child(top_hb)
		var t_lbl := UIStyle.make_label(str(f.get("title", "Favor")).to_upper(), UIStyle.C_GLINT if ready else UIStyle.C_TWINKLE)
		t_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t_lbl.clip_text = true
		top_hb.add_child(t_lbl)
		var npc_tag := UIStyle.make_label("FOR " + str(f.get("npc", "vesper")).to_upper(), UIStyle.C_MOON)
		top_hb.add_child(npc_tag)

		rvb.add_child(UIStyle.make_label(str(f.get("desc", "")), UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))

		var foot_hb := HBoxContainer.new()
		foot_hb.add_theme_constant_override("separation", 4)
		rvb.add_child(foot_hb)

		var rew_lbl := UIStyle.make_label(
			"+%d TK, +1 BOND (%d/%d)" % [int(f.get("tokens", 4)), prog, tgt],
			UIStyle.C_TWINKLE if not claimed else UIStyle.C_PLUM
		)
		rew_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		foot_hb.add_child(rew_lbl)

		if claimed:
			var done_lbl := UIStyle.make_label("CLAIMED", UIStyle.C_GOLD)
			foot_hb.add_child(done_lbl)
		elif ready:
			var idx := i
			var cbtn := UIStyle.make_button("CLAIM", UIStyle.C_GOLD, UIStyle.C_GLINT, UIStyle.C_MIDNIGHT, 3)
			cbtn.custom_minimum_size = Vector2(46, 18)
			cbtn.pressed.connect(func():
				var res := GameState.claim_favor(idx)
				if bool(res.get("ok", false)):
					_play_sfx("token")
					var msg := "+%d Tokens & +1 %s Bond!" % [int(res["tokens"]), str(res["npc"]).capitalize()]
					if bool(res.get("unlocked_ks", false)):
						msg += " Unlocked: The Brass Rail Ticket!"
					show_toast(msg)
					_refresh_notice_board()
			)
			foot_hb.add_child(cbtn)
		else:
			var status_lbl := UIStyle.make_label("OPEN", UIStyle.C_PLUM)
			foot_hb.add_child(status_lbl)


# --- 2. Brass Troupe Postbox Overlay (Nightly Letters & Archive) ---

func _build_postbox_overlay() -> void:
	postbox_overlay = Control.new()
	postbox_overlay.position = Vector2.ZERO
	postbox_overlay.size = Vector2(VIEW_W, VIEW_H)
	postbox_overlay.visible = false
	ui_layer.add_child(postbox_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.07, 0.84)
	postbox_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(8, 28)
	card.size = Vector2(VIEW_W - 16, VIEW_H - 64)
	card.custom_minimum_size = Vector2(VIEW_W - 16, VIEW_H - 64)
	card.clip_contents = true
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 6))
	postbox_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 5)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	var title := UIStyle.make_label("BRASS TROUPE POSTBOX", UIStyle.C_TWINKLE)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(18, 16)
	bx.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
		if GameState.current_zone == "station":
			load_zone("station", false)
	)
	hdr.add_child(bx)

	# Selected letter reading pane
	var letter_card := PanelContainer.new()
	letter_card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_BRASS, 1, 5))
	vb.add_child(letter_card)

	var lvb := VBoxContainer.new()
	lvb.add_theme_constant_override("separation", 4)
	letter_card.add_child(lvb)

	var sender_hb := HBoxContainer.new()
	sender_hb.add_theme_constant_override("separation", 6)
	lvb.add_child(sender_hb)

	var pframe := PanelContainer.new()
	pframe.custom_minimum_size = Vector2(44, 52)
	pframe.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 2))
	sender_hb.add_child(pframe)

	_pb_portrait_tex = TextureRect.new()
	_pb_portrait_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_pb_portrait_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_pb_portrait_tex.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	pframe.add_child(_pb_portrait_tex)

	var meta_vb := VBoxContainer.new()
	meta_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	meta_vb.add_theme_constant_override("separation", 2)
	sender_hb.add_child(meta_vb)

	_pb_from_lbl = UIStyle.make_label("FROM VESPER", UIStyle.C_TWINKLE)
	meta_vb.add_child(_pb_from_lbl)
	_pb_subject_lbl = UIStyle.make_label("", UIStyle.C_GLINT, HORIZONTAL_ALIGNMENT_LEFT, true)
	meta_vb.add_child(_pb_subject_lbl)

	_pb_body_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true)
	lvb.add_child(_pb_body_lbl)

	_pb_enclosure_lbl = UIStyle.make_label("", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, true)
	lvb.add_child(_pb_enclosure_lbl)

	_pb_collect_btn = UIStyle.make_button("COLLECT ENCLOSURE", UIStyle.C_BURGUNDY, UIStyle.C_GLINT, UIStyle.C_TWINKLE, 4)
	_pb_collect_btn.pressed.connect(func():
		var res := GameState.claim_mail_enclosure(_pb_selected_idx)
		if bool(res.get("ok", false)):
			_play_sfx("gift")
			var parts: PackedStringArray = []
			if int(res["tokens"]) > 0:
				parts.append("+%d Tokens" % int(res["tokens"]))
			if str(res["gift_name"]) != "":
				parts.append("+1 %s" % str(res["gift_name"]))
			show_toast("Collected: %s!" % " & ".join(parts))
			_refresh_postbox()
	)
	lvb.add_child(_pb_collect_btn)

	# Archive list of all letters
	vb.add_child(UIStyle.make_label("MAIL ARCHIVE (TAP TO READ)", UIStyle.C_GOLD))

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(sc)

	_pb_archive_box = VBoxContainer.new()
	_pb_archive_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pb_archive_box.add_theme_constant_override("separation", 4)
	sc.add_child(_pb_archive_box)


func open_postbox() -> void:
	_close_all_overlays()
	GameState.ensure_nightly_mail()
	_pb_selected_idx = 0
	GameState.mark_mail_read(0)
	_refresh_postbox()
	postbox_overlay.visible = true
	_update_player_input_enabled()


func _refresh_postbox() -> void:
	if not _pb_archive_box:
		return
	GameState.ensure_nightly_mail()
	if GameState.postbox_mail.is_empty():
		return
	_pb_selected_idx = clampi(_pb_selected_idx, 0, GameState.postbox_mail.size() - 1)
	var m: Dictionary = GameState.postbox_mail[_pb_selected_idx]
	var fid := str(m.get("from_id", "vesper"))
	var ppath := "res://assets/npc/%s_portrait.png" % fid
	if ResourceLoader.exists(ppath):
		_pb_portrait_tex.texture = load(ppath)
	_pb_from_lbl.text = "FROM %s  |  NIGHT %d" % [str(m.get("from_name", fid.to_upper())), int(m.get("night", 1))]
	_pb_subject_lbl.text = str(m.get("subject", "Letter"))
	_pb_body_lbl.text = str(m.get("body", ""))

	var tok := int(m.get("tokens", 0))
	var gid := str(m.get("gift_id", ""))
	var enc_parts: PackedStringArray = []
	if tok > 0:
		enc_parts.append("+%d Moon Tokens" % tok)
	if gid != "":
		var gdef := GameState.get_gift_def(gid)
		enc_parts.append("Curio: %s" % str(gdef.get("name", gid)))
	var claimed := bool(m.get("claimed", false))
	_pb_enclosure_lbl.text = ("ENCLOSED: " + " + ".join(enc_parts)) if not claimed else "ENCLOSURE COLLECTED"
	_pb_collect_btn.visible = not claimed

	for c in _pb_archive_box.get_children():
		c.queue_free()
	for i in range(GameState.postbox_mail.size()):
		var item: Dictionary = GameState.postbox_mail[i]
		var is_sel := (i == _pb_selected_idx)
		var is_new := not bool(item.get("claimed", false))
		var prefix := "[NEW] " if is_new else "[ARCH] "
		var lbl := "%sN%d %s - %s" % [prefix, int(item.get("night", 1)), str(item.get("from_name", "")), str(item.get("subject", ""))]
		var b := UIStyle.make_button(
			lbl,
			UIStyle.C_BURGUNDY if is_sel else UIStyle.C_DEEP,
			UIStyle.C_GLINT if is_new else UIStyle.C_BRASS,
			UIStyle.C_TWINKLE if is_sel else UIStyle.C_MOON,
			3
		)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.clip_text = true
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var idx := i
		b.pressed.connect(func():
			_play_sfx("tap")
			_pb_selected_idx = idx
			GameState.mark_mail_read(idx)
			_refresh_postbox()
		)
		_pb_archive_box.add_child(b)


# --- 3. Two-Character Troupe Banter Overlay (Dual Adult Portraits) ---

func _build_banter_overlay() -> void:
	banter_overlay = Control.new()
	banter_overlay.position = Vector2.ZERO
	banter_overlay.size = Vector2(VIEW_W, VIEW_H)
	banter_overlay.visible = false
	ui_layer.add_child(banter_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.07, 0.84)
	banter_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(8, 36)
	card.size = Vector2(VIEW_W - 16, VIEW_H - 82)
	card.custom_minimum_size = Vector2(VIEW_W - 16, VIEW_H - 82)
	card.clip_contents = true
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 1, 6))
	banter_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	_bn_title_lbl = UIStyle.make_label("TROUPE BANTER", UIStyle.C_TWINKLE)
	_bn_title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(_bn_title_lbl)
	var bx := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 1)
	bx.custom_minimum_size = Vector2(18, 16)
	bx.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
		if GameState.current_zone == "station":
			load_zone("station", false)
	)
	hdr.add_child(bx)

	# Dual side-by-side adult portrait row
	var ports_hb := HBoxContainer.new()
	ports_hb.alignment = BoxContainer.ALIGNMENT_CENTER
	ports_hb.add_theme_constant_override("separation", 8)
	vb.add_child(ports_hb)

	var col_a := VBoxContainer.new()
	col_a.add_theme_constant_override("separation", 2)
	ports_hb.add_child(col_a)
	_bn_port_a_panel = PanelContainer.new()
	_bn_port_a_panel.custom_minimum_size = Vector2(82, 98)
	_bn_port_a_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 2))
	col_a.add_child(_bn_port_a_panel)
	_bn_port_a_tex = TextureRect.new()
	_bn_port_a_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_bn_port_a_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bn_port_a_tex.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_bn_port_a_panel.add_child(_bn_port_a_tex)
	_bn_name_a_lbl = UIStyle.make_label("VESPER", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER)
	col_a.add_child(_bn_name_a_lbl)

	var col_b := VBoxContainer.new()
	col_b.add_theme_constant_override("separation", 2)
	ports_hb.add_child(col_b)
	_bn_port_b_panel = PanelContainer.new()
	_bn_port_b_panel.custom_minimum_size = Vector2(82, 98)
	_bn_port_b_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_BRASS, 1, 2))
	col_b.add_child(_bn_port_b_panel)
	_bn_port_b_tex = TextureRect.new()
	_bn_port_b_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_bn_port_b_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bn_port_b_tex.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_bn_port_b_panel.add_child(_bn_port_b_tex)
	_bn_name_b_lbl = UIStyle.make_label("SABLE", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_CENTER)
	col_b.add_child(_bn_name_b_lbl)

	# Dialogue box
	var speech_box := PanelContainer.new()
	speech_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	speech_box.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_BRASS, 1, 5))
	vb.add_child(speech_box)

	var svb := VBoxContainer.new()
	svb.add_theme_constant_override("separation", 4)
	speech_box.add_child(svb)

	_bn_speaker_lbl = UIStyle.make_label("", UIStyle.C_GLINT)
	svb.add_child(_bn_speaker_lbl)
	_bn_body_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true)
	svb.add_child(_bn_body_lbl)

	_bn_actions_box = VBoxContainer.new()
	_bn_actions_box.add_theme_constant_override("separation", 4)
	vb.add_child(_bn_actions_box)


func open_banter() -> void:
	_close_all_overlays()
	_bn_scene = GameState.get_tonight_banter()
	_bn_step = 0
	_bn_finished = false
	_bn_title_lbl.text = str(_bn_scene.get("title", "TROUPE BANTER"))
	var na := str(_bn_scene.get("npc_a", "vesper"))
	var nb := str(_bn_scene.get("npc_b", "sable"))
	_bn_name_a_lbl.text = str(_bn_scene.get("name_a", na.to_upper()))
	_bn_name_b_lbl.text = str(_bn_scene.get("name_b", nb.to_upper()))
	var pa := "res://assets/npc/%s_portrait.png" % na
	var pb := "res://assets/npc/%s_portrait.png" % nb
	if ResourceLoader.exists(pa):
		_bn_port_a_tex.texture = load(pa)
	if ResourceLoader.exists(pb):
		_bn_port_b_tex.texture = load(pb)
	_render_banter_step()
	banter_overlay.visible = true
	_update_player_input_enabled()


func _render_banter_step() -> void:
	for c in _bn_actions_box.get_children():
		c.queue_free()

	var lines: Array = _bn_scene.get("lines", [])
	var name_a := str(_bn_scene.get("name_a", "A"))
	var name_b := str(_bn_scene.get("name_b", "B"))

	if _bn_step < lines.size():
		var ln: Dictionary = lines[_bn_step]
		var who := str(ln.get("who", "a"))
		_bn_speaker_lbl.text = (name_a if who == "a" else name_b) + "  (%d/%d)" % [_bn_step + 1, lines.size()]
		_bn_body_lbl.text = str(ln.get("text", ""))
		_bn_port_a_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_BURGUNDY if who == "a" else UIStyle.C_DEEP, UIStyle.C_GLINT if who == "a" else UIStyle.C_BRASS, 1, 2))
		_bn_port_b_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_BURGUNDY if who == "b" else UIStyle.C_DEEP, UIStyle.C_GLINT if who == "b" else UIStyle.C_BRASS, 1, 2))
		var b_next := UIStyle.make_button("> NEXT", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 4)
		b_next.pressed.connect(func():
			_play_sfx("tap")
			_bn_step += 1
			_render_banter_step()
		)
		_bn_actions_box.add_child(b_next)
	else:
		# Chime-in choice step!
		_bn_port_a_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 2))
		_bn_port_b_panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 2))
		var already_done := GameState.is_tonight_banter_done()
		_bn_speaker_lbl.text = "CHIME IN!" if not already_done else "ENCORE CHAT"
		_bn_body_lbl.text = (
			"Both %s and %s look your way with warm grins. How do you chime in?" % [name_a.capitalize(), name_b.capitalize()]
			if not already_done
			else "You already shared tonight's banter reward with %s & %s. Rest for a fresh duo, or chime in again for fun!" % [name_a.capitalize(), name_b.capitalize()]
		)
		var choices: Array = _bn_scene.get("choices", [])
		for ch in choices:
			var cdict: Dictionary = ch
			var btn := UIStyle.make_button("> " + str(cdict.get("label", "Chime in")), UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 4)
			btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			btn.pressed.connect(func():
				_on_banter_choice(cdict)
			)
			_bn_actions_box.add_child(btn)


func _on_banter_choice(ch: Dictionary) -> void:
	var already_done := GameState.is_tonight_banter_done()
	var na := str(_bn_scene.get("npc_a", "vesper"))
	var nb := str(_bn_scene.get("npc_b", "sable"))
	var bid := str(_bn_scene.get("id", ""))
	var rew_tok := int(ch.get("tokens", 4))
	var reply := str(ch.get("reply", ""))
	if not already_done:
		var res := GameState.complete_banter(bid, na, nb, rew_tok)
		_play_sfx("applause")
		reply += "\n\n(+%d Tokens, +1 %s Bond, +1 %s Bond)" % [rew_tok, na.capitalize(), nb.capitalize()]
		if str(res.get("msg_a", "")) != "":
			reply += "\n" + str(res["msg_a"])
		if str(res.get("msg_b", "")) != "":
			reply += "\n" + str(res["msg_b"])
	else:
		_play_sfx("choice")

	_bn_speaker_lbl.text = "%s & %s" % [na.to_upper(), nb.to_upper()]
	_bn_body_lbl.text = reply
	for c in _bn_actions_box.get_children():
		c.queue_free()
	var b_done := UIStyle.make_button("> DONE", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 4)
	b_done.pressed.connect(func():
		_play_sfx("tap")
		_close_all_overlays()
		if GameState.current_zone == "station":
			load_zone("station", false)
	)
	_bn_actions_box.add_child(b_done)


# =============================================================================
# v0.7 FOURTH COZY MINI-GAME: MIDNIGHT MUSIC BOX
# =============================================================================

const MB_BELLS := [
	{"name": "MOON",    "note": "D5", "bg": Color(0.24, 0.18, 0.44), "lit": Color(0.62, 0.50, 0.94), "border": Color(0.68, 0.58, 0.88)},
	{"name": "LANTERN", "note": "F5", "bg": Color(0.36, 0.22, 0.12), "lit": Color(0.95, 0.72, 0.34), "border": Color(0.92, 0.68, 0.38)},
	{"name": "ROSE",    "note": "A5", "bg": Color(0.38, 0.13, 0.22), "lit": Color(0.92, 0.36, 0.48), "border": Color(0.84, 0.38, 0.48)},
	{"name": "STAR",    "note": "E6", "bg": Color(0.34, 0.28, 0.11), "lit": Color(0.98, 0.90, 0.56), "border": Color(0.94, 0.82, 0.48)},
]


func _build_music_box_overlay() -> void:
	music_box_overlay = Control.new()
	music_box_overlay.position = Vector2.ZERO
	music_box_overlay.size = Vector2(VIEW_W, VIEW_H)
	music_box_overlay.visible = false
	ui_layer.add_child(music_box_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.07, 0.84)
	music_box_overlay.add_child(dim)

	var card := PanelContainer.new()
	card.position = Vector2(10, 56)
	card.size = Vector2(VIEW_W - 20, 344)
	card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 7))
	music_box_overlay.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	vb.add_child(hdr)
	var title := UIStyle.make_title_label("MIDNIGHT MUSIC BOX", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(title)
	var b_x := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_MOON, 2)
	b_x.custom_minimum_size = Vector2(20, 16)
	b_x.pressed.connect(func():
		_play_sfx("tap")
		if _mb_rounds_cleared > 0 and not _mb_reward_claimed:
			var res := GameState.record_music_box_result(_mb_rounds_cleared)
			_mb_reward_claimed = true
			show_toast("Music Box: +%d Moon Tokens!" % int(res.get("tokens", 0)))
		_close_all_overlays()
	)
	hdr.add_child(b_x)

	_mb_round_lbl = UIStyle.make_label("ROUND 1 / 3  |  WATCH", UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_CENTER)
	vb.add_child(_mb_round_lbl)

	_mb_status_lbl = UIStyle.make_label("Listen to the glowing twilight bells, then repeat the chime!", UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_CENTER, true)
	_mb_status_lbl.custom_minimum_size = Vector2(0, 30)
	vb.add_child(_mb_status_lbl)

	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	grid.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(grid)

	_mb_bell_btns.clear()
	for i in range(4):
		var bdef: Dictionary = MB_BELLS[i]
		var bb := UIStyle.make_button("%s\n(%s)" % [str(bdef["name"]), str(bdef["note"])], bdef["bg"], bdef["border"], UIStyle.C_GLINT, 6)
		bb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bb.size_flags_vertical = Control.SIZE_EXPAND_FILL
		bb.custom_minimum_size = Vector2(0, 74)
		var idx := i
		bb.pressed.connect(func(): _on_music_box_bell_tap(idx))
		grid.add_child(bb)
		_mb_bell_btns.append(bb)

	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 6)
	vb.add_child(foot)

	_mb_replay_btn = UIStyle.make_button("REPLAY CLUE", UIStyle.C_DEEP, UIStyle.C_BRASS, UIStyle.C_MOON, 4)
	_mb_replay_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_mb_replay_btn.pressed.connect(func():
		if _mb_phase == "input" or _mb_phase == "mistake":
			_mb_player_pos = 0
			_mb_phase = "demo"
			_mb_demo_idx = 0
			_mb_demo_timer = 0.35
			_update_music_box_ui()
	)
	foot.add_child(_mb_replay_btn)

	_mb_action_btn = UIStyle.make_button("NEW TUNE", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 4)
	_mb_action_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_mb_action_btn.pressed.connect(func():
		_play_sfx("tap")
		if _mb_phase == "round_win":
			_start_music_box_round(_mb_round + 1)
		elif _mb_phase == "mistake":
			_mb_player_pos = 0
			_mb_phase = "demo"
			_mb_demo_idx = 0
			_mb_demo_timer = 0.35
			_update_music_box_ui()
		else:
			open_music_box()
	)
	foot.add_child(_mb_action_btn)


func open_music_box() -> void:
	_close_all_overlays()
	_mb_rounds_cleared = 0
	_mb_reward_claimed = false
	_mb_bell_flashes = [0.0, 0.0, 0.0, 0.0]
	music_box_overlay.visible = true
	_update_player_input_enabled()
	_start_music_box_round(1)


func _start_music_box_round(round_num: int) -> void:
	_mb_round = clampi(round_num, 1, 3)
	var seq_len := 2 + _mb_round # R1=3, R2=4, R3=5
	# Deterministic-friendly yet varied musical twilight motifs
	var motifs := [
		[0, 1, 2, 3, 1],
		[0, 2, 1, 3, 2],
		[1, 0, 3, 2, 0],
		[2, 1, 0, 3, 1],
	]
	var base_idx := (GameState.night_count + int(GameState.minigame_stats.get("music_box_played", 0)) + _mb_round - 1) % motifs.size()
	var motif: Array = motifs[base_idx]
	_mb_seq.clear()
	for i in range(seq_len):
		_mb_seq.append(int(motif[i % motif.size()]))
	_mb_player_pos = 0
	_mb_phase = "demo"
	_mb_demo_idx = 0
	_mb_demo_timer = 0.45
	_update_music_box_ui()


func _flash_music_box_bell(idx: int) -> void:
	if idx < 0 or idx >= 4:
		return
	_mb_bell_flashes[idx] = 0.34
	_play_sfx("bell_%d" % idx, -3.0)
	_apply_music_box_bell_styles()


func _apply_music_box_bell_styles() -> void:
	for i in range(mini(4, _mb_bell_btns.size())):
		var btn: Button = _mb_bell_btns[i]
		var bdef: Dictionary = MB_BELLS[i]
		var lit := float(_mb_bell_flashes[i]) > 0.02
		btn.add_theme_stylebox_override("normal", UIStyle.make_panel_box(
			bdef["lit"] if lit else bdef["bg"],
			UIStyle.C_GLINT if lit else bdef["border"],
			2 if lit else 1, 6))
		btn.add_theme_color_override("font_color", UIStyle.C_VOID if lit else UIStyle.C_GLINT)


func _tick_music_box(delta: float) -> void:
	var any_lit := false
	for i in range(4):
		if float(_mb_bell_flashes[i]) > 0.0:
			_mb_bell_flashes[i] = maxf(0.0, float(_mb_bell_flashes[i]) - delta)
			any_lit = true
	if any_lit:
		_apply_music_box_bell_styles()
	if _mb_phase == "demo":
		_mb_demo_timer -= delta
		if _mb_demo_timer <= 0.0:
			if _mb_demo_idx < _mb_seq.size():
				_flash_music_box_bell(int(_mb_seq[_mb_demo_idx]))
				_mb_demo_idx += 1
				_mb_demo_timer = 0.50
			else:
				_mb_phase = "input"
				_update_music_box_ui()


func _on_music_box_bell_tap(idx: int) -> void:
	if _mb_phase != "input":
		return
	_flash_music_box_bell(idx)
	if idx == int(_mb_seq[_mb_player_pos]):
		_mb_player_pos += 1
		if _mb_player_pos >= _mb_seq.size():
			_mb_rounds_cleared = maxi(_mb_rounds_cleared, _mb_round)
			if _mb_round < 3:
				_mb_phase = "round_win"
				var partial := 3 if _mb_round == 1 else 6
				_mb_status_lbl.text = "Sweet harmony! Round %d cleared (+%dT banked). Ready for Round %d?" % [_mb_round, partial, _mb_round + 1]
				_play_sfx("token")
			else:
				_mb_phase = "all_win"
				var res := GameState.record_music_box_result(3)
				_mb_reward_claimed = true
				_play_sfx("applause")
				var msg := "MASTER CHIME! +%d Moon Tokens & +1 Bram & Nell Bond!" % int(res.get("tokens", 10))
				if bool(res.get("unlocked_ks", false)):
					msg += " Unlocked: The Clockwork Chime Key!"
				_mb_status_lbl.text = msg
			_update_music_box_ui()
		else:
			_update_music_box_ui()
	else:
		_mb_phase = "mistake"
		if _mb_rounds_cleared > 0 and not _mb_reward_claimed:
			var res := GameState.record_music_box_result(_mb_rounds_cleared)
			_mb_reward_claimed = true
			_mb_status_lbl.text = "A brass tine slipped! Awarded +%d Moon Tokens for Round %d. Try again anytime!" % [int(res.get("tokens", 0)), _mb_rounds_cleared]
		else:
			_mb_status_lbl.text = "A brass tine slipped! Tap TRY AGAIN to watch Round %d's chimes again." % _mb_round
		_update_music_box_ui()


func _update_music_box_ui() -> void:
	_apply_music_box_bell_styles()
	if _mb_phase == "demo":
		_mb_round_lbl.text = "ROUND %d / 3  |  WATCH (%d CHIMES)" % [_mb_round, _mb_seq.size()]
		_mb_status_lbl.text = "Watch and listen as the brass bells glow..."
		_mb_replay_btn.visible = false
		_mb_action_btn.visible = false
	elif _mb_phase == "input":
		_mb_round_lbl.text = "ROUND %d / 3  |  YOUR TURN (%d / %d)" % [_mb_round, _mb_player_pos, _mb_seq.size()]
		_mb_status_lbl.text = "Tap the glowing twilight bells in order!"
		_mb_replay_btn.visible = true
		_mb_action_btn.visible = false
	elif _mb_phase == "round_win":
		_mb_round_lbl.text = "ROUND %d / 3  |  CLEARED!" % _mb_round
		_mb_replay_btn.visible = false
		_mb_action_btn.text = "NEXT ROUND (%d CHIMES)" % (_mb_round + 3)
		_mb_action_btn.visible = true
	elif _mb_phase == "mistake":
		_mb_round_lbl.text = "ROUND %d / 3  |  TRY AGAIN" % _mb_round
		_mb_replay_btn.visible = false
		_mb_action_btn.text = "TRY AGAIN"
		_mb_action_btn.visible = true
	elif _mb_phase == "all_win":
		_mb_round_lbl.text = "MASTER CHIME  |  ALL 3 ROUNDS!"
		_mb_replay_btn.visible = false
		_mb_action_btn.text = "PLAY AGAIN"
		_mb_action_btn.visible = true


# =============================================================================
# v0.8 COMPANIONS EVERYWHERE, PER-ZONE AMBIENCE & CIRCUS SCRAPBOOK
# =============================================================================

func _companion_zone_rect(zone_id: String) -> Rect2:
	match zone_id:
		"midway":
			return Rect2(14, 244, 404, 150)
		"fortune_tent":
			return Rect2(36, 292, 144, 88)
		"big_top":
			return Rect2(34, 258, 148, 92)
		"station":
			return Rect2(30, 256, 150, 98)
		_:
			return Rect2(42, 274, 132, 74)


func _update_companion_follow(delta: float) -> void:
	if not companion_sprite or not companion_sprite.visible or not player:
		_comp_last_player = player.position if player else Vector2.ZERO
		return
	var cid := GameState.active_companion
	var pp := player.position
	var mv := pp - _comp_last_player
	_comp_last_player = pp
	if mv.length() > 40.0:
		# zone change / teleport: snap companion beside the player
		_comp_pos = pp + Vector2(-22.0 if pp.x > 108.0 else 22.0, 8.0)
		mv = Vector2.ZERO
	elif mv.length() > 0.05:
		_comp_trail_dir = mv.normalized()
		_comp_moving_t = 0.35
	_comp_moving_t = maxf(0.0, _comp_moving_t - delta)
	var zs: float = player.zone_scale
	var offset := -_comp_trail_dir * 26.0 * zs + Vector2(0, 6.0)
	var desired := pp + offset
	var zr := _companion_zone_rect(GameState.current_zone)
	desired.x = clampf(desired.x, zr.position.x, zr.end.x)
	desired.y = clampf(desired.y, zr.position.y, zr.end.y)
	var dist := _comp_pos.distance_to(desired)
	var rate := 3.0 if dist > 30.0 else 2.2
	if dist > 120.0:
		_comp_pos = desired
	else:
		_comp_pos = _comp_pos.lerp(desired, minf(1.0, delta * rate))
	var moving := _comp_moving_t > 0.0
	var bob := 0.0
	var base_sc := 0.85 * lerpf(1.0, zs, 0.6)
	if cid == "velvet_moth":
		bob = -6.0 + sin(_ambient_t * (6.0 if moving else 4.5)) * (4.0 if moving else 3.5)
		companion_sprite.scale = Vector2(base_sc + sin(_ambient_t * 9.0) * 0.08, base_sc)
	elif cid == "clockwork_crow":
		bob = -absf(sin(_ambient_t * (6.0 if moving else 2.6))) * (3.0 if moving else 2.2)
		companion_sprite.scale = Vector2(base_sc, base_sc + sin(_ambient_t * 2.2) * 0.02)
	else:
		bob = -absf(sin(_ambient_t * 7.0)) * 1.8 if moving else sin(_ambient_t * 2.2) * 0.8
		companion_sprite.scale = Vector2(base_sc, base_sc * (1.0 + sin(_ambient_t * 2.4) * 0.025))
	var hop_y := 0.0
	if _comp_hop > 0.0:
		_comp_hop = maxf(0.0, _comp_hop - delta * 2.6)
		hop_y = -sin(_comp_hop * PI) * 14.0
	var react_off := Vector2.ZERO
	if _comp_react_t > 0.0 and _comp_react_kind == "moth_circle":
		var a := (1.0 - _comp_react_t / 2.4) * TAU * 2.0
		react_off = Vector2(cos(a) * 14.0, sin(a) * 6.0 - 6.0)
	elif _comp_react_t > 0.0 and _comp_react_kind == "crow_tick":
		react_off = Vector2(sin(_ambient_t * 18.0) * 0.8, 0)
	companion_sprite.position = (_comp_pos + react_off + Vector2(0.0, bob + hop_y)).round()
	companion_sprite.flip_h = pp.x < _comp_pos.x
	# draw behind the player when trailing above them, in front when below
	companion_sprite.z_index = 0
	if _comp_bubble and _comp_react_t > 0.0:
		_comp_bubble.queue_redraw()


const COMPANION_ZONE_LINES := {
	"moon_cat": {
		"home_cart": ["Moon Cat purrs like a tiny brass engine and curls around your boots.", "Moon Cat kneads the crescent rug with velvet paws."],
		"second_cart": ["Moon Cat hops onto the keepsake chest and purrs at the old ledger.", "Moon Cat bats at a curl of dust in the quiet second cart."],
		"midway": ["Moon Cat weaves between the lantern posts, tail curled like a question mark.", "Moon Cat sniffs the sugar-dust air of Nell's Boutique and purrs approvingly."],
		"fortune_tent": ["Moon Cat settles on a velvet cushion and watches the tarot candles blink.", "Moon Cat purrs softly, as if reading fortunes of its own."],
		"big_top": ["Moon Cat sits tall in the spotlight's golden pool, regal as a tiny ringmaster.", "Moon Cat chirps at the high trapeze ropes and purrs against your shin."],
		"station": ["Moon Cat purrs beside the station lantern, warm against the midnight rail-chill.", "Moon Cat watches the moonlit tracks, ears twitching at a far-off whistle."],
	},
	"velvet_moth": {
		"home_cart": ["Velvet Moth flutters in a delighted figure-eight, shedding tiny golden sparkles.", "Velvet Moth hums softly near the amber lantern light."],
		"second_cart": ["Velvet Moth lands on the keepsake wall and fans its plum wings.", "Velvet Moth circles the second cart's lantern like a tiny ribbon."],
		"midway": ["Velvet Moth drifts from lantern to lantern along the Midway, glowing faintly.", "Velvet Moth twirls past the boutique window, admiring the velvet bolts."],
		"fortune_tent": ["Velvet Moth flutters over Sable's cards and settles on the tallest candle.", "Velvet Moth traces a slow spiral through the fortune tent's incense haze."],
		"big_top": ["Velvet Moth circles the Big Top spotlight in a slow, sparkling waltz.", "Velvet Moth flutters up toward the striped canopy and drifts back to you."],
		"station": ["Velvet Moth rests on the station clock, wings opening like a little moon.", "Velvet Moth flutters around the platform lamp, dusting it with gold."],
	},
	"clockwork_crow": {
		"home_cart": ["Clockwork Crow ticks softly and bobs its brass head.", "Clockwork Crow clicks its key-wound wings and hops closer."],
		"second_cart": ["Clockwork Crow taps the keepsake chest twice, as if winding a memory.", "Clockwork Crow ticks in time with the cart's gentle sway."],
		"midway": ["Clockwork Crow ticks softly beside Nell's Boutique, admiring the brass buttons.", "Clockwork Crow cocks its head at the Midway lanterns and gives a tidy whirr."],
		"fortune_tent": ["Clockwork Crow ticks a slow rhythm beside the tarot table.", "Clockwork Crow's gears whir as it studies the candle flames."],
		"big_top": ["Clockwork Crow bows with a neat brass click, ready for the next act.", "Clockwork Crow ticks along with the distant chimes of the Big Top."],
		"station": ["Clockwork Crow ticks in time with the antique station clock.", "Clockwork Crow turns toward the tracks and whirs softly at the midnight breeze."],
	},
}


func _pet_companion() -> void:
	var cid := GameState.active_companion
	var cdef := GameState.get_companion_def(cid)
	if cdef.is_empty():
		return
	_play_sfx("pet")
	_comp_hop = 1.0
	_comp_sparkle_t = 1.0
	GameState.record_favor_action("pet")
	_qa_companion_taps += 1
	var zone := GameState.current_zone
	var lines: Array = COMPANION_ZONE_LINES.get(cid, {}).get(zone, cdef.get("pet_lines", []))
	var line := "%s happily nuzzles near you!" % str(cdef["name"])
	if lines.size() > 0:
		line = str(lines[_comp_zone_pet_idx % lines.size()])
		_comp_zone_pet_idx += 1
	show_toast(line)
	_comp_bubble_text = str(cdef["name"]).to_upper()
	if cid == "moon_cat":
		_comp_bubble_text = "PURRR~"
		_comp_react_kind = "cat_purr"
	elif cid == "velvet_moth":
		_comp_bubble_text = "FLUTTER!"
		_comp_react_kind = "moth_circle"
	else:
		_comp_bubble_text = "TICK-TOCK"
		_comp_react_kind = "crow_tick"
	_comp_react_t = 2.4
	if _comp_bubble:
		_comp_bubble.queue_redraw()


func _draw_comp_bubble() -> void:
	if _comp_react_t <= 0.0 or not companion_sprite or not companion_sprite.visible or not _comp_bubble:
		return
	var font: Font = UIStyle.get_font()
	var txt := _comp_bubble_text
	var tw := font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
	var w := tw + 8.0
	var pos := companion_sprite.position + Vector2(-w * 0.5, -30.0 - (1.0 - minf(1.0, _comp_react_t)) * 3.0)
	var span := 432.0 if GameState.current_zone == "midway" else float(VIEW_W)
	pos.x = clampf(pos.x, 2.0, span - w - 2.0)
	var a := clampf(_comp_react_t / 0.5, 0.0, 1.0)
	var rect := Rect2(pos, Vector2(w, 13))
	_comp_bubble.draw_rect(rect, Color(UIStyle.C_MIDNIGHT.r, UIStyle.C_MIDNIGHT.g, UIStyle.C_MIDNIGHT.b, 0.88 * a))
	_comp_bubble.draw_rect(rect, Color(UIStyle.C_GOLD.r, UIStyle.C_GOLD.g, UIStyle.C_GOLD.b, a), false, 1.0)
	_comp_bubble.draw_string(font, pos + Vector2(4, 10), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(UIStyle.C_GLINT.r, UIStyle.C_GLINT.g, UIStyle.C_GLINT.b, a))


func _draw_zone_ambience() -> void:
	if not zone_ambience_fx:
		return
	if title_overlay and title_overlay.visible:
		return
	var z := GameState.current_zone
	var span_w := 432.0 if z == "midway" else float(VIEW_W)
	var t := _ambient_t
	var gold := UIStyle.C_TWINKLE
	var glint := UIStyle.C_GLINT
	if z == "station":
		# cool midnight mist wisps drifting along the platform
		for i in range(4):
			var y := 318.0 + i * 22.0
			var drift := fmod(t * (6.0 + i * 1.7) + i * 83.0, span_w + 140.0) - 70.0
			var col := Color(0.70, 0.78, 0.98, 0.07 + 0.025 * sin(t * 0.9 + i))
			zone_ambience_fx.draw_rect(Rect2(drift - 60.0, y, 120.0, 9.0), col)
			zone_ambience_fx.draw_rect(Rect2(drift - 38.0, y - 4.0, 76.0, 5.0), Color(col.r, col.g, col.b, col.a * 0.8))
		for j in range(5):
			var sx := fmod(18.0 + j * 43.0, span_w - 12.0) + 6.0
			var sy := 40.0 + (j % 3) * 22.0
			var tw := 0.25 + 0.45 * absf(sin(t * 1.7 + j * 1.9))
			zone_ambience_fx.draw_rect(Rect2(sx, sy, 1, 1), Color(glint.r, glint.g, glint.b, tw))
	elif z == "big_top":
		# warm drifting dust in the spotlight
		for i in range(9):
			var px := 108.0 + sin(t * 0.35 + i * 1.3) * (18.0 + i * 5.0)
			var py := 110.0 + fmod(t * (5.0 + (i % 3) * 2.0) + i * 37.0, 230.0)
			var a := 0.18 + 0.22 * absf(sin(t * 1.3 + i))
			zone_ambience_fx.draw_rect(Rect2(px, py, 1, 1), Color(gold.r, gold.g, gold.b, a))
		# spotlight breathing
		var br := 0.05 + 0.035 * sin(t * 1.1)
		zone_ambience_fx.draw_circle(Vector2(108, 286), 40.0 + sin(t * 1.1) * 3.0, Color(1.0, 0.82, 0.48, br))
	elif z == "midway" or z == "fortune_tent":
		# firefly motes drifting lazily
		for i in range(8):
			var fx := fmod(12.0 + i * 53.0 + sin(t * 0.6 + i) * 9.0, span_w - 8.0) + 4.0
			var fy := 230.0 + (i % 4) * 34.0 + sin(t * 0.9 + i * 2.1) * 6.0
			var glow := 0.25 + 0.55 * maxf(0.0, sin(t * 1.6 + i * 1.1))
			zone_ambience_fx.draw_circle(Vector2(fx, fy), 2.2, Color(gold.r, gold.g, gold.b, glow * 0.18))
			zone_ambience_fx.draw_rect(Rect2(fx, fy, 1, 1), Color(glint.r, glint.g, glint.b, glow))
	else:
		# train carts: gentle warm dust motes
		for i in range(5):
			var cx := 30.0 + i * 38.0 + sin(t * 0.5 + i * 1.7) * 6.0
			var cy := 150.0 + fmod(t * 3.0 + i * 41.0, 190.0)
			var ca := 0.12 + 0.16 * absf(sin(t * 1.2 + i))
			zone_ambience_fx.draw_rect(Rect2(cx, cy, 1, 1), Color(gold.r, gold.g, gold.b, ca))


func _build_scrapbook_tab() -> void:
	GameState.evaluate_stamps(false)
	var count := GameState.get_unlocked_stamp_count()
	var head := PanelContainer.new()
	head.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_NIGHT, UIStyle.C_GOLD, 1, 4))
	_journal_list.add_child(head)
	var hv := VBoxContainer.new()
	hv.add_theme_constant_override("separation", 2)
	head.add_child(hv)
	var hh := HBoxContainer.new()
	hv.add_child(hh)
	var hl := UIStyle.make_title_label("MILESTONE STAMPS", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 10)
	hl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hh.add_child(hl)
	hh.add_child(UIStyle.make_title_label("%d / 10 STAMPS" % count, UIStyle.C_GLINT, HORIZONTAL_ALIGNMENT_RIGHT, 10))
	var bar_bg := ColorRect.new()
	bar_bg.color = UIStyle.C_VOID
	bar_bg.custom_minimum_size = Vector2(180, 6)
	var bar_fill := ColorRect.new()
	bar_fill.color = UIStyle.C_GOLD
	bar_fill.position = Vector2(1, 1)
	bar_fill.size = Vector2(maxf(2.0, 178.0 * float(count) / 10.0), 4)
	bar_bg.add_child(bar_fill)
	hv.add_child(bar_bg)
	var reward_txt := "Collect 6 stamps for The Brass Scrapbook Seal + 12 Tokens."
	if count >= 10:
		reward_txt = "TROUPE CHRONICLER BADGE earned - every stamp collected!"
	elif count >= 6:
		reward_txt = "Brass Scrapbook Seal earned! %d more for the Chronicler Badge." % (10 - count)
	hv.add_child(UIStyle.make_label(reward_txt, UIStyle.C_AMBER if count >= 6 else UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))

	var idx := 0
	for s in GameState.MILESTONE_STAMPS:
		idx += 1
		var sid := str(s["id"])
		var unlocked := GameState.is_stamp_unlocked(sid)
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(
			UIStyle.C_NIGHT if unlocked else UIStyle.C_DEEP,
			UIStyle.C_GOLD if unlocked else UIStyle.C_PLUM, 1, 3))
		_journal_list.add_child(card)
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 5)
		card.add_child(hb)
		var ic := TextureRect.new()
		var ip := "res://assets/ui/stamp_%02d.png" % idx if unlocked else "res://assets/ui/stamp_locked.png"
		if ResourceLoader.exists(ip):
			ic.texture = load(ip)
		ic.custom_minimum_size = Vector2(26, 26)
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		hb.add_child(ic)
		var iv := VBoxContainer.new()
		iv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		iv.add_theme_constant_override("separation", 1)
		hb.add_child(iv)
		iv.add_child(UIStyle.make_label("%d. %s%s" % [idx, str(s["name"]).to_upper(), "  [STAMPED]" if unlocked else ""], UIStyle.C_GLINT if unlocked else UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))
		iv.add_child(UIStyle.make_label(str(s["desc"]), UIStyle.C_MOON if unlocked else UIStyle.C_PLUM, HORIZONTAL_ALIGNMENT_LEFT, true))

	# Memory Notes / Keepsakes Showcase
	var mem := PanelContainer.new()
	mem.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_NIGHT, UIStyle.C_BRASS, 1, 4))
	_journal_list.add_child(mem)
	var mv := VBoxContainer.new()
	mv.add_theme_constant_override("separation", 2)
	mem.add_child(mv)
	mv.add_child(UIStyle.make_title_label("MEMORY NOTES & KEEPSAKES", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 10))
	var ks_total: int = GameState.catalog.get("keepsakes", []).size()
	var bond_total := 0
	for nid in GameState.npc_bonds.keys():
		bond_total += GameState.get_bond_rank(str(nid))
	mv.add_child(UIStyle.make_label("Night %d with the Archadia Twilight Troupe" % GameState.night_count, UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_LEFT, true))
	mv.add_child(UIStyle.make_label("Keepsakes found: %d/%d   Bond ranks: %d/18" % [GameState.keepsakes.size(), ks_total, bond_total], UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))
	mv.add_child(UIStyle.make_label("Stage shows: %d   Favors done: %d   Tea brewed: %d" % [GameState.stage_shows_played, GameState.favors_completed_total, GameState.tea_brews_total], UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))
	var comp_names: Array = []
	for cid in GameState.owned_companions:
		var cd := GameState.get_companion_def(str(cid))
		comp_names.append(str(cd.get("name", cid)) + (" (walking with you)" if str(cid) == GameState.active_companion else ""))
	mv.add_child(UIStyle.make_label("Companions: " + (", ".join(comp_names) if not comp_names.is_empty() else "none yet - visit the Moon Ottoman in your cart"), UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true))
	var shown := 0
	for k in GameState.catalog.get("keepsakes", []):
		var kid := str(k.get("id", ""))
		if GameState.keepsakes.has(kid):
			shown += 1
			mv.add_child(UIStyle.make_label("* " + str(k.get("name", "")), UIStyle.C_GLINT, HORIZONTAL_ALIGNMENT_LEFT, true))
	if shown == 0:
		mv.add_child(UIStyle.make_label("No keepsakes yet - explore the troupe grounds.", UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))
	if GameState.chronicler_badge_claimed:
		mv.add_child(UIStyle.make_label("BADGE: Troupe Chronicler", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, true))

	# Companion chooser (if adopted)
	if not GameState.owned_companions.is_empty():
		var cc := PanelContainer.new()
		cc.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_BRASS, 1, 4))
		_journal_list.add_child(cc)
		var cv := VBoxContainer.new()
		cv.add_theme_constant_override("separation", 3)
		cc.add_child(cv)
		cv.add_child(UIStyle.make_title_label("WHO WALKS WITH YOU", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 10))
		for cid2 in GameState.owned_companions:
			var c := str(cid2)
			var cd2 := GameState.get_companion_def(c)
			var active := c == GameState.active_companion
			var b := UIStyle.make_button(str(cd2.get("name", c)).to_upper() + ("  [WITH YOU]" if active else "  - CHOOSE"), UIStyle.C_BURGUNDY if active else UIStyle.C_DEEP, UIStyle.C_GOLD, UIStyle.C_GLINT if active else UIStyle.C_MOON, 3)
			b.pressed.connect(func():
				_play_sfx("pet")
				GameState.adopt_or_select_companion(c)
				_refresh_companion_sprite()
				_refresh_journal()
			)
			cv.add_child(b)


# v0.8 QA-only debug bridge: inactive unless the page URL carries ?qa=v8
var _qa_cb_ref = null

func _setup_qa_bridge() -> void:
	if not OS.has_feature("web"):
		return
	var q = JavaScriptBridge.eval("String(window.location.search || '')", true)
	if typeof(q) != TYPE_STRING or not (str(q).contains("qa=v8") or str(q).contains("qa=v9") or str(q).contains("qa=v10")):
		return
	_qa_cb_ref = JavaScriptBridge.create_callback(_qa_command)
	var win = JavaScriptBridge.get_interface("window")
	win.sadClownQA = _qa_cb_ref
	JavaScriptBridge.eval("window.__qaReady = true;", true)


func _qa_command(args: Array) -> void:
	if args.is_empty():
		return
	var cmd := str(args[0])
	var parts := cmd.split(":")
	match parts[0]:
		"seed":
			GameState.created_character = true
			GameState.tutorial_done = true
			GameState.second_cart_unlocked = true
			for c in ["moon_cat", "velvet_moth"]:
				if not GameState.owned_companions.has(c):
					GameState.owned_companions.append(c)
			GameState.active_companion = "moon_cat"
			GameState.npc_bonds["vesper"] = 9
			GameState.minigame_stats["toss_played"] = 1
			GameState.save_game()
			_close_all_overlays()
			load_zone("home_cart", false)
		"unlock_more":
			GameState.stage_shows_played = maxi(1, GameState.stage_shows_played)
			GameState.gala_completed = true
			GameState.save_game()
		"zone":
			if parts.size() > 1:
				_close_all_overlays()
				load_zone(parts[1], false)
		"journal":
			open_journal(parts[1] if parts.size() > 1 else "bonds")
		"close":
			_close_all_overlays()
		"export_code":
			JavaScriptBridge.eval("window.__qaCode = %s;" % JSON.stringify(GameState.export_save_code()), true)
		"restore":
			var code_in = JavaScriptBridge.eval("String(window.__qaRestoreInput || '')", true)
			var rr := apply_restore_code(str(code_in))
			JavaScriptBridge.eval("window.__qaRestoreResult = %s;" % JSON.stringify(rr), true)
		"open_info":
			open_wardrobe_shop("stats")
		"open_title":
			open_title_screen()
		"open_curtain_call":
			open_curtain_call(false)
		"open_curtain_call_title":
			open_curtain_call(true)
		"scroll_curtain_call":
			if _cc_scroll:
				_cc_scroll.scroll_vertical = 9999
		"copy_code_ui":
			_on_copy_save_code()
		"fill_restore_ui":
			if _sb_restore_box:
				_sb_restore_box.text = str(JavaScriptBridge.eval("String(window.__qaRestoreInput || '')", true))
		"load_code_ui":
			_on_load_save_code()
		"scramble":
			GameState.tokens = 1
			GameState.night_count = 9
			GameState.owned_companions = ["clockwork_crow"]
			GameState.active_companion = "clockwork_crow"
			GameState.equipped["coat"] = "coat_capelet"
			GameState.coat_dye = "original"
			GameState.gala_completed = false
			GameState.stage_shows_played = 0
			GameState.stamps_announced.clear()
			GameState.save_game()
			load_zone("home_cart", false)
		"populate":
			GameState.tokens = 77
			GameState.night_count = 4
			for c in ["moon_cat", "velvet_moth", "clockwork_crow"]:
				if not GameState.owned_companions.has(c):
					GameState.owned_companions.append(c)
			GameState.active_companion = "velvet_moth"
			if not GameState.owned_items.has("coat_opera"):
				GameState.owned_items.append("coat_opera")
			GameState.equipped["coat"] = "coat_opera"
			GameState.coat_dye = "crimson"
			if not GameState.owned_dyes.has("crimson"):
				GameState.owned_dyes.append("crimson")
			GameState.gala_completed = true
			GameState.stage_shows_played = 2
			GameState.evaluate_stamps(false)
			GameState.save_game()
		"state":
			var d := {
				"zone": GameState.current_zone,
				"companion": GameState.active_companion,
				"comp_visible": companion_sprite.visible if companion_sprite else false,
				"comp_pos": [companion_sprite.position.x, companion_sprite.position.y] if companion_sprite else [],
				"player_pos": [player.position.x, player.position.y] if player else [],
				"cam": [cam.position.x, cam.position.y] if cam else [],
				"taps": _qa_companion_taps,
				"react": _comp_react_t,
				"stamps": GameState.get_unlocked_stamp_count(),
				"journal_tab": _journal_tab,
				"journal_open": journal_overlay.visible if journal_overlay else false,
				"ambience": AudioManager._current_path,
				"ambience_playing": (AudioManager._active.playing if AudioManager._active else false),
				"muted": GameState.muted,
				"tokens": GameState.tokens,
				"night": GameState.night_count,
				"owned_companions": GameState.owned_companions.duplicate(),
				"equipped": GameState.equipped.duplicate(),
				"coat_dye": GameState.coat_dye,
				"owned_items": GameState.owned_items.duplicate(),
				"look": GameState.look.duplicate(),
				"sb_status": (_sb_status_lbl.text if (_sb_status_lbl and is_instance_valid(_sb_status_lbl)) else ""),
				"sb_code_len": (_sb_code_box.text.length() if (_sb_code_box and is_instance_valid(_sb_code_box)) else 0),
				"has_playbill": GameState.keepsakes.has("playbill_v10"),
				"curtain_call_open": (curtain_call_overlay.visible if curtain_call_overlay else false),
				"title_open": (title_overlay.visible if title_overlay else false),
				"keepsakes_count": GameState.keepsakes.size(),
			}
			JavaScriptBridge.eval("window.__qaState = %s;" % JSON.stringify(d), true)


# -----------------------------------------------------------------------------
# v0.9 SAVE BACKUP & RESTORE CODE (inside BAG -> INFO)
# -----------------------------------------------------------------------------

var _sb_code_box: TextEdit
var _sb_restore_box: TextEdit
var _sb_status_lbl: Label
var _sb_last_code: String = ""


func _sb_style_text(te: TextEdit) -> void:
	te.add_theme_font_override("font", UIStyle.get_font())
	te.add_theme_font_size_override("font_size", 8)
	te.add_theme_color_override("font_color", UIStyle.C_MOON)
	te.add_theme_color_override("caret_color", UIStyle.C_TWINKLE)
	te.add_theme_stylebox_override("normal", UIStyle.make_panel_box(UIStyle.C_VOID, UIStyle.C_BRASS, 1, 3))
	te.add_theme_stylebox_override("focus", UIStyle.make_panel_box(UIStyle.C_VOID, UIStyle.C_GOLD, 1, 3))
	te.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	te.scroll_fit_content_height = false


func _build_save_backup_section() -> void:
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 4))
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 3)
	panel.add_child(vb)

	var hdr := UIStyle.make_label("SAVE BACKUP", UIStyle.C_TWINKLE)
	hdr.add_theme_font_size_override("font_size", 10)
	vb.add_child(hdr)
	vb.add_child(UIStyle.make_label("Copy a code to keep your troupe safe, or move it to another phone or browser.", UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true))

	var copy_btn := UIStyle.make_button("COPY SAVE CODE", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_GLINT, 3)
	copy_btn.pressed.connect(_on_copy_save_code)
	vb.add_child(copy_btn)

	_sb_code_box = TextEdit.new()
	_sb_code_box.custom_minimum_size = Vector2(0, 46)
	_sb_code_box.editable = false
	_sb_code_box.placeholder_text = "Your save code appears here."
	_sb_style_text(_sb_code_box)
	if _sb_last_code != "":
		_sb_code_box.text = _sb_last_code
	vb.add_child(_sb_code_box)

	vb.add_child(UIStyle.make_label("RESTORE SAVE CODE", UIStyle.C_TWINKLE))
	_sb_restore_box = TextEdit.new()
	_sb_restore_box.custom_minimum_size = Vector2(0, 40)
	_sb_restore_box.placeholder_text = "Paste an SC1: save code here"
	_sb_style_text(_sb_restore_box)
	vb.add_child(_sb_restore_box)

	var load_btn := UIStyle.make_button("LOAD CODE", UIStyle.C_NIGHT, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 3)
	load_btn.pressed.connect(_on_load_save_code)
	vb.add_child(load_btn)

	_sb_status_lbl = UIStyle.make_label("", UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_LEFT, true)
	vb.add_child(_sb_status_lbl)
	ws_list_box.add_child(panel)


func _copy_text_to_clipboard(txt: String) -> void:
	DisplayServer.clipboard_set(txt)
	if OS.has_feature("web"):
		var js_txt := JSON.stringify(txt)
		JavaScriptBridge.eval("(function(t){try{if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).catch(function(){});}}catch(e){}try{var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.top='0';a.style.left='0';a.style.opacity='0';document.body.appendChild(a);a.focus();a.select();a.setSelectionRange(0,t.length);document.execCommand('copy');document.body.removeChild(a);}catch(e){}})(" + js_txt + ");", true)


func _on_copy_save_code() -> void:
	_play_sfx("tap")
	var code := GameState.export_save_code()
	_sb_last_code = code
	if _sb_code_box:
		_sb_code_box.text = code
	_copy_text_to_clipboard(code)
	if _sb_status_lbl:
		_sb_status_lbl.add_theme_color_override("font_color", UIStyle.C_TWINKLE)
		_sb_status_lbl.text = "Save code copied! (%d characters)" % code.length()
	show_toast("Save code copied!")


func _on_load_save_code() -> void:
	_play_sfx("tap")
	var code := _sb_restore_box.text if _sb_restore_box else ""
	var res := apply_restore_code(code)
	if _sb_status_lbl and is_instance_valid(_sb_status_lbl):
		if bool(res["ok"]):
			_sb_status_lbl.add_theme_color_override("font_color", UIStyle.C_TWINKLE)
			_sb_status_lbl.text = "Save restored!"
		else:
			_sb_status_lbl.add_theme_color_override("font_color", UIStyle.C_AMBER)
			_sb_status_lbl.text = "Could not restore: " + str(res["error"])


func apply_restore_code(code: String) -> Dictionary:
	var res := GameState.restore_save_code(code)
	if not bool(res["ok"]):
		show_toast(str(res["error"]))
		return res
	_close_all_overlays()
	var z := GameState.current_zone
	if not ["home_cart", "second_cart", "midway", "fortune_tent", "big_top", "station"].has(z):
		z = "home_cart"
	load_zone(z, false)
	_refresh_companion_sprite()
	_apply_color_scheme()
	if token_label:
		token_label.text = str(GameState.tokens)
	if not GameState.created_character:
		open_title_screen()
	else:
		open_wardrobe_shop("stats")
		if _sb_status_lbl and is_instance_valid(_sb_status_lbl):
			_sb_status_lbl.add_theme_color_override("font_color", UIStyle.C_TWINKLE)
			_sb_status_lbl.text = "Save restored!"
	show_toast("Save restored!")
	return res


# =============================================================================
# v1.0 ARCHADIA TWILIGHT TROUPE CURTAIN CALL & CREDITS
# =============================================================================

var _cc_scroll: ScrollContainer
var _cc_portrait: PortraitView
var _cc_stats_lbl: Label
var _cc_comp_lbl: Label
var _cc_playbill_badge: Label
var _cc_close_btn: Button
var _cc_return_to_title: bool = false

const CURTAIN_CALL_CAST := [
	{"name": "Vesper", "role": "Lantern Keeper", "note": "Keeps every twilight lamp trimmed and the troupe ledger warm for late travelers."},
	{"name": "Marlowe", "role": "Ringmaster", "note": "Still saves the center spotlight under the Big Top for your next midnight bow."},
	{"name": "Bram", "role": "Barker & Strongman", "note": "Rings the midway brass bell with a booming cheer whenever you pass his booth."},
	{"name": "Nell", "role": "Stitch & Dye Seamstress", "note": "Keeps velvet bolts and silver thread ready for whatever look you dream up next."},
	{"name": "Sable", "role": "Velvet Fortune Seer", "note": "Draws crescent cards by candlelight and insists the stars favor gentle hearts."},
	{"name": "Pietro", "role": "Midnight Musician", "note": "Plays the twilight waltz from the station platform until the last train rolls home."},
]


func _build_curtain_call_overlay() -> void:
	curtain_call_overlay = Control.new()
	curtain_call_overlay.position = Vector2.ZERO
	curtain_call_overlay.size = Vector2(VIEW_W, VIEW_H)
	curtain_call_overlay.visible = false
	ui_layer.add_child(curtain_call_overlay)

	var dim := ColorRect.new()
	dim.position = Vector2.ZERO
	dim.size = Vector2(VIEW_W, VIEW_H)
	dim.color = Color(0.03, 0.02, 0.07, 0.94)
	curtain_call_overlay.add_child(dim)

	var outer := PanelContainer.new()
	outer.position = Vector2(8, 12)
	outer.size = Vector2(VIEW_W - 16, VIEW_H - 24)
	outer.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_MIDNIGHT, UIStyle.C_GOLD, 2, 6))
	curtain_call_overlay.add_child(outer)

	var root_vb := VBoxContainer.new()
	root_vb.add_theme_constant_override("separation", 5)
	outer.add_child(root_vb)

	# Header banner
	var hdr := HBoxContainer.new()
	hdr.add_theme_constant_override("separation", 4)
	root_vb.add_child(hdr)

	var hdr_left := VBoxContainer.new()
	hdr_left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr_left.add_theme_constant_override("separation", 1)
	hdr.add_child(hdr_left)

	var k_lbl := UIStyle.make_label("ARCHADIA TWILIGHT TROUPE", UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_LEFT)
	k_lbl.add_theme_font_size_override("font_size", 8)
	hdr_left.add_child(k_lbl)

	var t_lbl := UIStyle.make_title_label("CURTAIN CALL - v1.0", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_LEFT, 11)
	hdr_left.add_child(t_lbl)

	var b_x := UIStyle.make_button("X", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_MOON, 2)
	b_x.custom_minimum_size = Vector2(20, 18)
	b_x.pressed.connect(_close_curtain_call)
	hdr.add_child(b_x)

	# Scrollable body
	_cc_scroll = ScrollContainer.new()
	_cc_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_cc_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_cc_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root_vb.add_child(_cc_scroll)

	var body_vb := VBoxContainer.new()
	body_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body_vb.add_theme_constant_override("separation", 6)
	_cc_scroll.add_child(body_vb)

	# 1. Player High-Res Dressed Portrait Showcase Card
	var p_card := PanelContainer.new()
	p_card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_GOLD, 1, 5))
	body_vb.add_child(p_card)

	var p_vb := VBoxContainer.new()
	p_vb.add_theme_constant_override("separation", 4)
	p_card.add_child(p_vb)

	p_vb.add_child(UIStyle.make_label("* STAR OF THE TWILIGHT TROUPE *", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER))

	var p_center := CenterContainer.new()
	p_vb.add_child(p_center)

	_cc_portrait = PortraitView.new()
	_cc_portrait.custom_minimum_size = Vector2(126, 168)
	p_center.add_child(_cc_portrait)

	_cc_stats_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_CENTER, true)
	p_vb.add_child(_cc_stats_lbl)

	_cc_playbill_badge = UIStyle.make_label("* Keepsake: Curtain Call Playbill *", UIStyle.C_GLINT, HORIZONTAL_ALIGNMENT_CENTER, true)
	_cc_playbill_badge.visible = false
	p_vb.add_child(_cc_playbill_badge)

	# 2. Troupe Cast Roll Call Card
	var cast_card := PanelContainer.new()
	cast_card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_DEEP, UIStyle.C_BRASS, 1, 5))
	body_vb.add_child(cast_card)

	var cast_vb := VBoxContainer.new()
	cast_vb.add_theme_constant_override("separation", 5)
	cast_card.add_child(cast_vb)

	cast_vb.add_child(UIStyle.make_label("* TROUPE CAST ROLL CALL *", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER))

	for entry in CURTAIN_CALL_CAST:
		var row_vb := VBoxContainer.new()
		row_vb.add_theme_constant_override("separation", 1)
		cast_vb.add_child(row_vb)
		var name_lbl := UIStyle.make_label("%s - %s" % [str(entry["name"]), str(entry["role"])], UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_LEFT, true)
		row_vb.add_child(name_lbl)
		var note_lbl := UIStyle.make_label(str(entry["note"]), UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_LEFT, true)
		row_vb.add_child(note_lbl)

	_cc_comp_lbl = UIStyle.make_label("", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_LEFT, true)
	cast_vb.add_child(_cc_comp_lbl)

	# 3. Credits Card
	var cred_card := PanelContainer.new()
	cred_card.add_theme_stylebox_override("panel", UIStyle.make_panel_box(UIStyle.C_NIGHT, UIStyle.C_GOLD, 1, 5))
	body_vb.add_child(cred_card)

	var cred_vb := VBoxContainer.new()
	cred_vb.add_theme_constant_override("separation", 4)
	cred_card.add_child(cred_vb)

	cred_vb.add_child(UIStyle.make_label("* CREDITS *", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER))
	cred_vb.add_child(UIStyle.make_title_label("ARCHADIA STUDIO", UIStyle.C_AMBER, HORIZONTAL_ALIGNMENT_CENTER, 10))
	cred_vb.add_child(UIStyle.make_label("Concept, Direction & World of the Twilight Troupe", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_CENTER, true))
	cred_vb.add_child(UIStyle.make_label("SAD CLOWN v1.0", UIStyle.C_TWINKLE, HORIZONTAL_ALIGNMENT_CENTER))
	cred_vb.add_child(UIStyle.make_label("A Cozy Gothic Portrait Game for iPhone & Web", UIStyle.C_PALE, HORIZONTAL_ALIGNMENT_CENTER, true))
	cred_vb.add_child(UIStyle.make_label("Thank you for walking the lanterns of the Archadia Twilight Troupe. May the midnight bells always ring soft for you.", UIStyle.C_MOON, HORIZONTAL_ALIGNMENT_CENTER, true))

	# Bottom close button
	_cc_close_btn = UIStyle.make_button("BACK TO TROUPE", UIStyle.C_BURGUNDY, UIStyle.C_GOLD, UIStyle.C_TWINKLE, 5)
	_cc_close_btn.custom_minimum_size = Vector2(0, 22)
	_cc_close_btn.pressed.connect(_close_curtain_call)
	root_vb.add_child(_cc_close_btn)


func open_curtain_call(from_title: bool = false) -> void:
	_close_all_overlays()
	_cc_return_to_title = from_title
	if not from_title:
		if not GameState.keepsakes.has("playbill_v10"):
			GameState.grant_keepsake("playbill_v10")
			show_toast("Keepsake Unlocked: Curtain Call Playbill!")
	_refresh_curtain_call()
	curtain_call_overlay.visible = true
	if _cc_scroll:
		_cc_scroll.scroll_vertical = 0
	_update_player_input_enabled()


func _refresh_curtain_call() -> void:
	if _cc_portrait:
		_cc_portrait.show_player()
	var comp_name := "None Yet"
	var comp_note := "Companion: Visit the Home Cart cushion to adopt a twilight companion."
	if GameState.active_companion != "":
		var cdef := GameState.get_companion_def(GameState.active_companion)
		comp_name = str(cdef.get("name", GameState.active_companion))
		comp_note = "%s (Companion) - Walks faithfully at your heels beneath every lantern." % comp_name
	if _cc_stats_lbl:
		_cc_stats_lbl.text = "Night %d  |  %s\nCompanion: %s\nWardrobe: %d  |  Stamps: %d / 10" % [
			GameState.night_count,
			GameState.get_demeanor_label(),
			comp_name,
			GameState.owned_items.size(),
			GameState.get_unlocked_stamp_count(),
		]
	if _cc_comp_lbl:
		_cc_comp_lbl.text = comp_note
	if _cc_playbill_badge:
		_cc_playbill_badge.visible = GameState.keepsakes.has("playbill_v10")
	if _cc_close_btn:
		_cc_close_btn.text = "RETURN TO TITLE" if _cc_return_to_title else "BACK TO TROUPE"


func _close_curtain_call() -> void:
	_play_sfx("tap")
	var go_title := _cc_return_to_title
	_cc_return_to_title = false
	_close_all_overlays()
	if go_title:
		open_title_screen()
