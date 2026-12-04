extends GutHookScript
## Runs before every GUT run: the journal is off and settings are at their defaults, so no test writes a
## journal or depends on what an earlier run left.


func run() -> void:
	var settings: Node = Engine.get_main_loop().root.get_node_or_null("Settings")
	if settings != null:
		settings.journal_on = false
		settings.looks_seed = 1
	var journal: Node = Engine.get_main_loop().root.get_node_or_null("PlayJournal")
	if journal != null:
		journal.close()
