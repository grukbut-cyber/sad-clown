extends Node

signal state_changed
signal toast_requested(msg: String)

const SAVE_PATH := "user://save.json"
const COLOR_SCHEMES := ["twilight", "natural", "moonlight", "rose"]
const COLOR_SCHEME_NAMES := {
	"twilight": "Twilight",
	"natural": "Natural",
	"moonlight": "Silver Moonlight",
	"rose": "Candlelit Rose",
}

# Bond milestone rewards (Bond Rank 2 = wearable gift, Bond Rank 3 = cart decor unlock)
const BOND_RANK_THRESHOLDS := [0, 2, 5, 9]
const BOND_WEARABLE_REWARDS := {
	"vesper": {"id": "acc_vesper_ribbon", "name": "Vesper's Velvet Ribbon"},
	"marlowe": {"id": "acc_marlowe_wick", "name": "Marlowe's Brass Wick"},
	"bram": {"id": "hat_bram_cap", "name": "Bram's Mender Cap"},
	"nell": {"id": "acc_nell_thimble", "name": "Nell's Gilded Thimble"},
	"sable": {"id": "acc_sable_tarot", "name": "Sable's Moon Amulet"},
	"pietro": {"id": "hat_pietro_beret", "name": "Pietro's Stagehand Cap"},
}
const BOND_DECOR_REWARDS := {
	"vesper": {"unlock": "bond_vesper_3", "name": "Vesper's Lace Pillows"},
	"marlowe": {"unlock": "bond_marlowe_3", "name": "Marlowe's Glow Orbs"},
	"bram": {"unlock": "bond_bram_3", "name": "Bram's Keepsake Box"},
	"nell": {"unlock": "bond_nell_3", "name": "Nell's Starlight Silk"},
	"sable": {"unlock": "bond_sable_3", "name": "Sable's Velvet Drapes"},
	"pietro": {"unlock": "bond_pietro_3", "name": "Pietro's Lantern Rug"},
}

var catalog: Dictionary = {}
var encounters: Array = []
var items_by_id: Dictionary = {}

# Persistent game state
var created_character: bool = false
var tutorial_done: bool = false
var muted: bool = false
var current_zone: String = "home_cart"
var lantern_on: bool = true
var second_cart_unlocked: bool = false
var has_crowbar: bool = false
const STARTING_TOKENS := 20
const NIGHTLY_STIPEND := 3  # v0.9 pacing: enough for a starter dye + a cozy boutique piece on Night 1
var tokens: int = STARTING_TOKENS
var color_scheme: String = "twilight"

var look: Dictionary = {
	"gender": "female",
	"build": 3,
	"height": 1,
	"ratio": 1,
	"tone": 0,
	"hair": 0,
	"hair_color": 0,
	"makeup": 0,
}

var owned_items: Array = []
var equipped: Dictionary = {
	"coat": "",
	"bottom": "bot_stripes",
	"hat": "",
	"accessory": "",
}

var decor: Dictionary = {
	"curtains": "velvet",
	"rug": "crescent",
	"cushions": "moons",
	"shelf": "bottles",
}

var decor_second: Dictionary = {
	"curtains": "bare",
	"rug": "bare",
	"cushions": "plain",
	"shelf": "empty",
}

var unlocks: Dictionary = {
	"curio_scrap": false,
	"curio_glass": false,
	"hat_crescent": false,
	"ledger_found": false,
	"bond_vesper_3": false,
	"bond_marlowe_3": false,
	"bond_bram_3": false,
	"bond_nell_3": false,
	"bond_sable_3": false,
	"bond_pietro_3": false,
}

var npc_stage: Dictionary = {
	"vesper": 1,
	"marlowe": 1,
	"bram": 1,
	"nell": 1,
	"sable": 1,
	"pietro": 1,
}

# v0.3 Troupe Journal: Bonds, Keepsakes & Mini-Game stats
var npc_bonds: Dictionary = {
	"vesper": 0,
	"marlowe": 0,
	"bram": 0,
	"nell": 0,
	"sable": 0,
	"pietro": 0,
}
var bond_rewards_claimed: Dictionary = {}
var keepsakes: Array = []
var minigame_stats: Dictionary = {
	"toss_played": 0,
	"toss_best": 0,
	"tarot_drawn": 0,
	"music_box_played": 0,
	"music_box_best": 0,
}

# v0.7 Nell's Stitch & Dye Atelier
var coat_dye: String = "original"
var owned_dyes: Array = ["original", "indigo"]


# v0.4 Night Cycle, Curio Gifts & Big Top Stage Show
var night_count: int = 1
var gifts: Dictionary = {}
var nightly_tarot_bonus_used: bool = false
var nightly_show_bonus_used: bool = false
var stage_shows_played: int = 0
var stage_ovations: int = 0

# v0.5 Starlight Gala, Companions, Gramophone, Tea Kettle & Special Weather Nights
const WEATHER_INFO := {
	"clear": {
		"name": "Clear Twilight",
		"badge": "",
		"desc": "Calm midnight air with drifting lantern stardust.",
		"bonus": "Classic twilight calm",
	},
	"starfall": {
		"name": "Starfall Night",
		"badge": "STAR",
		"desc": "Golden shooting stars streak across the circus sky!",
		"bonus": "+2 Bonus Tokens on Midway pickups & Stage Shows",
	},
	"silver_fog": {
		"name": "Silver Fog",
		"badge": "FOG",
		"desc": "Moonlit silver mist coils softly along the rails.",
		"bonus": "+1 MOON & +1 TEARS atmosphere tonight",
	},
	"lantern_festival": {
		"name": "Lantern Festival",
		"badge": "FEST",
		"desc": "Warm paper lanterns drift skyward above the tents!",
		"bonus": "+3 Bonus Tokens on Mini-games & Stage Shows",
	},
}

var gala_completed: bool = false
var gala_replays: int = 0
var active_companion: String = ""
var owned_companions: Array = []
var bgm_preference: String = "auto"
var nightly_tea_brewed: bool = false
var tea_brews_total: int = 0
var current_weather: String = "clear"

# v0.6 Starlit Station: Notice Board Favors, Brass Postbox & Two-Character Banter
const FAVOR_POOL := [
	{"id": "fav_chat", "title": "Share a Troupe Chat", "desc": "Chat or banter with any troupe regular.", "action_key": "chat", "target": 1, "tokens": 5, "npc": "vesper"},
	{"id": "fav_tea", "title": "Brew Midnight Tea", "desc": "Brew a warm pot at your Home Cart Kettle.", "action_key": "tea", "target": 1, "tokens": 5, "npc": "marlowe"},
	{"id": "fav_toss", "title": "Lantern Ring Toss", "desc": "Play a round at Pietro's Fortune Tent booth.", "action_key": "toss", "target": 1, "tokens": 6, "npc": "pietro"},
	{"id": "fav_music_box", "title": "Chime the Music Box", "desc": "Play Midnight Music Box (Midway or Gramophone).", "action_key": "music_box", "target": 1, "tokens": 6, "npc": "nell"},
	{"id": "fav_tarot", "title": "Draw Midnight Tarot", "desc": "Draw a card at Sable's velvet tarot table.", "action_key": "tarot", "target": 1, "tokens": 6, "npc": "sable"},
	{"id": "fav_show", "title": "Midnight Stage Show", "desc": "Perform an act in the Moonlit Big Top.", "action_key": "show", "target": 1, "tokens": 7, "npc": "pietro"},
	{"id": "fav_gift", "title": "Offer a Curio Gift", "desc": "Give any Curio Gift to a troupe friend.", "action_key": "gift", "target": 1, "tokens": 6, "npc": "nell"},
	{"id": "fav_pet", "title": "Pet Cart Companion", "desc": "Tap your adopted companion in your cart.", "action_key": "pet", "target": 1, "tokens": 5, "npc": "bram"},
	{"id": "fav_pickup", "title": "Midway Lantern Coin", "desc": "Pick up a glowing Moon Token on the Midway.", "action_key": "pickup", "target": 1, "tokens": 5, "npc": "bram"},
]

