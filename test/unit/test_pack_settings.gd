extends GutTest
## The hard numbers of docs/tech-design.md section 2, asserted by key, so no one changes them silently.

const WANT: Dictionary = {
	"display/window/size/viewport_width": 256,
	"display/window/size/viewport_height": 224,
	"display/window/size/window_width_override": 1024,
	"display/window/size/window_height_override": 896,
	"display/window/stretch/mode": "viewport",
	"display/window/stretch/aspect": "keep",
	"display/window/stretch/scale_mode": "integer",
	"rendering/textures/canvas_textures/default_texture_filter": 0,
	"rendering/2d/snap/snap_2d_transforms_to_pixel": true,
	"rendering/2d/snap/snap_2d_vertices_to_pixel": true,
	"rendering/renderer/rendering_method": "gl_compatibility",
	"rendering/renderer/rendering_method.mobile": "gl_compatibility",
	"physics/common/physics_ticks_per_second": 60,
	"physics/common/physics_interpolation": false,
	"editor/export/convert_text_resources_to_binary": false,
	"application/run/main_scene": "res://scenes/main.tscn",
}


func test_each_setting_has_its_value() -> void:
	for key: String in WANT:
		assert_eq(ProjectSettings.get_setting(key), WANT[key], key)


func test_textures_import_exactly_as_drawn() -> void:
	var defaults: Dictionary = ProjectSettings.get_setting("importer_defaults/texture", {})
	assert_eq(defaults.get("compress/mode"), 0, "compress/mode")
	assert_eq(defaults.get("mipmaps/generate"), false, "mipmaps/generate")
	assert_eq(defaults.get("process/fix_alpha_border"), false, "process/fix_alpha_border: no color is written into absent pixels")


func test_gut_is_enabled() -> void:
	var plugins: PackedStringArray = ProjectSettings.get_setting("editor_plugins/enabled", PackedStringArray())
	assert_has(plugins, "res://addons/gut/plugin.cfg")


func test_the_three_autoloads_exist() -> void:
	for autoload: String in ["Settings", "InputSetup", "PlayJournal"]:
		assert_true(ProjectSettings.has_setting("autoload/" + autoload), autoload)
		assert_not_null(get_tree().root.get_node_or_null(autoload), autoload + " is loaded")
