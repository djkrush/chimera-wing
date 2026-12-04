class_name BitmapText
extends RefCounted
## Text drawn from the font sheet by its layout (data/art/font.json): one glyph a cell, `advance` pixels a
## character. The font is uppercase with a small character set.

var texture: Texture2D = null
var chars: String = ""
var cell: Vector2i = Vector2i(8, 10)
var columns: int = 16
var advance: int = 8


func _init(layout: Dictionary = {}, sheet: Texture2D = null) -> void:
	texture = sheet
	chars = layout.get("chars", "")
	var size: Array = layout.get("cell", [8, 10])
	cell = Vector2i(int(size[0]), int(size[1]))
	columns = int(layout.get("columns", 16))
	advance = int(layout.get("advance", 8))


## The characters of a text that the font cannot draw (spaces are fine).
static func missing(text: String, font_chars: String) -> String:
	var out: String = ""
	for c: String in text:
		if c != " " and not font_chars.contains(c) and not out.contains(c):
			out += c
	return out


func width(text: String) -> int:
	return text.length() * advance


## Where a character's glyph is on the sheet; an empty rectangle for a space or a character the font lacks.
func glyph(c: String) -> Rect2i:
	var at: int = chars.find(c)
	if c == " " or at < 0:
		return Rect2i()
	return Rect2i((at % columns) * cell.x, (at / columns) * cell.y, cell.x, cell.y)


## Draws text with its top left corner at x, y. `tint` multiplies the sheet's colors (white leaves them).
func draw(canvas: CanvasItem, text: String, x: int, y: int, tint: Color = Color.WHITE) -> void:
	if texture == null:
		return
	for i: int in text.length():
		var region: Rect2i = glyph(text[i])
		if region.size.x > 0:
			canvas.draw_texture_rect_region(texture, Rect2(x + i * advance, y, cell.x, cell.y), Rect2(region), tint)


## Draws text centered on x.
func draw_centered(canvas: CanvasItem, text: String, x: int, y: int, tint: Color = Color.WHITE) -> void:
	draw(canvas, text, x - width(text) / 2, y, tint)