const POSTBOX_LETTERS := [
	{
		"id": "vesper_1", "from_id": "vesper", "from_name": "VESPER",
		"subject": "Welcome to the Platform",
		"body": "My dear friend - the Archadia coaches always creak loudest on a newcomer's first night. If the lanterns feel too bright, come sit under the station clock. I tucked a few Moon Tokens into this envelope for your pockets.",
		"tokens": 5, "gift_id": "",
	},
	{
		"id": "marlowe_1", "from_id": "marlowe", "from_name": "MARLOWE",
		"subject": "Spare Wick & Spiced Tea",
		"body": "Heard you wandering the boards past midnight. Nothing settles rail-chill like clove tea and a trimmed wick. Kept a tin aside for you - share it with someone who needs warmth tonight.",
		"tokens": 4, "gift_id": "gift_tea",
	},
	{
		"id": "bram_1", "from_id": "bram", "from_name": "BRAM",
		"subject": "Notes from the Coupling Yard",
		"body": "Oiled the third-car hinges before dusk. Found an extra brass cog sitting clean on my workbench and thought of you. Keep your boots dry on the platform steps.",
		"tokens": 4, "gift_id": "gift_gear",
	},
	{
		"id": "nell_1", "from_id": "nell", "from_name": "NELL",
		"subject": "Saved You a Velvet Spool",
		"body": "Darling, the twilight dye bath came out richer than plum wine tonight! I snipped an extra spool of crimson trim for your trunk. Stop by the boutique whenever your coat wants a fresh flourish.",
		"tokens": 4, "gift_id": "gift_ribbon",
	},
	{
		"id": "sable_1", "from_id": "sable", "from_name": "SABLE",
		"subject": "The Moon Card Turned Twice",
		"body": "The deck rarely repeats itself without good reason. Twice tonight the Velvet Moon rose beside the Train. Take this moonwax candle and trust whatever quiet pull guides your feet.",
		"tokens": 5, "gift_id": "gift_candle",
	},
	{
		"id": "pietro_1", "from_id": "pietro", "from_name": "PIETRO",
		"subject": "Save Your Bow for Midnight",
		"body": "Bravo, my star! Even walking across the station planks, you carry yourself like an encore waiting to happen. Snuck a warm fig tart from the backstage oven into your box!",
		"tokens": 5, "gift_id": "gift_tart",
	},
	{
		"id": "vesper_2", "from_id": "vesper", "from_name": "VESPER",
		"subject": "After the Rain on Platform Two",
		"body": "The silver rails shine like cello strings once the mist clears. I pressed a moonflower between two timetable pages for you. Thank you for making these old cars feel like home again.",
		"tokens": 6, "gift_id": "gift_moonflower",
	},
	{
		"id": "marlowe_2", "from_id": "marlowe", "from_name": "MARLOWE",
		"subject": "The Archadia Timetable",
		"body": "No matter which town we roll past next, the Archadia Twilight Troupe always leaves a lantern burning at the rear platform for its own. Here is a little extra coin for the road ahead.",
		"tokens": 6, "gift_id": "",
	},
]

const BANTER_SCENES := [
	{
		"id": "banter_vesper_sable",
		"title": "OMENS VS. TIMETABLES",
		"npc_a": "vesper", "name_a": "VESPER",
		"npc_b": "sable", "name_b": "SABLE",
		"lines": [
			{"who": "a", "text": "Sable, the 2:14 departure is printed in brass ink. The moon does not negotiate with railway schedules."},
			{"who": "b", "text": "And yet every time the Crescent falls upside-down, Bram spends twenty minutes coaxing the boiler."},
			{"who": "a", "text": "...Pure coincidence. Though I suppose I could pack a spare umbrella, just in case."},
		],
		"choices": [
			{"label": "Side with Vesper's timetable", "reply": "Vesper beams with tidy satisfaction while Sable chuckles behind a tarot card: \"Punctual and dramatic - our troupe's finest blend.\"", "tokens": 4},
			{"label": "Trust Sable's moon omens", "reply": "Sable inclines her velvet hat in triumph, and Vesper sighs fondly: \"Fine, fine - we depart whenever the stars finish their tea.\"", "tokens": 4},
		],
	},
	{
		"id": "banter_marlowe_pietro",
		"title": "BACKSTAGE SPOTLIGHT STORIES",
		"npc_a": "marlowe", "name_a": "MARLOWE",
		"npc_b": "pietro", "name_b": "PIETRO",
		"lines": [
			{"who": "b", "text": "Remember Oakhaven, Marlowe? The main lantern flickered out right before my juggling finale!"},
			{"who": "a", "text": "I remember sprinting up the catwalk with two pocket candles and singeing my favorite cuff for your encore."},
			{"who": "b", "text": "Haha! Best dramatic lighting the Big Top ever had - the front row wept!"},
		],
		"choices": [
			{"label": "Toast their backstage teamwork", "reply": "Pietro sweeps a grand bow and Marlowe lifts his lantern high: \"To the quiet hands behind every bright curtain!\"", "tokens": 4},
			{"label": "Ask to join the next encore", "reply": "Both regulars light up at once. \"Deal!\" booms Pietro. \"Marlowe handles the glow, and you steal the whole ring!\"", "tokens": 4},
		],
	},
	{
		"id": "banter_bram_nell",
		"title": "IRON RIVETS VS. VELVET PIPING",
		"npc_a": "bram", "name_a": "BRAM",
		"npc_b": "nell", "name_b": "NELL",
		"lines": [
			{"who": "a", "text": "Nell, if you stitch one more velvet tassel onto my wrench rack, I won't find a spanner before Tuesday."},
			{"who": "b", "text": "Bram, darling, even solid iron deserves a little burgundy piping. It lifts the spirit of the whole car!"},
			{"who": "a", "text": "...Well. The brass trim on the toolbox does catch the lantern light nicely. Don't tell anyone I said that."},
		],
		"choices": [
			{"label": "Praise Bram's sturdy craftsmanship", "reply": "Bram hides a proud grin while Nell winks: \"Sturdy bones, velvet soul - that's the Archadia way.\"", "tokens": 4},
			{"label": "Champion Nell's velvet tassels", "reply": "Nell laughs brightly and Bram grumbles with a warm smile: \"Alright, alright - two tassels on the crowbar, no more.\"", "tokens": 4},
		],
	},
	{
		"id": "banter_vesper_marlowe",
		"title": "LATE-NIGHT PLATFORM TEA",
		"npc_a": "vesper", "name_a": "VESPER",
		"npc_b": "marlowe", "name_b": "MARLOWE",
		"lines": [
			{"who": "a", "text": "Two lumps of amber sugar, Marlowe. Anything less and the midnight mist wins the argument."},
			{"who": "b", "text": "Already steeped with clove and orange peel, Vesper. You always sound half a sonnet away from a nap."},
			{"who": "a", "text": "A tragic clown never naps, darling. We merely rehearse stillness beneath the stars."},
		],
		"choices": [
			{"label": "Pull up a crate for a cup", "reply": "Marlowe pours a steaming mug while Vesper makes room on the bench: \"The best conversations happen after the last bell.\"", "tokens": 4},
			{"label": "Compliment the spiced aroma", "reply": "Marlowe smiles softly and Vesper raises her teacup: \"To warm mugs and long twilight rails!\"", "tokens": 4},
		],
	},
	{
		"id": "banter_nell_sable",
		"title": "MIDNIGHT DYES & TAROT SUITS",
		"npc_a": "nell", "name_a": "NELL",
		"npc_b": "sable", "name_b": "SABLE",
		"lines": [
			{"who": "a", "text": "Sable, hold up the Lantern suit! I'm trying to match this twilight silk to your gilded ink."},
			{"who": "b", "text": "A touch deeper in the shadow, Nell - like plum velvet right after a summer storm."},
			{"who": "a", "text": "Ooh, you have the sharpest eye in the troupe. Wait till you see the lining I cut for next week's coat."},
		],
		"choices": [
			{"label": "Suggest a glint of silver thread", "reply": "Both artists gasp in delight. \"Silver stitch along the cuff!\" cries Nell, while Sable nods: \"Pure starlight.\"", "tokens": 4},
			{"label": "Admire the plum-velvet swatch", "reply": "Nell drapes the silk proudly and Sable draws a matching card: \"A color worthy of the Archadia stage.\"", "tokens": 4},
		],
	},
	{
		"id": "banter_bram_pietro",
		"title": "CHECKING THE BIG TOP ROPES",
		"npc_a": "bram", "name_a": "BRAM",
		"npc_b": "pietro", "name_b": "PIETRO",
		"lines": [
			{"who": "a", "text": "Double-knotted the leeward guy-line, Pietro. Not even a canyon gust will rattle the canopy tonight."},
			{"who": "b", "text": "Music to an old stagehand's ears! Though I do miss the thrill of a dramatic canvas billow."},
			{"who": "a", "text": "You handle the dramatics under the spotlight. I'll keep the roof over your applause."},
		],
		"choices": [
			{"label": "Offer to test the knot tension", "reply": "Bram nods approvingly at your grip and Pietro applauds: \"A true troupe regular - hands ready for work and bows!\"", "tokens": 4},
			{"label": "Cheer for tonight's Big Top show", "reply": "Pietro strikes a gallant pose while Bram chuckles warmly: \"With you in the ring, tonight's crowd won't forget us.\"", "tokens": 4},
		],
	},
]

