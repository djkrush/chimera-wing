"""Retro Diffusion takes. This is the only tool in the project that can spend money.

  python tools/art/rd.py balance                              what is left on the account (free)
  python tools/art/rd.py estimate <request.json>              what a request would cost (free)
  python tools/art/rd.py make <request.json> --out <folder> --yes     make it (spends)
  python tools/art/rd.py fetch <task id> --out <folder> --name <name> save a job already paid for (free)
  python tools/art/rd.py recent                               the account's last jobs (free)

The key is read from the environment variable RD_API_KEY and from nowhere else: never a file, never an
argument, and it is never written out. `make` refuses without --yes, and a session passes --yes only after the
owner has seen the cost and the balance on an approval page and agreed (docs/process.md "Approval pages").
RD Lite first; RD Core or RD Pro only where a picture falls short.

A request:
  { "prompt": "...", "prompt_style": "rd_lite__topdown", "width": 32, "height": 32,
    "num_images": 1, "seed": 1, "remove_bg": true }
The prompt describes the subject only; the style does the rendering. "reference_files" (a list of pictures in
the repository, for a style that takes them: RD Core and RD Pro) are sent as the service's "reference_images";
the record keeps the file names, not the pictures.

`make` writes <folder>/<name>_<n>.png as the service returned it and <folder>/<name>.json, the record: the
request, the cost, the balance afterward and the date. The picture then goes through tools/art/snes_convert.py.

The service: https://api.retrodiffusion.ai/v2, the key in the X-RD-Token header. POST /inferences with
"check_cost" answers with the cost; without it, it answers with a task id, which is printed at once and then
polled (GET /inferences/tasks/<id>) until the job has succeeded or failed. **A job that was accepted is paid
for: it is never sent again.** If polling is cut off, `fetch <task id>` saves it at no cost; `recent` lists
the account's jobs if the id was lost. Pictures come inline or as short-lived links; the links are renewed
from GET /inferences/requests/<id> for the 24 hours the service keeps a job's pictures. Checked against the
live service on 2026-12-04.
"""
import argparse
import base64
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.retrodiffusion.ai/v2"
KEY_VARIABLE = "RD_API_KEY"
REQUEST_FIELDS = ("prompt", "prompt_style", "width", "height", "num_images", "seed", "remove_bg", "reference_files")
ROOT = Path(__file__).resolve().parents[2]
# The longest side each model draws, read from the service's style list (GET /styles/selector) on 2026-12-04. The
# cost check does not refuse a picture that is too large, so this tool does, before anything is sent.
LONGEST = {"rd_lite__": 512, "rd_core__": 512, "rd_pro__": 256}
REQUIRED = ("prompt", "prompt_style", "width", "height")
COST_KEYS = ("balance_cost", "cost", "credit_cost")
BALANCE_KEYS = ("remaining_balance", "balance", "credits", "remaining_credits")
IMAGE_KEYS = ("base64_images", "images")


class RdError(RuntimeError):
    """Something that stops a Retro Diffusion request; the message says what."""


def key_from(env: dict[str, str]) -> str:
    key = env.get(KEY_VARIABLE, "").strip()
    if not key:
        raise RdError(f"no Retro Diffusion key: set the environment variable {KEY_VARIABLE} (keys start with rdpk-) "
                      "and start a new session. The key is never kept in a file here")
    return key


