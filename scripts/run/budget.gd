class_name Budget
extends RefCounted
## The budget test (design section 11): with every pool full (100 player bullets, 200 enemy bullets, 40 targets
## live) the simulation's tick must take under 2 milliseconds, as the median over five runs of 600 ticks, in the
## exported game. `ChimeraWing.exe --headless -- --budget` runs it and writes budget/budget.json beside the
## program; tools/budget.py starts that and reads the result. It is run for a sign-off, not on every push.

const RUNS: int = 5
const TICKS: int = 600
const LIMIT_MS: float = 2.0
const STAGE: String = "fixture_ship"
const FILE: String = "budget.json"


## A simulation whose stage never ends and spawns nothing, at the hard numbers' caps.
static func simulation() -> Simulation:
	var data: SimData = DataLoader.stage_data(STAGE)
	data.stage = data.stage.duplicate(true)
	data.stage["caps"] = {"player": 100, "enemy": 200, "targets": 40}
	var first: Dictionary = (data.stage["timeline"] as Array)[0]
	first["t"] = 1000000000
	data.stage["timeline"] = [first]
	var sim: Simulation = Simulation.new(data, SimRng.new(1))
	sim.ship.shields = 1000000000
	return sim


## Tops every pool up to its cap: targets that sit still across the upper field and cannot be destroyed, the
## player's bullets rising from below them, enemy bullets drifting across above the ship.
static func fill(sim: Simulation) -> void:
	while sim.targets.has_room():
		var n: int = sim.targets.size()
		var target: SimTarget = SimTarget.new()
		target.type = "fighter"
		target.start_x = 16.0 + (n % 10) * 25.0
		target.start_y = 120.0 + (n / 10) * 24.0
		target.x = target.start_x
		target.y = target.start_y
		target.hp = 1000000000
		target.hp_max = target.hp
		target.hw = 6.0
		target.hh = 6.0
		target.path = {"curve": "line", "velocity": [0, 0]}
		sim.targets.add(target)
	while sim.player_bullets.has_room():
		var n: int = sim.player_bullets.size()
		var bullet: SimBullet = SimBullet.new()
		bullet.gun = "budget"
		bullet.x = 4.0 + (n % 50) * 5.0
		bullet.y = 40.0 + (n / 50) * 30.0
		bullet.vy = 0.5
		bullet.hh = 3.0
		bullet.launch()
		sim.player_bullets.add(bullet)
	while sim.enemy_bullets.has_room():
		var n: int = sim.enemy_bullets.size()
		var bullet: SimBullet = SimBullet.new()
		bullet.kind = "aim"
		bullet.x = 2.0 + (n % 100) * 2.5
		bullet.y = 60.0 + (n / 100) * 20.0
		bullet.vx = 0.25 if n % 2 == 0 else -0.25
		bullet.hw = 2.0
		bullet.hh = 2.0
		sim.enemy_bullets.add(bullet)


## Runs the test: { "runs", "ticks", "medians_ms" (one a run), "median_ms" (the median of those), "worst_ms",
## "limit_ms", "full" (every tick started with every pool full), "pass" }.
static func run(runs: int = RUNS, ticks: int = TICKS) -> Dictionary:
	var medians: Array[float] = []
	var worst: float = 0.0
	var full: bool = true
	for r: int in runs:
		var sim: Simulation = simulation()
		var times: Array[float] = []
		for t: int in ticks:
			fill(sim)
			full = full and sim.player_bullets.size() == 100 and sim.enemy_bullets.size() == 200 and sim.targets.size() == 40
			var input: int = SimInput.FIRE | (SimInput.LEFT if (t / 60) % 2 == 0 else SimInput.RIGHT)
			var before: int = Time.get_ticks_usec()
			sim.step(input)
			times.append((Time.get_ticks_usec() - before) / 1000.0)
		full = full and not sim.ended
		times.sort()
		medians.append(times[times.size() / 2])
		worst = maxf(worst, times[-1])
	medians.sort()
	var median: float = medians[medians.size() / 2] if not medians.is_empty() else 0.0
	return {"runs": runs, "ticks": ticks, "medians_ms": medians, "median_ms": median, "worst_ms": worst, "limit_ms": LIMIT_MS,
			"full": full, "pass": full and median < LIMIT_MS}


## Runs it, writes the result with the build's stamp, prints one line, and quits.
static func run_and_quit(tree: SceneTree) -> void:
	var result: Dictionary = run()
	result["build"] = Settings.build_stamp()
	result["from_source"] = Settings.from_source()
	var folder: String = Settings.out_dir("budget")
	DirAccess.make_dir_recursive_absolute(folder)
	var file: FileAccess = FileAccess.open(folder.path_join(FILE), FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify(result, " ") + "\n")
		file.close()
	print("BUDGET: %s median %.3f ms (limit %.1f), worst %.3f ms" % ["PASS" if result["pass"] else "FAIL", result["median_ms"], LIMIT_MS, result["worst_ms"]])
	tree.quit(0 if result["pass"] else 1)