var nightly_favors: Array = []
var favors_completed_total: int = 0
var favors_seeded_night: int = 0
var postbox_mail: Array = []
var last_mail_night: int = 0
var banter_done_night: int = 0
var banters_seen: Array = []

var flags: Dictionary = {}
var pickups_taken: Dictionary = {}
var bonus_stats: Dictionary = {"moon": 0, "tears": 0, "cozy": 0, "bold": 0}


func _ready() -> void:
	_load_data()
	_init_starter_wardrobe()
	load_game()
	ensure_nightly_favors()
	ensure_nightly_mail()


func _load_data() -> void:
	var cf := FileAccess.open("res://data/catalog.json", FileAccess.READ)
	if cf:
		var parsed = JSON.parse_string(cf.get_as_text())
		if typeof(parsed) == TYPE_DICTIONARY:
			catalog = parsed
			for item in catalog.get("items", []):
				items_by_id[item["id"]] = item
	var ef := FileAccess.open("res://data/encounters.json", FileAccess.READ)
	if ef:
		var ep = JSON.parse_string(ef.get_as_text())
		if typeof(ep) == TYPE_ARRAY:
			encounters = ep


func _init_starter_wardrobe() -> void:
	owned_items.clear()
	for item in catalog.get("items", []):
		if item.get("starter", false):
			owned_items.append(item["id"])


func get_stats() -> Dictionary:
	var s := {
		"moon": 1 + int(bonus_stats.get("moon", 0)),
		"tears": 1 + int(bonus_stats.get("tears", 0)),
		"cozy": 1 + int(bonus_stats.get("cozy", 0)),
		"bold": 1 + int(bonus_stats.get("bold", 0)),
	}
	for slot in equipped.keys():
		var iid: String = str(equipped[slot])
		if iid != "" and items_by_id.has(iid):
			var st: Dictionary = items_by_id[iid].get("stats", {})
			for k in st.keys():
				s[k] = int(s.get(k, 0)) + int(st[k])
	if current_weather == "silver_fog":
		s["moon"] = int(s["moon"]) + 1
		s["tears"] = int(s["tears"]) + 1
	return s



var dialogue_mood: String = ""

const DEMEANOR_LABELS := {
	"wistful": "WISTFUL & TENDER",
	"cozy": "COZY & WARM",
	"dreamy": "DREAMY & MYSTERIOUS",
	"bold": "BOLD & CONFIDENT",
	"joyful": "JOYFUL & RADIANT",
	"tearful": "TEARFUL & POETIC",
	"surprised": "WIDE-EYED & CURIOUS",
	"fierce": "FIERCE & DRAMATIC",
}


func get_demeanor() -> String:
	if dialogue_mood != "":
		return dialogue_mood
	var st := get_stats()
	var m := int(st.get("moon", 1))
	var t := int(st.get("tears", 1))
	var c := int(st.get("cozy", 1))
	var b := int(st.get("bold", 1))
	if m == t and t == c and c == b:
		return "wistful"
	var best_key := "tears"
	var best_val := t
	if c > best_val:
		best_val = c
		best_key = "cozy"
	if m > best_val:
		best_val = m
		best_key = "moon"
	if b > best_val:
		best_val = b
		best_key = "bold"
	match best_key:
		"cozy":
			return "joyful" if best_val >= 6 else "cozy"
		"moon":
			return "dreamy"
		"bold":
			return "fierce" if best_val >= 6 else "bold"
		_:
			return "tearful" if best_val >= 5 else "wistful"


func get_demeanor_label() -> String:
	return str(DEMEANOR_LABELS.get(get_demeanor(), "WISTFUL & TENDER"))


func set_look_field(key: String, val) -> void:
	look[key] = val
	save_game()
	state_changed.emit()


func equip_item(iid: String) -> void:
	if iid == "" or not items_by_id.has(iid):
		return
	var slot: String = items_by_id[iid]["slot"]
	if equipped.get(slot, "") == iid and (slot == "coat" or slot == "hat" or slot == "accessory"):
		equipped[slot] = ""
	else:
		equipped[slot] = iid
	save_game()
	state_changed.emit()


func buy_item(iid: String) -> bool:
	if not items_by_id.has(iid):
		return false
	if owned_items.has(iid):
		equip_item(iid)
		return true
	var item: Dictionary = items_by_id[iid]
	var price: int = int(item.get("price", 0))
	if tokens < price:
		toast_requested.emit("Need %d Moon Tokens!" % price)
		return false
	tokens -= price
	owned_items.append(iid)
	equip_item(iid)
	toast_requested.emit("Bought & equipped %s!" % item["name"])
	save_game()
	state_changed.emit()
	return true


func grant_special_item(iid: String) -> void:
	if not owned_items.has(iid):
		owned_items.append(iid)
	equip_item(iid)
	save_game()
	state_changed.emit()


func is_decor_unlocked(opt: Dictionary) -> bool:
	var req: String = str(opt.get("unlock", "start"))
	if req == "start":
		return true
	return bool(unlocks.get(req, false))


func get_decor_for_zone(zone_id: String) -> Dictionary:
	if zone_id == "second_cart":
		return decor_second
	return decor


func set_decor(slot: String, decor_id: String, zone_id: String = "") -> void:
	var zid := zone_id if zone_id != "" else current_zone
	if zid == "second_cart":
		decor_second[slot] = decor_id
	else:
		decor[slot] = decor_id
	save_game()
	state_changed.emit()


# --- v0.3 Bonds & Keepsakes ---

func get_bond_points(npc_id: String) -> int:
	return int(npc_bonds.get(npc_id, 0))


func get_bond_rank(npc_id: String) -> int:
	var pts := get_bond_points(npc_id)
	var rank := 0
	for i in range(1, BOND_RANK_THRESHOLDS.size()):
		if pts >= BOND_RANK_THRESHOLDS[i]:
			rank = i
	return rank


func get_bond_progress_to_next(npc_id: String) -> Dictionary:
	var pts := get_bond_points(npc_id)
	var rank := get_bond_rank(npc_id)
	if rank >= 3:
		return {"rank": 3, "cur": pts, "need": BOND_RANK_THRESHOLDS[3], "frac": 1.0}
	var lo: int = BOND_RANK_THRESHOLDS[rank]
	var hi: int = BOND_RANK_THRESHOLDS[rank + 1]
	var frac := clampf(float(pts - lo) / float(maxi(1, hi - lo)), 0.0, 1.0)
	return {"rank": rank, "cur": pts, "need": hi, "frac": frac}


