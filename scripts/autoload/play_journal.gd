extends Node
## The play journal: a file of JSON lines for reading after a playtest, fed from the list of play events. A
## separate thread adds the clock time and writes the file, so a busy disk never holds up a tick. It is never
## what a replay is checked against.
##
## A line: { "time": clock, "tick": n, "ev": name, ...the event's fields by name }. Journal-only events: `start`
## and `quit` (build stamp, journal version) and `flag` (the stage, song and backdrop when F is pressed).

var _thread: Thread = null
var _mutex: Mutex = Mutex.new()
var _wake: Semaphore = Semaphore.new()
var _queue: Array[Dictionary] = []
var _stop: bool = false
var _path: String = ""


func _ready() -> void:
	if Settings.journal_on:
		var stamp: String = Time.get_datetime_string_from_system().replace(":", "-").replace("T", "_")
		open(Settings.out_dir("journal").path_join("journal_%s.jsonl" % stamp))


func _exit_tree() -> void:
	close()


func is_open() -> bool:
	return _thread != null


## Starts writing to a file. Tests call this with a path of their own.
func open(path: String) -> void:
	close()
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	_path = path
	_stop = false
	_thread = Thread.new()
	_thread.start(_write_loop)
	_push({"tick": 0, "ev": "start", "build": Settings.build_stamp(), "journal": Settings.journal_version()})


## Writes what is waiting and stops.
func close() -> void:
	if _thread == null:
		return
	_push({"tick": 0, "ev": "quit", "build": Settings.build_stamp(), "journal": Settings.journal_version()})
	_mutex.lock()
	_stop = true
	_mutex.unlock()
	_wake.post()
	_thread.wait_to_finish()
	_thread = null


## One play event line as a journal entry without its clock time; empty when the line is not an event.
static func entry_of(line: String) -> Dictionary:
	var parsed: Dictionary = SimEvents.parse_line(line)
	if parsed.is_empty():
		return {}
	var out: Dictionary = {"tick": parsed["tick"], "ev": parsed["name"]}
	for field: String in parsed["fields"]:
		var value: String = parsed["fields"][field]
		out[field] = value.to_int() if value.is_valid_int() else value
	return out


## Feeds the event lines from index `from` on.
func feed(lines: PackedStringArray, from: int) -> void:
	if _thread == null:
		return
	for i: int in range(from, lines.size()):
		var entry: Dictionary = entry_of(lines[i])
		if not entry.is_empty():
			_push(entry)


## The owner pressed F: mark this moment.
func flag(tick: int, stage: String, song: String, backdrop: String) -> void:
	if _thread != null:
		_push({"tick": tick, "ev": "flag", "stage": stage, "song": song, "backdrop": backdrop})


func _push(entry: Dictionary) -> void:
	_mutex.lock()
	_queue.append(entry)
	_mutex.unlock()
	_wake.post()


func _write_loop() -> void:
	var file: FileAccess = FileAccess.open(_path, FileAccess.WRITE)
	while true:
		_wake.wait()
		_mutex.lock()
		var batch: Array[Dictionary] = _queue
		_queue = []
		var done: bool = _stop
		_mutex.unlock()
		if file != null:
			for entry: Dictionary in batch:
				var line: Dictionary = {"time": Time.get_datetime_string_from_system(false, true) + ".%03d" % (Time.get_ticks_msec() % 1000)}
				line.merge(entry)
				file.store_line(JSON.stringify(line))
			file.flush()
		if done:
			break
	if file != null:
		file.close()
