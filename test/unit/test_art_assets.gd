extends GutTest
## Every picture in the art registry loads in Godot as a texture of the size it has on disk, and the font
## sheet is as large as its layout says. The pixel rules (15-bit, solid or absent) are held by
## test/tools/test_art_assets.py.

const REGISTRY: String = "res://data/art/registry.json"
const FONT_LAYOUT: String = "res://data/art/font.json"


func _json(path: String) -> Dictionary:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


func _pictures() -> Array[String]:
	var out: Array[String] = []
	var assets: Dictionary = _json(REGISTRY).get("assets", {})
	for path: String in assets:
		if path.ends_with(".png"):
			out.append(path)
	return out


func test_every_registered_picture_loads_at_its_own_size() -> void:
	var pictures: Array[String] = _pictures()
	assert_gt(pictures.size(), 46, "the registry lists the starting art")
	for path: String in pictures:
		var texture: Texture2D = load("res://" + path) as Texture2D
		assert_not_null(texture, path)
		if texture == null:
			continue
		var on_disk: Image = Image.load_from_file(ProjectSettings.globalize_path("res://" + path))
		assert_eq(texture.get_size(), Vector2(on_disk.get_size()), path)


func test_a_loaded_picture_keeps_its_exact_colors() -> void:
	var path: String = "res://assets/placeholder/ships/chimera_fighter_top.png"
	var loaded: Image = (load(path) as Texture2D).get_image()
	var on_disk: Image = Image.load_from_file(ProjectSettings.globalize_path(path))
	loaded.convert(Image.FORMAT_RGBA8)
	on_disk.convert(Image.FORMAT_RGBA8)
	assert_eq(loaded.get_data(), on_disk.get_data(), "the import neither compresses nor filters")


func test_the_font_sheet_is_as_large_as_its_layout_says() -> void:
	var layout: Dictionary = _json(FONT_LAYOUT)
	var chars: String = layout.get("chars", "")
	var columns: int = int(layout.get("columns", 1))
	var cell: Array = layout.get("cell", [0, 0])
	var texture: Texture2D = load("res://" + String(layout.get("image", ""))) as Texture2D
	assert_not_null(texture)
	assert_gt(chars.length(), 0)
	if texture != null:
		var rows: int = ceili(float(chars.length()) / float(columns))
		assert_eq(texture.get_size(), Vector2(columns * int(cell[0]), rows * int(cell[1])))