func add_bond(npc_id: String, amount: int = 1) -> String:
	if npc_id == "" or not npc_bonds.has(npc_id):
		return ""
	var prev_rank := get_bond_rank(npc_id)
	npc_bonds[npc_id] = mini(12, int(npc_bonds.get(npc_id, 0)) + maxi(1, amount))
	var new_rank := get_bond_rank(npc_id)
	var unlock_msg := ""

	# Bond 2 milestone: unique wearable gift + late-night bond beat unlocked
	if new_rank >= 2 and not bool(bond_rewards_claimed.get(npc_id + "_2", false)):
		bond_rewards_claimed[npc_id + "_2"] = true
		if BOND_WEARABLE_REWARDS.has(npc_id):
			var wr: Dictionary = BOND_WEARABLE_REWARDS[npc_id]
			var wid: String = str(wr["id"])
			if not owned_items.has(wid):
				owned_items.append(wid)
			unlock_msg = "Bond 2 Gift! Added %s to Wardrobe." % str(wr["name"])
			toast_requested.emit(unlock_msg)

	# Bond 3 milestone: unique cart decor overlay unlocked
	if new_rank >= 3 and not bool(bond_rewards_claimed.get(npc_id + "_3", false)):
		bond_rewards_claimed[npc_id + "_3"] = true
		if BOND_DECOR_REWARDS.has(npc_id):
			var dr: Dictionary = BOND_DECOR_REWARDS[npc_id]
			unlocks[str(dr["unlock"])] = true
			unlock_msg = "Bond 3 Gift! Unlocked %s in Decor." % str(dr["name"])
			toast_requested.emit(unlock_msg)
	elif new_rank > prev_rank and unlock_msg == "":
		toast_requested.emit("%s Bond reached Rank %d!" % [npc_id.capitalize(), new_rank])

	save_game()
	state_changed.emit()
	return unlock_msg


func grant_keepsake(ks_id: String) -> bool:
	if ks_id == "" or keepsakes.has(ks_id):
		return false
	keepsakes.append(ks_id)
	var ks_name := ks_id
	for k in catalog.get("keepsakes", []):
		if str(k.get("id", "")) == ks_id:
			ks_name = str(k.get("name", ks_id))
			break
	toast_requested.emit("Journal Keepsake: %s!" % ks_name)
	save_game()
	state_changed.emit()
	return true


func get_npc_encounter(npc_id: String) -> Dictionary:
	# If Bond >= 2 and special late-night bond beat hasn't been seen yet, offer it once!
	if get_bond_rank(npc_id) >= 2 and not bool(bond_rewards_claimed.get(npc_id + "_beat_seen", false)):
		for enc in encounters:
			if str(enc.get("kind", "")) == "bond" and str(enc.get("npc_id", "")) == npc_id:
				return enc
	var stg := clampi(int(npc_stage.get(npc_id, 1)), 1, 3)
	var fallback: Dictionary = {}
	for enc in encounters:
		if str(enc.get("kind", "")) == "npc" and str(enc.get("npc_id", "")) == npc_id:
			if fallback.is_empty():
				fallback = enc
			if int(enc.get("stage", 1)) == stg:
				return enc
	return fallback


func advance_npc_stage(npc_id: String) -> void:
	var cur := int(npc_stage.get(npc_id, 1))
	if cur < 3:
		npc_stage[npc_id] = cur + 1
		save_game()
		state_changed.emit()


func get_random_midway_encounters() -> Array:
	var out: Array = []
	for enc in encounters:
		if str(enc.get("kind", "")) == "random":
			out.append(enc)
	return out


func try_unlock_second_cart() -> Dictionary:
	if second_cart_unlocked:
		return {"ok": true, "msg": "Entering the second train cart..."}
	var stats := get_stats()
	if has_crowbar:
		second_cart_unlocked = true
		save_game()
		state_changed.emit()
		return {"ok": true, "msg": "You pry the planks away with the Rusty Crowbar!"}
	if int(stats.get("bold", 0)) >= 4:
		second_cart_unlocked = true
		save_game()
		state_changed.emit()
		return {"ok": true, "msg": "With BOLD 4+, you wrench the jammed door open!"}
	return {"ok": false, "msg": "Blocked! Find the Rusty Crowbar in Lantern Midway (or reach BOLD 4)."}


func add_tokens(amount: int) -> void:
	tokens += amount
	save_game()
	state_changed.emit()


func add_stat_bonuses(bonuses: Dictionary) -> void:
	for k in bonuses.keys():
		bonus_stats[k] = int(bonus_stats.get(k, 0)) + int(bonuses[k])
	save_game()
	state_changed.emit()


func set_muted(val: bool) -> void:
	muted = val
	save_game()
	state_changed.emit()


func set_tutorial_done(val: bool) -> void:
	tutorial_done = val
	save_game()
	state_changed.emit()



# --- v0.4 Curio Gifts, Night Cycle & Reset ---

func get_gift_def(gift_id: String) -> Dictionary:
	for g in catalog.get("gifts", []):
		if str(g.get("id", "")) == gift_id:
			return g
	return {}


func get_gift_count(gift_id: String) -> int:
	return int(gifts.get(gift_id, 0))


func get_total_gifts() -> int:
	var total := 0
	for k in gifts.keys():
		total += maxi(0, int(gifts[k]))
	return total


func buy_gift(gift_id: String) -> bool:
	var g := get_gift_def(gift_id)
	if g.is_empty():
		return false
	var price := int(g.get("price", 5))
	if tokens < price:
		toast_requested.emit("Need %d Moon Tokens!" % price)
		return false
	tokens -= price
	gifts[gift_id] = int(gifts.get(gift_id, 0)) + 1
	toast_requested.emit("Bought %s! Give it to a troupe friend." % str(g["name"]))
	save_game()
	state_changed.emit()
	return true


func give_gift(npc_id: String, gift_id: String) -> Dictionary:
	var g := get_gift_def(gift_id)
	if g.is_empty() or get_gift_count(gift_id) <= 0:
		return {"ok": false}
	gifts[gift_id] = maxi(0, int(gifts.get(gift_id, 0)) - 1)
	if int(gifts[gift_id]) <= 0:
		gifts.erase(gift_id)
	var is_fav := (str(g.get("fav_npc", "")) == npc_id)
	var xp := 2 if is_fav else 1
	var bond_msg := add_bond(npc_id, xp)
	var reaction := str(g.get("fav_line", "")) if is_fav else (
		"%s accepts the %s with a warm smile. \"That's genuinely kind of you - thank you for thinking of me tonight.\"" % [npc_id.capitalize(), str(g["name"])]
	)
	record_favor_action("gift")
	save_game()
	state_changed.emit()
	return {
		"ok": true,
		"is_fav": is_fav,
		"xp": xp,
		"reaction": reaction,
		"bond_msg": bond_msg,
		"gift_name": str(g["name"]),
	}


func rest_until_next_night() -> int:
	night_count += 1
	nightly_tarot_bonus_used = false
	nightly_show_bonus_used = false
	nightly_tea_brewed = false
	# Smart weather rotation so Night 2+ frequently showcases special twilight moods
	var weather_cycle := ["clear", "starfall", "lantern_festival", "silver_fog"]
	if night_count == 2:
		current_weather = "starfall"
	elif night_count == 3:
		current_weather = "lantern_festival"
	elif night_count == 4:
		current_weather = "silver_fog"
	else:
		var idx := (night_count + int(randi() % 3)) % weather_cycle.size()
		var next_w: String = weather_cycle[idx]
		if next_w == current_weather:
			next_w = weather_cycle[(idx + 1) % weather_cycle.size()]
		current_weather = next_w
	# Gently refresh Midway loose Moon Token pickups each new night so exploration stays rewarding
	for k in ["mid_tk_1", "mid_tk_2", "mid_tk_3"]:
		pickups_taken.erase(k)
	# v0.9: small nightly Troupe stipend so no night can ever dead-end at 0 tokens
	tokens += NIGHTLY_STIPEND
	ensure_nightly_favors()
	ensure_nightly_mail()
	save_game()
	state_changed.emit()
	return night_count


# --- v0.5 Starlight Gala, Companions, Gramophone, Tea & Special Weather ---

func get_weather_info(w: String = "") -> Dictionary:
	var key := w if w != "" else current_weather
	return WEATHER_INFO.get(key, WEATHER_INFO["clear"])


func get_total_bond_xp() -> int:
	var total := 0
	for k in npc_bonds.keys():
		total += int(npc_bonds[k])
	return total


func is_starlight_gala_unlocked() -> bool:
	return gala_completed or night_count >= 3 or get_total_bond_xp() >= 6 or keepsakes.size() >= 4


func get_gala_progress_text() -> String:
	if is_starlight_gala_unlocked():
		return "Unlocked in the Moonlit Big Top!" if not gala_completed else "Celebrated! Replayable anytime in the Moonlit Big Top."
	return "Unlock by reaching Night 3 (%d/3), 6 Troupe Bond XP (%d/6), or 4 Keepsakes (%d/4)." % [
		min(night_count, 3), min(get_total_bond_xp(), 6), min(keepsakes.size(), 4)
	]


