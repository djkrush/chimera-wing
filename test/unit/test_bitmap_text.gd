extends GutTest
## Text from the font sheet, and every text the HUD can show.


func _font() -> BitmapText:
	return BitmapText.new({"chars": "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?:", "cell": [8, 10], "columns": 16, "advance": 8})


func test_a_glyph_is_found_by_its_place_in_the_character_list() -> void:
	var text: BitmapText = _font()
	assert_eq(text.glyph("A"), Rect2i(0, 0, 8, 10))
	assert_eq(text.glyph("Q"), Rect2i(0, 10, 8, 10), "the 17th character starts the second row")
	assert_eq(text.glyph("R"), Rect2i(8, 10, 8, 10))
	assert_eq(text.glyph(" "), Rect2i())
	assert_eq(text.glyph("a"), Rect2i(), "the font is uppercase")


func test_width_is_eight_pixels_a_character() -> void:
	assert_eq(_font().width("SHIELDS 3"), 72)


func test_missing_characters_are_named_once() -> void:
	assert_eq(BitmapText.missing("HELLO, WORLD!", "HELOWRD,!"), "")
	assert_eq(BitmapText.missing("Hello & hello", "HELO"), "elo&h")


func test_every_hud_text_fits_a_line_and_is_in_the_approved_font() -> void:
	var chars: String = AssetMap.font(AssetMap.read()).get("chars", "")
	assert_gt(chars.length(), 50)
	for text: String in Hud.TEXTS:
		var shown: String = text
		if text.contains("%"):
			shown = text % ([3, 4] if text.count("%") - 2 * text.count("%%") == 2 else [3])
		assert_lte(shown.length(), 32, shown)
		assert_eq(BitmapText.missing(shown, chars), "", shown)


func test_drawing_with_no_sheet_does_nothing() -> void:
	var canvas: Node2D = autofree(Node2D.new())
	_font().draw(canvas, "ABC", 0, 0)
	pass_test("no error")
