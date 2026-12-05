extends GutTest
## Which files a stage loads. test/tools/test_art_registry.py holds the registry tool to the same list.

const FIXTURE_ASSETS: Array[String] = ["assets/audio/sfx/armor.wav", "assets/audio/sfx/bomb.wav",
		"assets/audio/sfx/boom.wav", "assets/audio/sfx/bossEnd.wav", "assets/audio/sfx/denied.wav",
		"assets/audio/sfx/die.wav", "assets/audio/sfx/explode.wav", "assets/audio/sfx/helix.wav",
		"assets/audio/sfx/hit.wav", "assets/audio/sfx/item.wav", "assets/audio/sfx/laser.wav", "assets/audio/sfx/plate.wav",
		"assets/audio/sfx/shoot.wav", "assets/audio/sfx/shotgun.wav", "assets/audio/sfx/spread.wav",
		"assets/audio/sfx/transform.wav", "assets/audio/sfx/vulcan.wav", "assets/effects/explosion_large_00.png",
		"assets/effects/explosion_large_01.png", "assets/effects/explosion_large_02.png",
		"assets/effects/explosion_large_03.png", "assets/effects/explosion_large_04.png",
		"assets/effects/explosion_large_05.png", "assets/effects/explosion_large_06.png",
		"assets/effects/explosion_large_07.png", "assets/effects/explosion_large_08.png",
		"assets/effects/explosion_small_00.png", "assets/effects/explosion_small_01.png",
		"assets/effects/explosion_small_02.png", "assets/effects/explosion_small_03.png",
		"assets/effects/explosion_small_04.png", "assets/effects/explosion_small_05.png",
		"assets/effects/explosion_small_06.png", "assets/effects/explosion_small_07.png",
		"assets/effects/explosion_small_08.png", "assets/effects/item_shield_0.png", "assets/effects/item_shield_1.png",
		"assets/effects/shot_bomb_0.png", "assets/effects/shot_bomb_1.png", "assets/effects/shot_bomb_2.png",
		"assets/effects/shot_bomb_3.png", "assets/effects/shot_bomb_4.png", "assets/effects/shot_bomb_5.png",
		"assets/effects/shot_bomb_6.png", "assets/effects/shot_bomb_7.png", "assets/effects/shot_enemy_aim_0.png",
		"assets/effects/shot_enemy_aim_1.png", "assets/effects/shot_enemy_straight_0.png",
		"assets/effects/shot_enemy_straight_1.png", "assets/effects/shot_helix_0.png", "assets/effects/shot_helix_1.png",
		"assets/effects/shot_helix_2.png", "assets/effects/shot_helix_3.png", "assets/effects/shot_shotgun_0.png",
		"assets/effects/shot_shotgun_1.png", "assets/effects/shot_spread_0.png", "assets/effects/shot_spread_1.png",
		"assets/effects/shot_twin_0.png", "assets/effects/shot_twin_1.png", "assets/effects/shot_vulcan_0.png",
		"assets/effects/shot_vulcan_1.png", "assets/enemies/fighter_top.png", "assets/enemies/fighter_top_bank_l.png",
		"assets/enemies/fighter_top_bank_r.png", "assets/font/font.png",
		"assets/placeholder/chimera_flip/chimera_battloid_flip_1.png",
		"assets/placeholder/chimera_flip/chimera_battloid_flip_2.png",
		"assets/placeholder/chimera_flip/chimera_battloid_flip_3.png",
		"assets/placeholder/chimera_flip/chimera_battloid_flip_4.png",
		"assets/placeholder/chimera_flip/chimera_battloid_flip_5.png",
		"assets/placeholder/chimera_flip/chimera_battloid_flip_6.png",
		"assets/placeholder/chimera_flip/chimera_fighter_flip_1.png",
		"assets/placeholder/chimera_flip/chimera_fighter_flip_2.png",
		"assets/placeholder/chimera_flip/chimera_fighter_flip_3.png",
		"assets/placeholder/chimera_flip/chimera_fighter_flip_4.png",
		"assets/placeholder/chimera_flip/chimera_fighter_flip_5.png",
		"assets/placeholder/chimera_flip/chimera_fighter_flip_6.png",
		"assets/placeholder/chimera_flip/chimera_guardian_flip_1.png",
		"assets/placeholder/chimera_flip/chimera_guardian_flip_2.png",
		"assets/placeholder/chimera_flip/chimera_guardian_flip_3.png",
		"assets/placeholder/chimera_flip/chimera_guardian_flip_4.png",
		"assets/placeholder/chimera_flip/chimera_guardian_flip_5.png",
		"assets/placeholder/chimera_flip/chimera_guardian_flip_6.png", "assets/placeholder/effects/shot_laser_0.png",
		"assets/placeholder/effects/shot_laser_1.png", "assets/ships/chimera_battloid_top.png",
		"assets/ships/chimera_battloid_top_bank_l1.png", "assets/ships/chimera_battloid_top_bank_l2.png",
		"assets/ships/chimera_battloid_top_bank_r1.png", "assets/ships/chimera_battloid_top_bank_r2.png",
		"assets/ships/chimera_fighter_top.png", "assets/ships/chimera_fighter_top_bank_l1.png",
		"assets/ships/chimera_fighter_top_bank_l2.png", "assets/ships/chimera_fighter_top_bank_r1.png",
		"assets/ships/chimera_fighter_top_bank_r2.png", "assets/ships/chimera_guardian_top.png",
		"assets/ships/chimera_guardian_top_bank_l1.png", "assets/ships/chimera_guardian_top_bank_l2.png",
		"assets/ships/chimera_guardian_top_bank_r1.png", "assets/ships/chimera_guardian_top_bank_r2.png",
		"assets/ships/chimera_morph_battloid_fighter_1.png", "assets/ships/chimera_morph_battloid_fighter_2.png",
		"assets/ships/chimera_morph_battloid_fighter_3.png", "assets/ships/chimera_morph_battloid_fighter_4.png",
		"assets/ships/chimera_morph_fighter_guardian_1.png", "assets/ships/chimera_morph_fighter_guardian_2.png",
		"assets/ships/chimera_morph_fighter_guardian_3.png", "assets/ships/chimera_morph_fighter_guardian_4.png",
		"assets/ships/chimera_morph_guardian_battloid_1.png", "assets/ships/chimera_morph_guardian_battloid_2.png",
		"assets/ships/chimera_morph_guardian_battloid_3.png", "assets/ships/chimera_morph_guardian_battloid_4.png"]

