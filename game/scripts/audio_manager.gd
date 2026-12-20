extends Node
## v0.8 subtle per-zone ambience loops, layered softly beneath the BGM.
## Obeys the SND mute toggle via GameState.muted.

const ZONE_LOOPS := {
	"home_cart": "res://assets/audio/amb_train_cart.wav",
	"second_cart": "res://assets/audio/amb_train_cart.wav",
	"midway": "res://assets/audio/amb_lantern_breeze.wav",
	"fortune_tent": "res://assets/audio/amb_lantern_breeze.wav",
	"big_top": "res://assets/audio/amb_big_top.wav",
	"station": "res://assets/audio/amb_station.wav",
}
const TARGET_DB := -21.0
const FADE_SPEED := 14.0 # dB per second

var _players: Array = []
var _streams: Dictionary = {}
var _current_path: String = ""
var _active: AudioStreamPlayer
var _fading: AudioStreamPlayer
var _started: bool = false
var _zone: String = ""


func _ready() -> void:
	for i in range(2):
		var p := AudioStreamPlayer.new()
		p.volume_db = -60.0
		add_child(p)
		_players.append(p)
	for path in ZONE_LOOPS.values():
		if not _streams.has(path) and ResourceLoader.exists(path):
			var st = load(path)
			if st is AudioStreamWAV:
				st.loop_mode = AudioStreamWAV.LOOP_FORWARD
				st.loop_begin = 0
				st.loop_end = int(st.get_length() * st.mix_rate)
			_streams[path] = st


func set_zone(zone_id: String) -> void:
	_zone = zone_id
	var path := str(ZONE_LOOPS.get(zone_id, ""))
	if path == _current_path:
		return
	_current_path = path
	if _active and _active.playing:
		_fading = _active
	_active = null
	if path != "" and _streams.has(path):
		var p: AudioStreamPlayer = _players[0] if _players[0] != _fading else _players[1]
		p.stream = _streams[path]
		p.volume_db = -60.0
		_active = p
		if _started and not GameState.muted:
			p.play()


func start() -> void:
	_started = true
	if GameState.muted:
		return
	if _active and not _active.playing:
		_active.play()


func refresh_mute() -> void:
	if GameState.muted:
		for p in _players:
			p.stop()
	else:
		_started = true
		if _active and not _active.playing:
			_active.volume_db = -60.0
			_active.play()


func _process(delta: float) -> void:
	if GameState.muted:
		for p in _players:
			if p.playing:
				p.stop()
		return
	if _active and _started:
		if not _active.playing:
			_active.play()
		_active.volume_db = minf(TARGET_DB, _active.volume_db + FADE_SPEED * delta)
	if _fading:
		_fading.volume_db -= FADE_SPEED * 1.5 * delta
		if _fading.volume_db <= -58.0:
			_fading.stop()
			_fading = null
