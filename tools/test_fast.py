"""The test command. Runs GUT on test folders and the Python tool tests under test/tools/, one run at a
time, and ends with one line to read: `RESULT: PASS|FAIL|HUNG in N s (...)` (exit code 0, 1 or 3).

  python tools/test_fast.py                     every folder but test/bots
  python tools/test_fast.py test/unit           the folders given (test/tools means the Python tests)
  python tools/test_fast.py --changed           the folders that guard what changed since --base (CHANGED_MAP)
  python tools/test_fast.py --full              every folder, then test/bots under its own 30-minute deadline
                                                (tools/test.sh and tools/test.cmd run this)

Rules it keeps (docs/process.md "Tests"):
  - one Godot at a time, and one test run at a time in this checkout: a second run says so and stops (the Python
    tests, which start no Godot, run beside it);
  - a 10-minute deadline (--deadline); past it everything is stopped and the result is HUNG. Never wrap it
    in `timeout`: every Godot and Python it starts dies with it (a Windows job object);
  - the project is imported first when a script, scene or asset changed since the last import (--import
    forces it), so Godot knows every class before GUT starts.
Logs go to tools/out/test_fast/ (not in git, hidden from Godot).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import godot_path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tools/out/test_fast"
ANSI = re.compile(r"\x1b\[[0-9;]*m")
DEADLINE = 600.0        # s for everything but the bot tests
BOT_DEADLINE = 1800.0   # s for test/bots, on its own clock
IMPORT_DEADLINE = 300.0
GUT_FOLDERS = ("test/unit", "test/integration", "test/replays")  # in run order; test/bots only with --full
PY_FOLDER = "test/tools"
BOT_FOLDER = "test/bots"

## --changed: a changed path that starts with the key calls for these folders. The first match wins, so
## longer keys come first. A path no key matches runs every folder (but the bots).
CHANGED_MAP: list[tuple[str, tuple[str, ...]]] = [
    ("docs/", ()),
    ("legacy/", ()),
    ("CHANGELOG.md", ()),
    ("Playtest Notes.md", ()),
    ("scripts/sim/", ("test/unit", "test/integration", "test/replays")),
    ("data/", ("test/unit", "test/integration", "test/replays", "test/tools")),
    ("assets/", ("test/unit", "test/tools")),
    ("scripts/view/", ("test/integration",)),
    ("scenes/", ("test/integration",)),
    ("tools/", ("test/tools",)),
    ("README.md", ("test/tools",)),
    ("CLAUDE.md", ("test/tools",)),
    ("test/unit/", ("test/unit",)),
    ("test/integration/", ("test/integration",)),
    ("test/replays/", ("test/replays",)),
    ("test/tools/", ("test/tools",)),
    ("test/bots/", ()),  # the bot tests run only with --full
]
EVERYTHING = GUT_FOLDERS + (PY_FOLDER,)

_JOB = None


def own_children() -> None:
    """Windows: this process joins a job object that kills everything in it when the runner ends, however it
    ends, so no Godot outlives a stopped test run."""
    global _JOB
    if os.name != "nt" or _JOB is not None:
        return
    import ctypes
    from ctypes import wintypes

    class Basic(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [("BasicLimitInformation", Basic), ("IoInfo", ctypes.c_uint64 * 6),
                    ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = wintypes.HANDLE
    k.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    k.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    k.GetCurrentProcess.restype = wintypes.HANDLE
    job = k.CreateJobObjectW(None, None)
    info = Extended()
    info.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if job and k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)) \
            and k.AssignProcessToJobObject(job, k.GetCurrentProcess()):
        _JOB = job
    else:
        print("warning: no job object; a stopped run may leave a Godot behind", flush=True)


def kill_tree(pid: int) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def take_lock():
    """The checkout's one test run: an OS lock on a file, dropped by the system when this process ends.
    None when another run holds it."""
    OUT.mkdir(parents=True, exist_ok=True)
    f = open(OUT / "run.lock", "a+b")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def run(cmd: list[str], log: Path, seconds: float) -> tuple[int | None, str]:
    """Runs a command with a deadline, its output to a log. (exit code, output); the code is None when the
    deadline stopped it."""
    with open(log, "w", encoding="utf-8", errors="replace") as f:
        proc = subprocess.Popen(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
        try:
            code = proc.wait(timeout=max(1.0, seconds))
        except subprocess.TimeoutExpired:
            kill_tree(proc.pid)
            proc.wait()
            code = None
    return code, ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))


def has_tests(folder: str, root: Path = ROOT) -> bool:
    pattern = "test_*.py" if folder == PY_FOLDER else "test_*.gd"
    return any((root / folder).rglob(pattern)) if (root / folder).is_dir() else False


def folders_for(changed: list[str]) -> list[str]:
    """The test folders a list of changed repository paths calls for, in run order. Pure."""
    want: set[str] = set()
    for path in changed:
        for key, folders in CHANGED_MAP:
            if path.startswith(key):
                want |= set(folders)
                break
        else:
            want |= set(EVERYTHING)
    return [f for f in EVERYTHING if f in want]


def changed_files(base: str) -> list[str]:
    """Paths that differ from `base` (committed since, or not committed), from the repository root."""
    def git(*args: str) -> list[str]:
        r = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        return [line for line in r.stdout.splitlines() if line.strip()] if r.returncode == 0 else []
    found = set(git("diff", "--name-only", f"{base}...HEAD")) | set(git("diff", "--name-only", "HEAD"))
    found |= set(git("ls-files", "--others", "--exclude-standard"))
    return sorted(f for f in found if not f.endswith((".uid", ".import")))


IMPORT_STAMP = OUT / "import_stamp"
IMPORTED = ("project.godot", "scripts", "scenes", "assets", "addons", "test")


def needs_import() -> bool:
    if not IMPORT_STAMP.exists() or not (ROOT / ".godot/global_script_class_cache.cfg").exists():
        return True
    since = IMPORT_STAMP.stat().st_mtime
    for name in IMPORTED:
        p = ROOT / name
        files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file() and f.suffix not in (".uid", ".import", ".py")]
        if any(f.stat().st_mtime > since for f in files):
            return True
    return False


def gut_summary(text: str) -> tuple[int, int, list[str]]:
    """(tests run, tests failing, the failure lines) from a GUT log."""
    tests = re.findall(r"^Tests\s+(\d+)", text, re.M)
    passing = re.findall(r"^Passing Tests\s+(\d+)", text, re.M)
    failing = re.findall(r"^Failing Tests\s+(\d+)", text, re.M)
    total = int(tests[-1]) if tests else 0
    failed = int(failing[-1]) if failing else (total - int(passing[-1]) if passing else 0)
    lines, script = [], ""
    for line in (text.split("= Run Summary", 1)[1] if "= Run Summary" in text else "").splitlines():
        if line.startswith("res://"):
            script = line.strip()
        elif line.startswith("- test"):
            lines.append(f"{script} {line.strip()}")
        elif "[Failed]" in line:
            lines.append("    " + line.strip())
    return total, failed, lines


def run_gut(name: str, folders: list[str], seconds: float) -> dict:
    """One Godot running GUT on some folders: {tests, failing, hung, lines}."""
    config = OUT / f"gut_{name}.json"
    config.write_text(json.dumps({"dirs": ["res://" + f for f in folders], "include_subdirs": True, "prefix": "test_",
                                  "suffix": ".gd", "log_level": 1, "should_exit": True, "hide_orphans": True,
                                  "pre_run_script": "res://test/fixtures/clean_slate.gd"}), encoding="utf-8")
    log = OUT / f"gut_{name}.log"
    code, text = run([godot_path.find(), "--headless", "--path", str(ROOT), "-s", "addons/gut/gut_cmdln.gd",
                      "-gconfig=" + config.as_posix(), "-gexit"], log, seconds)
    total, failed, lines = gut_summary(text)
    where = log.relative_to(ROOT).as_posix()
    if code is None:
        return {"tests": total, "failing": failed, "hung": True, "lines": lines + [f"GUT ({name}) was stopped at its deadline; log {where}"]}
    if total == 0 or (code != 0 and failed == 0):
        return {"tests": total, "failing": max(failed, 1), "hung": False,
                "lines": lines + [f"GUT ({name}) gave no clean result (exit code {code}); log {where}"] + text.splitlines()[-8:]}
    return {"tests": total, "failing": failed, "hung": False, "lines": lines}


def run_python(seconds: float) -> dict:
    """The Python tool tests in one process: {tests, ok, hung, lines}."""
    log = OUT / "python.log"
    code, text = run([sys.executable, "-m", "unittest", "discover", "-s", PY_FOLDER, "-p", "test_*.py"], log, seconds)
    m = re.search(r"^Ran (\d+) test", text, re.M)
    ran = int(m.group(1)) if m else 0
    if code is None:
        return {"tests": ran, "ok": False, "hung": True, "lines": ["the Python tests were stopped at the deadline; log " + log.relative_to(ROOT).as_posix()]}
    ok = code == 0 and ran > 0
    return {"tests": ran, "ok": ok, "hung": False, "lines": [] if ok else text.splitlines()[-60:]}


def result_line(verdict: str, seconds: float, gut_tests: int, gut_failing: int, py: dict | None, note: str = "") -> str:
    return (f"RESULT: {verdict} in {seconds:.0f} s ({gut_tests} GUT tests, {gut_failing} failing"
            + (f"; Python {py['tests']} tests {'OK' if py['ok'] else 'FAILED'}" if py is not None else "")
            + (f"; {note}" if note else "") + ")")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Run the tests; read the last line.")
    ap.add_argument("folders", nargs="*", help="test folders to run, e.g. test/unit test/tools")
    ap.add_argument("--changed", action="store_true", help="the folders that guard what changed since --base")
    ap.add_argument("--base", default="origin/develop", help="what --changed compares with (default origin/develop)")
    ap.add_argument("--full", action="store_true", help="every folder, and test/bots under its own deadline")
    ap.add_argument("--deadline", type=float, default=DEADLINE)
    ap.add_argument("--import", dest="force_import", action="store_true")
    a = ap.parse_args()
    began = time.time()
    own_children()
    lock = take_lock()
    if lock is None:
        print("RESULT: HUNG in 0 s (another test run is going in this checkout: wait for it, never run two)")
        return 3

    want = list(EVERYTHING)
    if a.folders:
        want = [f.replace("\\", "/").strip("/") for f in a.folders]
    elif a.changed:
        changed = changed_files(a.base)
        want = folders_for(changed)
        print(f"--changed: {len(changed)} files differ from {a.base}: {', '.join(want) or 'no test folder guards them'}", flush=True)
    bots = a.full and has_tests(BOT_FOLDER)
    skipped = [f for f in want if not has_tests(f)]
    want = [f for f in want if has_tests(f)]
    gut_folders = [f for f in want if f != PY_FOLDER]
    if not want and not bots:
        print(result_line("PASS", time.time() - began, 0, 0, None, "nothing to run"))
        return 0

    verdict_hung = False
    report: list[str] = []
    gut_tests = gut_failing = 0
    py = None

    def left() -> float:
        return a.deadline - (time.time() - began)

    if (gut_folders or bots) and (a.force_import or needs_import()):
        code, _ = run([godot_path.find(), "--headless", "--path", str(ROOT), "--import"], OUT / "import.log", IMPORT_DEADLINE)
        if code is None:
            print(f"RESULT: HUNG in {time.time() - began:.0f} s (Godot's import never finished: open the editor once and read its errors)")
            return 3
        IMPORT_STAMP.write_text(str(time.time()), encoding="utf-8")
        began = time.time()  # the deadline counts the tests, not the import

    # The Python tests start no Godot, so they run beside GUT's one Godot and not after it.
    python_run = None
    python_out: list[dict] = []
    if PY_FOLDER in want:
        print("Python: test/tools ...", flush=True)
        python_run = threading.Thread(target=lambda: python_out.append(run_python(left())))
        python_run.start()
    if gut_folders:
        print(f"GUT: {', '.join(gut_folders)} ...", flush=True)
        r = run_gut("main", gut_folders, left())
        gut_tests, gut_failing, verdict_hung = r["tests"], r["failing"], r["hung"]
        report += r["lines"]
        print(f"GUT: {r['tests']} tests, {r['failing']} failing ({time.time() - began:.0f} s)", flush=True)
    if python_run is not None:
        python_run.join()
        py = python_out[0]
        verdict_hung = verdict_hung or py["hung"]
        report += py["lines"]
        print(f"Python: {py['tests']} tests, {'OK' if py['ok'] else 'FAILED'} ({time.time() - began:.0f} s)", flush=True)
    if bots and not verdict_hung:
        print("GUT: test/bots (its own 30-minute deadline) ...", flush=True)
        r = run_gut("bots", [BOT_FOLDER], BOT_DEADLINE)
        gut_tests += r["tests"]
        gut_failing += r["failing"]
        verdict_hung = r["hung"]
        report += r["lines"]
        print(f"GUT bots: {r['tests']} tests, {r['failing']} failing", flush=True)

    for line in report:
        print(line)
    failed = gut_failing > 0 or (py is not None and not py["ok"])
    verdict = "HUNG" if verdict_hung else "FAIL" if failed else "PASS"
    note = "no tests yet in " + ", ".join(skipped) if skipped and a.folders else ""
    seconds = time.time() - began
    (OUT / "last_result.json").write_text(json.dumps({"result": verdict, "seconds": round(seconds), "gut_tests": gut_tests,
                                                      "gut_failing": gut_failing, "python": py, "args": sys.argv[1:],
                                                      "at": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1), encoding="utf-8")
    print(result_line(verdict, seconds, gut_tests, gut_failing, py, note), flush=True)
    return 3 if verdict_hung else 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
