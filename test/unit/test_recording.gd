extends GutTest
## A recording as text, both ways.

const TEXT: String = "journal 1\nseed 7\nstage fixture_min\nship chimera fighter 3\n00\n11\n7f\n"


func test_the_text_form() -> void:
	var record: Recording = Recording.new()
	record.journal = 1
	record.seed_value = 7
	record.stage = "fixture_min"
	record.hull = "chimera"
	record.form = "fighter"
	record.shields = 3
	record.inputs = PackedByteArray([0, 17, 127])
	assert_eq(record.to_text(), TEXT)


func test_it_parses_back() -> void:
	var record: Recording = Recording.parse(TEXT)
	assert_eq(record.faults, PackedStringArray())
	assert_eq([record.journal, record.seed_value, record.stage, record.hull, record.form, record.shields],
			[1, 7, "fixture_min", "chimera", "fighter", 3])
	assert_eq(record.inputs, PackedByteArray([0, 17, 127]))
	assert_eq(Recording.parse(record.to_text().replace("\n", "\r\n")).inputs.size(), 3, "Windows line ends are read too")


func test_faults_are_named() -> void:
	assert_eq(Recording.parse("journal 1\n").faults.size(), 1)
	assert_eq(Recording.parse("journal x\nseed\nstage\nship a b\n").faults.size(), 4)
	assert_eq(Recording.parse(TEXT + "zz\n").faults.size(), 1)
	assert_eq(Recording.parse(TEXT + "80\n").faults.size(), 1, "the unused bit is never set")
	assert_eq(Recording.parse(TEXT + "1\n").faults.size(), 1)