def http(method: str, url: str, headers: dict[str, str], body: bytes | None) -> dict:
    """The one place that talks to the network. Tests put their own function in its place."""
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=180) as answer:
            return json.loads(answer.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RdError(f"the service answered {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from None
    except urllib.error.URLError as e:
        raise RdError(f"the service could not be reached: {e.reason}") from None


def first(answer: dict, keys: tuple[str, ...], what: str):
    for k in keys:
        if k in answer:
            return answer[k]
    raise RdError(f"the service's answer has no {what}; it has: {', '.join(sorted(answer)) or 'nothing'}")


def checked(request: dict) -> dict:
    """A request with only the known fields, or an error naming what is wrong."""
    missing = [f for f in REQUIRED if f not in request]
    unknown = [f for f in request if f not in REQUEST_FIELDS]
    if missing or unknown:
        raise RdError("the request " + "; ".join(([f"lacks {', '.join(missing)}"] if missing else [])
                                                 + ([f"has unknown fields {', '.join(unknown)}"] if unknown else [])))
    for model, longest in LONGEST.items():
        if str(request["prompt_style"]).startswith(model) and max(int(request["width"]), int(request["height"])) > longest:
            raise RdError(f"{request['prompt_style']} draws at most {longest} pixels a side; the request asks for "
                          f"{request['width']} x {request['height']}")
    return {f: request[f] for f in REQUEST_FIELDS if f in request}


def sendable(asked: dict, root: Path = ROOT) -> dict:
    """A checked request as the service takes it: each reference file read and sent as base64."""
    out = {k: v for k, v in asked.items() if k != "reference_files"}
    files = asked.get("reference_files") or []
    missing = [f for f in files if not (root / f).is_file()]
    if missing:
        raise RdError("no such reference file: " + ", ".join(missing))
    if files:
        out["reference_images"] = [base64.b64encode((root / f).read_bytes()).decode("ascii") for f in files]
    return out


def headers(key: str) -> dict[str, str]:
    return {"X-RD-Token": key, "Content-Type": "application/json", "User-Agent": "rd-take-tool"}


def balance(env: dict[str, str], send=http) -> float:
    return float(first(send("GET", API + "/inferences/credits", headers(key_from(env)), None), BALANCE_KEYS, "balance"))


def estimate(request: dict, env: dict[str, str], send=http) -> float:
    body = json.dumps({**sendable(checked(request)), "check_cost": True}).encode("utf-8")
    return float(first(send("POST", API + "/inferences", headers(key_from(env)), body), COST_KEYS, "cost"))


def download(url: str) -> bytes:
    """A picture from one of the service's links (no key is sent). Tests put their own function in its place."""
    with urllib.request.urlopen(url, timeout=120) as answer:
        return answer.read()


def poll(task_id: str, key: str, send=http, wait=time.sleep, tries: int = 150) -> dict:
    """Waits for an accepted job and returns its result. Never sends the job again."""
    for _ in range(tries):
        wait(2)
        task = send("GET", f"{API}/inferences/tasks/{task_id}", headers(key), None)
        if task.get("status") == "succeeded":
            return task.get("result") or {}
        if task.get("status") == "failed":
            raise RdError(f"job {task_id} failed: {json.dumps(task.get('error'))[:300]}")
    raise RdError(f"job {task_id} is still running; it is paid for, so do not make it again: "
                  f"python tools/art/rd.py fetch {task_id} --out <folder> --name <name>")


def pictures(result: dict, task_id: str | None, key: str, send=http, get=download) -> list[bytes]:
    """A finished job's pictures: inline, or from its links, or from links renewed by the service's log."""
    inline = result.get("base64_images") or []
    if inline:
        return [base64.b64decode(image.split(",", 1)[-1]) for image in inline]
    urls = list(result.get("output_urls") or [])
    if not urls and task_id:
        log = send("GET", f"{API}/inferences/requests/{task_id}", headers(key), None)
        urls = [o["url"] for o in sorted(log.get("outputs") or [], key=lambda o: o.get("position", 0)) if o.get("url")]
    if not urls:
        raise RdError(f"the job's answer has no pictures; it has: {', '.join(sorted(result)) or 'nothing'}")
    return [get(url) for url in urls]


def record_job(result: dict, blobs: list[bytes], out: Path, name: str, asked: dict | None, task_id: str | None,
               today: str | None) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for i, blob in enumerate(blobs):
        (out / f"{name}_{i}.png").write_bytes(blob)
        files.append(f"{name}_{i}.png")
    record = {"request": asked, "task_id": task_id, "files": files,
              "cost": next((result[k] for k in COST_KEYS if k in result), None),
              "balance_after": next((result[k] for k in BALANCE_KEYS if k in result), None),
              "date": today or datetime.date.today().isoformat()}
    (out / f"{name}.json").write_bytes((json.dumps(record, indent=1) + "\n").encode("utf-8"))
    return record


def make(request: dict, out: Path, name: str, env: dict[str, str], yes: bool, send=http, today: str | None = None,
         get=download, wait=time.sleep) -> dict:
    """Makes the pictures and writes them with their record. Returns the record. Sends nothing without `yes`."""
    if not yes:
        raise RdError("this spends money: nothing was sent. Pass --yes only after the owner has agreed to the cost")
    asked, key = checked(request), key_from(env)
    answer = send("POST", API + "/inferences", headers(key), json.dumps(sendable(asked)).encode("utf-8"))
    task_id = answer.get("task_id")
    if task_id:                                    # accepted and paid for: say so before anything can go wrong
        print(f"task {task_id} accepted; if this stops, save it with: python tools/art/rd.py fetch {task_id} --out {out} --name {name}", flush=True)
        answer = poll(task_id, key, send, wait)
    return record_job(answer, pictures(answer, task_id or answer.get("request_id"), key, send, get), out, name, asked, task_id, today)


def fetch(task_id: str, out: Path, name: str, env: dict[str, str], send=http, today: str | None = None,
          get=download, wait=time.sleep) -> dict:
    """Saves a job that is already paid for. Costs nothing."""
    key = key_from(env)
    result = poll(task_id, key, send, wait)
    return record_job(result, pictures(result, task_id, key, send, get), out, name, None, task_id, today)


def recent(env: dict[str, str], send=http, count: int = 10) -> list[str]:
    jobs = send("GET", f"{API}/inferences/requests?limit={count}", headers(key_from(env)), None).get("items", [])
    return [f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(j.get('created_at', 0)))}  {j.get('request_id')}  "
            f"{j.get('status', '')}  ${j.get('balance_cost') or 0}  {(j.get('request') or {}).get('prompt_style', '')}" for j in jobs]


