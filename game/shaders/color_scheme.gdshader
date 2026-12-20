shader_type canvas_item;

uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_nearest;
uniform float scheme_id = 0.0;

void fragment() {
	vec4 src = texture(screen_texture, SCREEN_UV);
	vec3 col = src.rgb;
	float lum = dot(col, vec3(0.299, 0.587, 0.114));

	if (scheme_id < 0.5) {
		// 0: TWILIGHT (Default) - Deep violet-purple shadows, plum midtones, warm amber lantern highlights
		vec3 shadow_tint = vec3(0.10, 0.04, 0.24);
		vec3 hi_tint     = vec3(1.10, 0.88, 0.64);
		float s_w = clamp(1.0 - lum * 2.0, 0.0, 1.0);
		float h_w = smoothstep(0.45, 0.90, lum);
		vec3 graded = mix(col, col * vec3(0.86, 0.70, 1.18), 0.45);
		graded = mix(graded, shadow_tint * (0.45 + lum * 1.6), s_w * 0.40);
		graded = mix(graded, col * hi_tint, h_w * 0.42);
		float ui_protect = smoothstep(0.76, 0.94, lum);
		col = mix(graded, mix(graded, src.rgb, 0.70), ui_protect);
	} else if (scheme_id < 1.5) {
		// 1: NATURAL - Warm cozy storybook wood, antique cream, rich crimson & golden lantern light (lifts purple cast)
		vec3 warm_wood = col * vec3(1.14, 1.08, 0.82);
		vec3 nat = mix(col, warm_wood, 0.72);
		// Keep subtle contrast crisp
		nat = clamp((nat - 0.5) * 1.04 + 0.5, 0.0, 1.0);
		float ui_protect = smoothstep(0.78, 0.95, lum);
		col = mix(nat, mix(nat, src.rgb, 0.60), ui_protect);
	} else if (scheme_id < 2.5) {
		// 2: SILVER MOONLIGHT - Cool moonlit indigo shadows, gothic slate-blue midtones, pale silvery-ice highlights
		vec3 gray = vec3(lum);
		vec3 cool = mix(col, gray, 0.62) * vec3(0.66, 0.88, 1.32);
		vec3 moon_sh = vec3(0.03, 0.08, 0.22);
		vec3 moon_hi = vec3(0.86, 0.95, 1.10);
		float s_w = clamp(1.0 - lum * 1.9, 0.0, 1.0);
		float h_w = smoothstep(0.46, 0.90, lum);
		cool = mix(cool, moon_sh * (0.35 + lum * 1.8), s_w * 0.45);
		cool = mix(cool, mix(cool, moon_hi, 0.44), h_w * 0.55);
		float ui_protect = smoothstep(0.78, 0.95, lum);
		col = mix(cool, mix(cool, src.rgb * vec3(0.86, 0.95, 1.10), 0.65), ui_protect);
	} else {
		// 3: CANDLELIT ROSE - Warm vintage sepia-plum shadows, dusty rose/crimson midtones, soft antique brass candlelight
		vec3 gray = vec3(lum);
		vec3 rose = mix(col, gray, 0.26) * vec3(1.26, 0.78, 0.82);
		vec3 sepia_sh = vec3(0.20, 0.06, 0.10);
		vec3 candle_hi = vec3(1.14, 0.92, 0.74);
		float s_w = clamp(1.0 - lum * 2.0, 0.0, 1.0);
		float h_w = smoothstep(0.44, 0.90, lum);
		rose = mix(rose, sepia_sh * (0.38 + lum * 1.8), s_w * 0.42);
		rose = mix(rose, col * candle_hi, h_w * 0.48);
		float ui_protect = smoothstep(0.78, 0.95, lum);
		col = mix(rose, mix(rose, src.rgb * vec3(1.08, 0.92, 0.88), 0.65), ui_protect);
	}

	COLOR = vec4(clamp(col, 0.0, 1.0), src.a);
}