func complete_starlight_gala() -> Dictionary:
	var first_time := not gala_completed
	if first_time:
		gala_completed = true
		if not owned_items.has("coat_starlight_gala"):
			owned_items.append("coat_starlight_gala")
		if not owned_items.has("hat_starlight_crown"):
			owned_items.append("hat_starlight_crown")
		equipped["coat"] = "coat_starlight_gala"
		equipped["hat"] = "hat_starlight_crown"
		grant_keepsake("ks_archadia_seal")
		save_game()
		state_changed.emit()
		return {"first_time": true, "tokens": 0}
	else:
		gala_replays += 1
		tokens += 5
		save_game()
		state_changed.emit()
		return {"first_time": false, "tokens": 5}


func get_companion_def(comp_id: String) -> Dictionary:
	for c in catalog.get("companions", []):
		if str(c.get("id", "")) == comp_id:
			return c
	return {}


func adopt_or_select_companion(comp_id: String) -> bool:
	var cdef := get_companion_def(comp_id)
	if cdef.is_empty():
		return false
	if not owned_companions.has(comp_id):
		var price := int(cdef.get("price", 0))
		if tokens < price:
			toast_requested.emit("Need %d Moon Tokens to adopt %s!" % [price, str(cdef["name"])])
			return false
		tokens -= price
		owned_companions.append(comp_id)
		active_companion = comp_id
		toast_requested.emit("Adopted %s! Tap your new friend anytime." % str(cdef["name"]))
	else:
		active_companion = comp_id
		toast_requested.emit("%s now walks with you everywhere!" % str(cdef["name"]))
	save_game()
	state_changed.emit()
	return true


func set_bgm_preference(pref: String) -> void:
	if not ["auto", "home", "tent", "nocturne"].has(pref):
		return
	bgm_preference = pref
	save_game()
	state_changed.emit()


func brew_midnight_tea() -> Dictionary:
	if nightly_tea_brewed:
		return {"ok": false, "msg": "You already brewed spiced twilight tea tonight. Rest to brew a fresh pot!"}
	nightly_tea_brewed = true
	tea_brews_total += 1
	var gained_cozy := false
	if tea_brews_total == 1:
		bonus_stats["cozy"] = int(bonus_stats.get("cozy", 0)) + 1
		gained_cozy = true
	tokens += 4
	record_favor_action("tea")
	save_game()
	state_changed.emit()
	var msg := "Brewed Spiced Twilight Tea! +1 COZY & +4 Moon Tokens!" if gained_cozy else "Brewed Spiced Twilight Tea! Warm steam rises (+4 Moon Tokens)."
	return {"ok": true, "gained_cozy": gained_cozy, "tokens": 4, "msg": msg}



# --- v0.6 Starlit Station: Notice Board Favors, Brass Postbox & Two-Character Banter ---

func ensure_nightly_favors() -> void:
	if not nightly_favors.is_empty() and favors_seeded_night == night_count:
		return
	nightly_favors.clear()
	favors_seeded_night = night_count
	var picks: Array = []
	if night_count == 1:
		picks = [0, 1, 2]
	else:
		var start_idx := ((night_count - 1) * 3) % FAVOR_POOL.size()
		for i in range(3):
			picks.append((start_idx + i) % FAVOR_POOL.size())
	for pi in picks:
		var tpl: Dictionary = FAVOR_POOL[pi]
		nightly_favors.append({
			"id": str(tpl["id"]),
			"title": str(tpl["title"]),
			"desc": str(tpl["desc"]),
			"action_key": str(tpl["action_key"]),
			"target": int(tpl["target"]),
			"progress": 0,
			"tokens": int(tpl["tokens"]),
			"npc": str(tpl["npc"]),
			"claimed": false,
		})


func record_favor_action(action_key: String, amount: int = 1) -> void:
	ensure_nightly_favors()
	var changed := false
	for i in range(nightly_favors.size()):
		var f: Dictionary = nightly_favors[i]
		if bool(f.get("claimed", false)):
			continue
		if str(f.get("action_key", "")) != action_key:
			continue
		var tgt := int(f.get("target", 1))
		var cur := int(f.get("progress", 0))
		if cur < tgt:
			f["progress"] = mini(tgt, cur + amount)
			nightly_favors[i] = f
			changed = true
			if int(f["progress"]) >= tgt:
				toast_requested.emit("Notice Board favor ready: %s!" % str(f["title"]))
	if changed:
		save_game()
		state_changed.emit()


func get_claimable_favor_count() -> int:
	ensure_nightly_favors()
	var c := 0
	for f in nightly_favors:
		if not bool(f.get("claimed", false)) and int(f.get("progress", 0)) >= int(f.get("target", 1)):
			c += 1
	return c


func claim_favor(idx: int) -> Dictionary:
	ensure_nightly_favors()
	if idx < 0 or idx >= nightly_favors.size():
		return {"ok": false}
	var f: Dictionary = nightly_favors[idx]
	if bool(f.get("claimed", false)) or int(f.get("progress", 0)) < int(f.get("target", 1)):
		return {"ok": false}
	f["claimed"] = true
	nightly_favors[idx] = f
	var rew_tok := int(f.get("tokens", 4))
	var npc_id := str(f.get("npc", "vesper"))
	tokens += rew_tok
	favors_completed_total += 1
	var bond_msg := add_bond(npc_id, 1)
	var unlocked_ks := false
	if favors_completed_total >= 3 and not keepsakes.has("ks_rail_ticket"):
		grant_keepsake("ks_rail_ticket")
		unlocked_ks = true
	save_game()
	state_changed.emit()
	return {
		"ok": true,
		"tokens": rew_tok,
		"npc": npc_id,
		"bond_msg": bond_msg,
		"unlocked_ks": unlocked_ks,
		"title": str(f.get("title", "Favor")),
	}


func ensure_nightly_mail() -> void:
	if last_mail_night >= night_count and not postbox_mail.is_empty():
		return
	var start_n := maxi(1, last_mail_night + 1)
	for n in range(start_n, night_count + 1):
		var tpl: Dictionary = POSTBOX_LETTERS[(n - 1) % POSTBOX_LETTERS.size()]
		var mid := "n%d_%s" % [n, str(tpl["id"])]
		var exists := false
		for m in postbox_mail:
			if str(m.get("id", "")) == mid:
				exists = true
				break
		if not exists:
			postbox_mail.insert(0, {
				"id": mid,
				"night": n,
				"from_id": str(tpl["from_id"]),
				"from_name": str(tpl["from_name"]),
				"subject": str(tpl["subject"]),
				"body": str(tpl["body"]),
				"tokens": int(tpl["tokens"]),
				"gift_id": str(tpl["gift_id"]),
				"read": false,
				"claimed": false,
			})
	last_mail_night = night_count


func get_unread_mail_count() -> int:
	ensure_nightly_mail()
	var c := 0
	for m in postbox_mail:
		if not bool(m.get("claimed", false)):
			c += 1
	return c


func mark_mail_read(mail_idx: int) -> void:
	if mail_idx < 0 or mail_idx >= postbox_mail.size():
		return
	if not bool(postbox_mail[mail_idx].get("read", false)):
		postbox_mail[mail_idx]["read"] = true
		flags["mail_read"] = true
		save_game()
		state_changed.emit()


func claim_mail_enclosure(mail_idx: int) -> Dictionary:
	ensure_nightly_mail()
	if mail_idx < 0 or mail_idx >= postbox_mail.size():
		return {"ok": false}
	var m: Dictionary = postbox_mail[mail_idx]
	if bool(m.get("claimed", false)):
		return {"ok": false}
	m["read"] = true
	m["claimed"] = true
	postbox_mail[mail_idx] = m
	var tok := int(m.get("tokens", 0))
	var gid := str(m.get("gift_id", ""))
	if tok > 0:
		tokens += tok
	var gift_name := ""
	if gid != "":
		gifts[gid] = int(gifts.get(gid, 0)) + 1
		var gdef := get_gift_def(gid)
		gift_name = str(gdef.get("name", gid))
	save_game()
	state_changed.emit()
	return {"ok": true, "tokens": tok, "gift_id": gid, "gift_name": gift_name}


