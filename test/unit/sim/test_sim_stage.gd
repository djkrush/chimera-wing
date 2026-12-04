extends GutTest
## A stage's timeline and its end rule.

const STAGE: Dictionary = {"ends": "all_spawned_gone", "timeline": [
		{"t": 10, "spawn": "fighter", "count": 3, "gap": 5, "at": [50, 236], "step": [20, -2], "path": "down", "pattern": "p"},
		{"t": 15, "spawn": "fighter", "count": 1, "gap": 0, "at": [200, 236], "step": [0, 0], "path": "still", "pattern": ""}]}


func test_each_of_a_group_spawns_a_gap_apart_and_a_step_further() -> void:
	var stage: SimStage = SimStage.new(STAGE)
	assert_eq(stage.spawns_at(9).size(), 0)
	assert_eq(stage.spawns_at(10), [{"type": "fighter", "x": 50.0, "y": 236.0, "path": "down", "pattern": "p", "mirror": false, "group": -1, "launch": {}}] as Array[Dictionary])
	assert_eq(stage.spawns_at(11).size(), 0)
	assert_eq(stage.spawns_at(20), [{"type": "fighter", "x": 90.0, "y": 232.0, "path": "down", "pattern": "p", "mirror": false, "group": -1, "launch": {}}] as Array[Dictionary])
	assert_eq(stage.spawns_at(25).size(), 0)


func test_two_entries_due_on_one_tick_come_in_timeline_order() -> void:
	var due: Array[Dictionary] = SimStage.new(STAGE).spawns_at(15)
	assert_eq(due.size(), 2)
	assert_eq(due[0]["x"], 70.0)
	assert_eq(due[1]["x"], 200.0)


func test_a_gap_of_zero_spawns_the_whole_group_at_once() -> void:
	var stage: SimStage = SimStage.new({"timeline": [{"t": 5, "spawn": "fighter", "count": 3, "gap": 0, "at": [0, 0], "step": [10, 0], "path": "", "pattern": ""}]})
	assert_eq(stage.spawns_at(5).size(), 3)


func test_the_total_and_when_everything_has_spawned() -> void:
	var stage: SimStage = SimStage.new(STAGE)
	assert_eq(stage.total(), 4)
	assert_false(stage.all_spawned(19))
	assert_true(stage.all_spawned(20))


func test_cleared_when_all_have_spawned_and_none_is_left() -> void:
	var stage: SimStage = SimStage.new(STAGE)
	assert_false(stage.cleared(19, 0), "more to come")
	assert_false(stage.cleared(20, 1), "one still flying")
	assert_true(stage.cleared(20, 0))
	assert_false(SimStage.new({"ends": "never", "timeline": []}).cleared(100, 0), "an unknown rule never ends the stage")
