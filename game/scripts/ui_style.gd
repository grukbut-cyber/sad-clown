class_name UIStyle
extends RefCounted

const C_VOID := Color("0B0816")
const C_MIDNIGHT := Color("17112B")
const C_DEEP := Color("241A40")
const C_NIGHT := Color("322454")
const C_PLUM := Color("5C437F")
const C_TWILIGHT := Color("7E66A0")
const C_PALE := Color("A895C4")
const C_MIST := Color("CFC3E2")
const C_BURGUNDY := Color("55203A")
const C_CRIMSON := Color("7E2E42")
const C_RUST := Color("A34A3C")
const C_BURNT := Color("C96E3A")
const C_AMBER := Color("E9A25A")
const C_LANTERN := Color("ECC9A4")
const C_MOON := Color("E9DFC8")
const C_TEAR := Color("6E86B8")
const C_BRASS := Color("8C6A33")
const C_GOLD := Color("C29A4E")
const C_TWINKLE := Color("EBCB7A")
const C_GLINT := Color("F8E9B8")

static var _font: Font = null
static var _title_font: Font = null


static func get_font() -> Font:
	if _font == null:
		_font = load("res://assets/fonts/body_serif.fnt")
	return _font


static func get_title_font() -> Font:
	if _title_font == null:
		_title_font = load("res://assets/fonts/title_serif.fnt")
	return _title_font


static func make_panel_box(bg: Color = C_MIDNIGHT, border: Color = C_GOLD, bw: int = 1, pad: int = 4) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.border_width_left = bw
	sb.border_width_top = bw
	sb.border_width_right = bw
	sb.border_width_bottom = bw
	sb.content_margin_left = pad
	sb.content_margin_top = pad
	sb.content_margin_right = pad
	sb.content_margin_bottom = pad
	sb.anti_aliasing = false
	return sb


static func make_title_label(text: String, col: Color = C_TWINKLE, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT, sz: int = 11) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", get_title_font())
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", col)
	l.horizontal_alignment = align
	return l


static func make_label(text: String, col: Color = C_MOON, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT, wrap: bool = false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", get_font())
	l.add_theme_font_size_override("font_size", 10)
	l.add_theme_color_override("font_color", col)
	l.add_theme_constant_override("line_spacing", 1)
	l.horizontal_alignment = align
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


static func make_button(text: String, bg: Color = C_DEEP, border: Color = C_BRASS, txt_col: Color = C_MOON, pad: int = 3) -> Button:
	var b := Button.new()
	b.text = text
	b.add_theme_font_override("font", get_font())
	b.add_theme_font_size_override("font_size", 10)
	b.add_theme_color_override("font_color", txt_col)
	b.add_theme_color_override("font_hover_color", C_GLINT)
	b.add_theme_color_override("font_pressed_color", C_AMBER)
	b.add_theme_color_override("font_disabled_color", C_PLUM)
	b.add_theme_stylebox_override("normal", make_panel_box(bg, border, 1, pad))
	b.add_theme_stylebox_override("hover", make_panel_box(C_NIGHT, C_GOLD, 1, pad))
	b.add_theme_stylebox_override("pressed", make_panel_box(C_BURGUNDY, C_AMBER, 1, pad))
	b.add_theme_stylebox_override("disabled", make_panel_box(C_VOID, C_NIGHT, 1, pad))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.focus_mode = Control.FOCUS_NONE
	return b


static func make_stat_row(stat_name: String, value: int, fill_col: Color, bar_w: int = 44, on_tap: Callable = Callable()) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 3)
	var lbl := make_label(stat_name.to_upper(), C_MOON)
	lbl.custom_minimum_size = Vector2(30, 10)
	lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(lbl)

	var bar_bg := ColorRect.new()
	bar_bg.color = C_VOID
	bar_bg.custom_minimum_size = Vector2(bar_w, 5)
	bar_bg.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE

	var border := ReferenceRect.new()
	border.border_color = C_PLUM
	border.border_width = 1.0
	border.editor_only = false
	border.set_anchors_preset(Control.PRESET_FULL_RECT)
	border.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar_bg.add_child(border)

	var fill := ColorRect.new()
	fill.color = fill_col
	var frac: float = clampf(float(value) / 8.0, 0.08, 1.0)
	fill.position = Vector2(1, 1)
	fill.size = Vector2(maxf(2.0, (bar_w - 2) * frac), 3)
	fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar_bg.add_child(fill)
	row.add_child(bar_bg)

	var val_lbl := make_label(str(value), C_TWINKLE, HORIZONTAL_ALIGNMENT_RIGHT)
	val_lbl.custom_minimum_size = Vector2(10, 10)
	val_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(val_lbl)

	if on_tap.is_valid():
		row.mouse_filter = Control.MOUSE_FILTER_STOP
		row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		row.gui_input.connect(func(ev: InputEvent):
			if (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT) or (ev is InputEventScreenTouch and ev.pressed):
				on_tap.call()
		)
	return row