func get_tonight_banter() -> Dictionary:
	return BANTER_SCENES[(night_count - 1) % BANTER_SCENES.size()]


func is_tonight_banter_done() -> bool:
	return banter_done_night == night_count


func complete_banter(banter_id: String, npc_a: String, npc_b: String, reward_tokens: int = 4) -> Dictionary:
	banter_done_night = night_count
	if not banters_seen.has(banter_id):
		banters_seen.append(banter_id)
	tokens += reward_tokens
	var msg_a := add_bond(npc_a, 1)
	var msg_b := add_bond(npc_b, 1)
	record_favor_action("chat")
	save_game()
	state_changed.emit()
	return {"ok": true, "tokens": reward_tokens, "msg_a": msg_a, "msg_b": msg_b}



# --- v0.7 Nell's Stitch & Dye Atelier & Midnight Music Box ---

func get_dye_def(dye_id: String) -> Dictionary:
	for d in catalog.get("dyes", []):
		if str(d.get("id", "")) == dye_id:
			return d
	return {}


func is_dye_owned(dye_id: String) -> bool:
	return owned_dyes.has(dye_id)


func buy_or_apply_dye(dye_id: String) -> Dictionary:
	var ddef := get_dye_def(dye_id)
	if ddef.is_empty():
		return {"ok": false}
	var dname: String = str(ddef.get("name", dye_id))
	var bought := false
	if not owned_dyes.has(dye_id):
		var price := int(ddef.get("price", 0))
		if tokens < price:
			toast_requested.emit("Need %d Moon Tokens for %s!" % [price, dname])
			return {"ok": false, "bought": false}
		tokens -= price
		owned_dyes.append(dye_id)
		bought = true
	coat_dye = dye_id
	if dye_id != "original":
		flags["dyed_outfit"] = true
	toast_requested.emit(("Unlocked & dyed coat: %s!" if bought else "Dyed coat: %s!") % dname)
	save_game()
	state_changed.emit()
	return {"ok": true, "bought": bought, "name": dname}


func record_music_box_result(rounds_cleared: int) -> Dictionary:
	minigame_stats["music_box_played"] = int(minigame_stats.get("music_box_played", 0)) + 1
	if rounds_cleared > int(minigame_stats.get("music_box_best", 0)):
		minigame_stats["music_box_best"] = rounds_cleared
	var rew_tokens := 0
	if rounds_cleared >= 3:
		rew_tokens = 12
	elif rounds_cleared == 2:
		rew_tokens = 7
	elif rounds_cleared == 1:
		rew_tokens = 4
	# Weather bonus during Lantern Festival
	if current_weather == "lantern_festival" and rew_tokens > 0:
		rew_tokens += 3
	if rew_tokens > 0:
		tokens += rew_tokens
	var unlocked_ks := false
	var bond_msg := ""
	if rounds_cleared >= 3:
		var b1 := add_bond("bram", 1)
		var b2 := add_bond("nell", 1)
		bond_msg = b1 if b1 != "" else b2
		if not keepsakes.has("ks_chime_key"):
			grant_keepsake("ks_chime_key")
			unlocked_ks = true
	record_favor_action("music_box")
	save_game()
	state_changed.emit()
	return {
		"rounds": rounds_cleared,
		"tokens": rew_tokens,
		"unlocked_ks": unlocked_ks,
		"bond_msg": bond_msg,
	}


func reset_for_new_game() -> void:
	created_character = false
	tutorial_done = false
	current_zone = "home_cart"
	lantern_on = true
	second_cart_unlocked = false
	has_crowbar = false
	tokens = STARTING_TOKENS
	night_count = 1
	gifts.clear()
	nightly_tarot_bonus_used = false
	nightly_show_bonus_used = false
	stage_shows_played = 0
	stage_ovations = 0
	gala_completed = false
	gala_replays = 0
	active_companion = ""
	owned_companions.clear()
	bgm_preference = "auto"
	nightly_tea_brewed = false
	tea_brews_total = 0
	current_weather = "clear"
	look = {
		"gender": "female",
		"build": 1,
		"height": 1,
		"ratio": 1,
		"tone": 0,
		"hair": 0,
		"hair_color": 2,
		"makeup": 0,
	}
	_init_starter_wardrobe()
	equipped = {
		"coat": "coat_patchwork",
		"bottom": "bot_stripes",
		"hat": "",
		"accessory": "acc_ruff",
	}
	decor = {
		"curtains": "velvet",
		"rug": "crescent",
		"cushions": "moons",
		"shelf": "bottles",
	}
	decor_second = {
		"curtains": "bare",
		"rug": "bare",
		"cushions": "plain",
		"shelf": "empty",
	}
	for k in unlocks.keys():
		unlocks[k] = false
	for k in npc_stage.keys():
		npc_stage[k] = 1
	for k in npc_bonds.keys():
		npc_bonds[k] = 0
	bond_rewards_claimed.clear()
	keepsakes.clear()
	minigame_stats = {"toss_played": 0, "toss_best": 0, "tarot_drawn": 0, "music_box_played": 0, "music_box_best": 0}
	coat_dye = "original"
	owned_dyes = ["original", "indigo"]
	flags.clear()
	pickups_taken.clear()
	bonus_stats = {"moon": 0, "tears": 0, "cozy": 0, "bold": 0}
	nightly_favors.clear()
	favors_completed_total = 0
	favors_seeded_night = 0
	postbox_mail.clear()
	last_mail_night = 0
	banter_done_night = 0
	banters_seen.clear()
	stamps_announced.clear()
	scrapbook_reward_claimed = false
	chronicler_badge_claimed = false
	ensure_nightly_favors()
	ensure_nightly_mail()
	save_game()
	state_changed.emit()


func get_save_payload() -> Dictionary:
	return {
		"created_character": created_character,
		"tutorial_done": tutorial_done,
		"muted": muted,
		"current_zone": current_zone,
		"lantern_on": lantern_on,
		"second_cart_unlocked": second_cart_unlocked,
		"has_crowbar": has_crowbar,
		"tokens": tokens,
		"color_scheme": color_scheme,
		"look": look,
		"owned_items": owned_items,
		"equipped": equipped,
		"decor": decor,
		"decor_second": decor_second,
		"unlocks": unlocks,
		"npc_stage": npc_stage,
		"npc_bonds": npc_bonds,
		"bond_rewards_claimed": bond_rewards_claimed,
		"keepsakes": keepsakes,
		"minigame_stats": minigame_stats,
		"flags": flags,
		"pickups_taken": pickups_taken,
		"bonus_stats": bonus_stats,
		"night_count": night_count,
		"gifts": gifts,
		"nightly_tarot_bonus_used": nightly_tarot_bonus_used,
		"nightly_show_bonus_used": nightly_show_bonus_used,
		"stage_shows_played": stage_shows_played,
		"stage_ovations": stage_ovations,
		"gala_completed": gala_completed,
		"gala_replays": gala_replays,
		"active_companion": active_companion,
		"owned_companions": owned_companions,
		"bgm_preference": bgm_preference,
		"nightly_tea_brewed": nightly_tea_brewed,
		"tea_brews_total": tea_brews_total,
		"current_weather": current_weather,
		"nightly_favors": nightly_favors,
		"favors_completed_total": favors_completed_total,
		"favors_seeded_night": favors_seeded_night,
		"postbox_mail": postbox_mail,
		"last_mail_night": last_mail_night,
		"banter_done_night": banter_done_night,
		"banters_seen": banters_seen,
		"coat_dye": coat_dye,
		"owned_dyes": owned_dyes,
		"stamps_announced": stamps_announced,
		"scrapbook_reward_claimed": scrapbook_reward_claimed,
		"chronicler_badge_claimed": chronicler_badge_claimed,
	}


func save_game() -> void:
	var payload := get_save_payload()
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(payload))


func load_game() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if not f:
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		return
	apply_save_payload(parsed)