def main(argv: list[str] | None = None, env: dict[str, str] | None = None, send=http) -> int:
    env = dict(os.environ) if env is None else env
    ap = argparse.ArgumentParser(description="Retro Diffusion: balance, estimate, make.")
    sub = ap.add_subparsers(dest="what", required=True)
    sub.add_parser("balance")
    est = sub.add_parser("estimate")
    est.add_argument("request", type=Path)
    mk = sub.add_parser("make")
    mk.add_argument("request", type=Path)
    mk.add_argument("--out", type=Path, required=True)
    mk.add_argument("--yes", action="store_true", help="the owner has agreed to the cost")
    ft = sub.add_parser("fetch")
    ft.add_argument("task_id")
    ft.add_argument("--out", type=Path, required=True)
    ft.add_argument("--name", required=True)
    sub.add_parser("recent")
    a = ap.parse_args(argv)
    try:
        if a.what == "balance":
            print(f"balance: ${balance(env, send):.2f}")
            return 0
        if a.what == "recent":
            print("\n".join(recent(env, send)) or "no jobs")
            return 0
        if a.what == "fetch":
            record = fetch(a.task_id, a.out, a.name, env, send)
            print(f"{len(record['files'])} pictures in {a.out}; cost {record['cost']}")
            return 0
        request = json.loads(a.request.read_text(encoding="utf-8"))
        if a.what == "estimate":
            print(f"estimated cost: ${estimate(request, env, send):.2f}; balance: ${balance(env, send):.2f}")
            return 0
        record = make(request, a.out, a.request.stem, env, a.yes, send)
        print(f"{len(record['files'])} pictures in {a.out}; cost {record['cost']}; balance after: {record['balance_after']}")
        return 0
    except RdError as e:
        print(f"Retro Diffusion: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