const MAP: Dictionary = {"ship": {"chimera": {"fighter": {"top_down": {"level": "s.png", "bank_left": ["l1.png"], "bank_right": ["r1.png"]}},
		"guardian": {"top_down": {"level": "g.png"}}}},
		"enemy": {"fighter": {"top_down": ["e0.png", "e1.png"]}, "bomber": {"top_down": ["b0.png"]}},
		"gun_sound": {"twin": "twin.wav", "spread": "spread.wav"}, "event_sound": {"kill": "kill.wav"},
		"song": {"s1": "s1.ogg"}, "backdrop": {"b1": "b1.png"}}


func test_the_fixture_stage_loads_exactly_these() -> void:
	var files: PackedStringArray = AssetMap.stage_assets(AssetMap.read(), DataLoader.stage_data("fixture_min"), "chimera")
	assert_eq(Array(files), Array(FIXTURE_ASSETS))


func test_only_forms_with_a_gun_and_enemies_in_the_timeline_are_loaded() -> void:
	var files: PackedStringArray = AssetMap.stage_assets(MAP, SimFixture.data(), "chimera")
	assert_eq(Array(files), ["e0.png", "e1.png", "kill.wav", "l1.png", "r1.png", "s.png", "twin.wav"])


func test_a_stage_that_names_a_song_and_a_backdrop_loads_them() -> void:
	var data: SimData = SimFixture.data()
	data.stage["song"] = "s1"
	data.stage["backdrop"] = "b1"
	var files: PackedStringArray = AssetMap.stage_assets(MAP, data, "chimera")
	assert_has(Array(files), "s1.ogg")
	assert_has(Array(files), "b1.png")


func test_lookups() -> void:
	assert_eq(AssetMap.ship(MAP, "chimera", "fighter", "top_down")["level"], "s.png")
	assert_eq(AssetMap.ship(MAP, "chimera", "battloid", "top_down"), {})
	assert_eq(AssetMap.enemy(MAP, "fighter", "top_down"), ["e0.png", "e1.png"])
	assert_eq(AssetMap.enemy(MAP, "fighter", "side"), [])
	assert_eq(AssetMap.font(AssetMap.read())["image"], "assets/font/font.png")