func apply_save_payload(parsed: Dictionary) -> void:
	created_character = bool(parsed.get("created_character", false))
	tutorial_done = bool(parsed.get("tutorial_done", false))
	muted = bool(parsed.get("muted", false))
	current_zone = str(parsed.get("current_zone", "home_cart"))
	lantern_on = bool(parsed.get("lantern_on", true))
	second_cart_unlocked = bool(parsed.get("second_cart_unlocked", false))
	has_crowbar = bool(parsed.get("has_crowbar", false))
	tokens = int(parsed.get("tokens", STARTING_TOKENS))
	var cs := str(parsed.get("color_scheme", "twilight"))
	color_scheme = cs if COLOR_SCHEMES.has(cs) else "twilight"
	if typeof(parsed.get("look")) == TYPE_DICTIONARY:
		for k in parsed["look"].keys():
			look[k] = parsed["look"][k]
	if typeof(parsed.get("owned_items")) == TYPE_ARRAY:
		for iid in parsed["owned_items"]:
			if not owned_items.has(iid):
				owned_items.append(iid)
	if typeof(parsed.get("equipped")) == TYPE_DICTIONARY:
		for k in parsed["equipped"].keys():
			equipped[k] = parsed["equipped"][k]
	if typeof(parsed.get("decor")) == TYPE_DICTIONARY:
		for k in parsed["decor"].keys():
			decor[k] = parsed["decor"][k]
	if typeof(parsed.get("decor_second")) == TYPE_DICTIONARY:
		for k in parsed["decor_second"].keys():
			decor_second[k] = parsed["decor_second"][k]
	if typeof(parsed.get("unlocks")) == TYPE_DICTIONARY:
		for k in parsed["unlocks"].keys():
			unlocks[k] = parsed["unlocks"][k]
	if typeof(parsed.get("npc_stage")) == TYPE_DICTIONARY:
		for k in parsed["npc_stage"].keys():
			npc_stage[k] = int(parsed["npc_stage"][k])
	if typeof(parsed.get("npc_bonds")) == TYPE_DICTIONARY:
		for k in parsed["npc_bonds"].keys():
			npc_bonds[k] = int(parsed["npc_bonds"][k])
	if typeof(parsed.get("bond_rewards_claimed")) == TYPE_DICTIONARY:
		bond_rewards_claimed = parsed["bond_rewards_claimed"]
	if typeof(parsed.get("keepsakes")) == TYPE_ARRAY:
		keepsakes.clear()
		for ks in parsed["keepsakes"]:
			if not keepsakes.has(ks):
				keepsakes.append(ks)
	if typeof(parsed.get("minigame_stats")) == TYPE_DICTIONARY:
		for k in parsed["minigame_stats"].keys():
			minigame_stats[k] = int(parsed["minigame_stats"][k])
	if typeof(parsed.get("flags")) == TYPE_DICTIONARY:
		flags = parsed["flags"]
	if typeof(parsed.get("pickups_taken")) == TYPE_DICTIONARY:
		pickups_taken = parsed["pickups_taken"]
	if typeof(parsed.get("bonus_stats")) == TYPE_DICTIONARY:
		bonus_stats = parsed["bonus_stats"]
	night_count = maxi(1, int(parsed.get("night_count", 1)))
	if typeof(parsed.get("gifts")) == TYPE_DICTIONARY:
		gifts.clear()
		for gk in parsed["gifts"].keys():
			var cnt := int(parsed["gifts"][gk])
			if cnt > 0:
				gifts[gk] = cnt
	nightly_tarot_bonus_used = bool(parsed.get("nightly_tarot_bonus_used", false))
	nightly_show_bonus_used = bool(parsed.get("nightly_show_bonus_used", false))
	stage_shows_played = int(parsed.get("stage_shows_played", 0))
	stage_ovations = int(parsed.get("stage_ovations", 0))
	gala_completed = bool(parsed.get("gala_completed", false))
	gala_replays = int(parsed.get("gala_replays", 0))
	active_companion = str(parsed.get("active_companion", ""))
	owned_companions.clear()
	if typeof(parsed.get("owned_companions")) == TYPE_ARRAY:
		for cid in parsed["owned_companions"]:
			if not owned_companions.has(cid):
				owned_companions.append(cid)
	if active_companion != "" and not owned_companions.has(active_companion):
		active_companion = ""
	if active_companion == "" and not owned_companions.is_empty():
		active_companion = str(owned_companions[-1])
	var bp := str(parsed.get("bgm_preference", "auto"))
	bgm_preference = bp if ["auto", "home", "tent", "nocturne"].has(bp) else "auto"
	nightly_tea_brewed = bool(parsed.get("nightly_tea_brewed", false))
	tea_brews_total = int(parsed.get("tea_brews_total", 0))
	var cw := str(parsed.get("current_weather", "clear"))
	current_weather = cw if WEATHER_INFO.has(cw) else "clear"
	if typeof(parsed.get("nightly_favors")) == TYPE_ARRAY:
		nightly_favors = parsed["nightly_favors"]
	favors_completed_total = int(parsed.get("favors_completed_total", 0))
	favors_seeded_night = int(parsed.get("favors_seeded_night", 0))
	if typeof(parsed.get("postbox_mail")) == TYPE_ARRAY:
		postbox_mail = parsed["postbox_mail"]
	last_mail_night = int(parsed.get("last_mail_night", 0))
	banter_done_night = int(parsed.get("banter_done_night", 0))
	banters_seen.clear()
	if typeof(parsed.get("banters_seen")) == TYPE_ARRAY:
		for bid in parsed["banters_seen"]:
			if not banters_seen.has(bid):
				banters_seen.append(bid)
	coat_dye = str(parsed.get("coat_dye", "original"))
	owned_dyes = ["original", "indigo"]
	if typeof(parsed.get("owned_dyes")) == TYPE_ARRAY:
		for did in parsed["owned_dyes"]:
			if not owned_dyes.has(did):
				owned_dyes.append(did)
	if not minigame_stats.has("music_box_played"):
		minigame_stats["music_box_played"] = 0
	if not minigame_stats.has("music_box_best"):
		minigame_stats["music_box_best"] = 0
	stamps_announced.clear()
	if typeof(parsed.get("stamps_announced")) == TYPE_ARRAY:
		for sid in parsed["stamps_announced"]:
			if not stamps_announced.has(str(sid)):
				stamps_announced.append(str(sid))
	scrapbook_reward_claimed = bool(parsed.get("scrapbook_reward_claimed", false))
	chronicler_badge_claimed = bool(parsed.get("chronicler_badge_claimed", false))


func set_color_scheme(scheme: String) -> void:
	if not COLOR_SCHEMES.has(scheme):
		return
	color_scheme = scheme
	save_game()
	state_changed.emit()


func cycle_color_scheme() -> String:
	var idx := COLOR_SCHEMES.find(color_scheme)
	var next_scheme: String = COLOR_SCHEMES[(idx + 1) % COLOR_SCHEMES.size()]
	set_color_scheme(next_scheme)
	return next_scheme


# =============================================================================
# v0.8 CIRCUS SCRAPBOOK & MILESTONE STAMPS
# =============================================================================

const MILESTONE_STAMPS := [
	{"id": "first_curtain", "name": "First Curtain", "desc": "Arrived in the Archadia Twilight Troupe."},
	{"id": "kindred_regular", "name": "Kindred Regular", "desc": "Reached Bond 2+ with any troupe member."},
	{"id": "inner_circle", "name": "Inner Circle", "desc": "Reached Bond 3 with 3+ troupe members."},
	{"id": "wardrobe_maven", "name": "Wardrobe Maven", "desc": "Own 8+ wardrobe items."},
	{"id": "atelier_dyer", "name": "Atelier Dyer", "desc": "Dyed an outfit in Nell's Stitch & Dye Atelier."},
	{"id": "midway_ace", "name": "Midway Ace", "desc": "Played Ring Toss, Midnight Tarot, or Music Box."},
	{"id": "stage_luminary", "name": "Stage Luminary", "desc": "Performed in the Moonlit Big Top Midnight Stage Show."},
	{"id": "starlight_laureate", "name": "Starlight Laureate", "desc": "Completed the Starlight Gala finale."},
	{"id": "troupe_companion", "name": "Troupe Companion", "desc": "Adopted a Moon Cat, Velvet Moth, or Clockwork Crow."},
	{"id": "station_correspondent", "name": "Station Correspondent", "desc": "Read a Postbox letter or completed a Notice Board favor."},
]

var stamps_announced: Array = []
var scrapbook_reward_claimed: bool = false
var chronicler_badge_claimed: bool = false
var stamp_eval_ready: bool = false


func is_stamp_unlocked(stamp_id: String) -> bool:
	match stamp_id:
		"first_curtain":
			return created_character and night_count >= 1
		"kindred_regular":
			for nid in npc_bonds.keys():
				if get_bond_rank(str(nid)) >= 2:
					return true
			return false
		"inner_circle":
			var c := 0
			for nid in npc_bonds.keys():
				if get_bond_rank(str(nid)) >= 3:
					c += 1
			return c >= 3
		"wardrobe_maven":
			return owned_items.size() >= 8
		"atelier_dyer":
			if coat_dye != "original" or bool(flags.get("dyed_outfit", false)):
				return true
			for d in owned_dyes:
				if str(d) != "original" and str(d) != "indigo":
					return true
			return false
		"midway_ace":
			return int(minigame_stats.get("toss_played", 0)) > 0 or int(minigame_stats.get("tarot_drawn", 0)) > 0 or int(minigame_stats.get("music_box_played", 0)) > 0
		"stage_luminary":
			return stage_shows_played > 0
		"starlight_laureate":
			return gala_completed
		"troupe_companion":
			return not owned_companions.is_empty()
		"station_correspondent":
			if favors_completed_total > 0 or bool(flags.get("mail_read", false)):
				return true
			for m in postbox_mail:
				if typeof(m) == TYPE_DICTIONARY and (bool(m.get("read", false)) or bool(m.get("claimed", false))):
					return true
			return false
	return false


func get_unlocked_stamp_count() -> int:
	var c := 0
	for s in MILESTONE_STAMPS:
		if is_stamp_unlocked(str(s["id"])):
			c += 1
	return c


func evaluate_stamps(announce: bool = true) -> Array:
	var newly: Array = []
	for s in MILESTONE_STAMPS:
		var sid := str(s["id"])
		if is_stamp_unlocked(sid) and not stamps_announced.has(sid):
			stamps_announced.append(sid)
			newly.append(s)
	var count := get_unlocked_stamp_count()
	var reward_msgs: Array = []
	if count >= 6 and not scrapbook_reward_claimed:
		scrapbook_reward_claimed = true
		tokens += 12
		if not keepsakes.has("ks_scrapbook_seal"):
			keepsakes.append("ks_scrapbook_seal")
		reward_msgs.append("Milestone Keepsake: The Brass Scrapbook Seal! +12 Moon Tokens")
	if count >= 10 and not chronicler_badge_claimed:
		chronicler_badge_claimed = true
		tokens += 10
		reward_msgs.append("Troupe Chronicler Badge earned! Every stamp collected. +10 Moon Tokens")
	if announce:
		for s in newly:
			toast_requested.emit("New Scrapbook Stamp: %s! (%d/10)" % [str(s["name"]), count])
		for m in reward_msgs:
			toast_requested.emit(str(m))
	if not newly.is_empty() or not reward_msgs.is_empty():
		save_game()
	return newly


# =============================================================================
# v0.9 SAVE BACKUP & RESTORE CODE (SC1:<base64 of JSON>)
# =============================================================================

const SAVE_CODE_PREFIX := "SC1:"
const SAVE_CODE_MAX_LEN := 400000


func export_save_code() -> String:
	var payload := get_save_payload()
	payload["_fmt"] = "sad-clown-save"
	payload["_v"] = 1
	var json_txt := JSON.stringify(payload)
	return SAVE_CODE_PREFIX + Marshalls.utf8_to_base64(json_txt)


func _is_b64_char(c: String) -> bool:
	return (c >= "A" and c <= "Z") or (c >= "a" and c <= "z") or (c >= "0" and c <= "9") or c == "+" or c == "/" or c == "=" or c == "-" or c == "_"


## Returns {"ok": bool, "error": String, "data": Dictionary}
func parse_save_code(code: String) -> Dictionary:
	var raw := code.strip_edges()
	# tolerate whitespace / line breaks introduced by messengers or notes apps
	var cleaned := ""
	for ch in raw:
		if ch != " " and ch != "\n" and ch != "\r" and ch != "\t":
			cleaned += ch
	if cleaned == "":
		return {"ok": false, "error": "Paste a save code first.", "data": {}}
	if cleaned.length() > SAVE_CODE_MAX_LEN:
		return {"ok": false, "error": "That code is too long to be a Sad Clown save.", "data": {}}
	if not cleaned.begins_with(SAVE_CODE_PREFIX):
		return {"ok": false, "error": "Not a Sad Clown save code (it should start with SC1:).", "data": {}}
	var body := cleaned.substr(SAVE_CODE_PREFIX.length())
	if body == "":
		return {"ok": false, "error": "The save code is empty after SC1:.", "data": {}}
	for ch in body:
		if not _is_b64_char(ch):
			return {"ok": false, "error": "The save code contains invalid characters.", "data": {}}
	body = body.replace("-", "+").replace("_", "/")
	while body.length() % 4 != 0:
		body += "="
	var decoded := Marshalls.base64_to_utf8(body)
	if decoded == "":
		return {"ok": false, "error": "The save code could not be decoded. It may be incomplete.", "data": {}}
	var json := JSON.new()
	if json.parse(decoded) != OK:
		return {"ok": false, "error": "The save code is damaged (unreadable data).", "data": {}}
	var parsed = json.data
	if typeof(parsed) != TYPE_DICTIONARY:
		return {"ok": false, "error": "The save code does not contain a Sad Clown save.", "data": {}}
	var d: Dictionary = parsed
	if str(d.get("_fmt", "")) != "sad-clown-save":
		return {"ok": false, "error": "The save code does not contain a Sad Clown save.", "data": {}}
	if int(d.get("_v", 0)) > 1:
		return {"ok": false, "error": "This save code comes from a newer version of Sad Clown.", "data": {}}
	# schema checks
	if not d.has("tokens") or not (typeof(d["tokens"]) == TYPE_FLOAT or typeof(d["tokens"]) == TYPE_INT):
		return {"ok": false, "error": "The save code is missing its token count.", "data": {}}
	if not d.has("night_count") or not (typeof(d["night_count"]) == TYPE_FLOAT or typeof(d["night_count"]) == TYPE_INT):
		return {"ok": false, "error": "The save code is missing its night count.", "data": {}}
	if typeof(d.get("look")) != TYPE_DICTIONARY:
		return {"ok": false, "error": "The save code is missing the character look.", "data": {}}
	if typeof(d.get("owned_items")) != TYPE_ARRAY or typeof(d.get("equipped")) != TYPE_DICTIONARY:
		return {"ok": false, "error": "The save code is missing wardrobe data.", "data": {}}
	for k in ["owned_companions", "keepsakes", "owned_dyes", "stamps_announced", "nightly_favors", "postbox_mail", "banters_seen"]:
		if d.has(k) and typeof(d[k]) != TYPE_ARRAY:
			return {"ok": false, "error": "The save code has damaged data (%s)." % k, "data": {}}
	for k in ["decor", "decor_second", "unlocks", "npc_stage", "npc_bonds", "flags", "gifts", "minigame_stats", "pickups_taken", "bonus_stats", "bond_rewards_claimed"]:
		if d.has(k) and typeof(d[k]) != TYPE_DICTIONARY:
			return {"ok": false, "error": "The save code has damaged data (%s)." % k, "data": {}}
	return {"ok": true, "error": "", "data": d}


func _reset_memory_to_defaults() -> void:
	# Same defaults as a fresh game, but without writing to disk or emitting signals.
	var keep_created := created_character
	reset_for_new_game()
	created_character = keep_created


## Validates then restores. On failure the current game is untouched.
func restore_save_code(code: String) -> Dictionary:
	var res := parse_save_code(code)
	if not bool(res["ok"]):
		return {"ok": false, "error": str(res["error"])}
	var d: Dictionary = res["data"]
	# start from clean defaults so nothing from the current session leaks in
	_reset_memory_to_defaults()
	owned_items.clear()
	apply_save_payload(d)
	if owned_items.is_empty():
		_init_starter_wardrobe()
	ensure_nightly_favors()
	ensure_nightly_mail()
	save_game()
	state_changed.emit()
	return {"ok": true, "error": ""}
