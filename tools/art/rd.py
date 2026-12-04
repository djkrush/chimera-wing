"""Retro Diffusion takes. This is the only tool in the project that can spend money.

  python tools/art/rd.py balance                              what is left on the account (free)
  python tools/art/rd.py estimate <request.json>              what a request would cost (free)
  python tools/art/rd.py make <request.json> --out <folder> --yes     make it (spends)

The key is read from the environment variable RD_API_KEY and from nowhere else: never a file, never an
argument, and it is never written out. `make` refuses without --yes, and a session passes --yes only after the
owner has seen the cost and the balance on an approval page and agreed (docs/process.md "Approval pages").
RD Lite first; RD Core or RD Pro only where a picture falls short.

A request:
  { "prompt": "...", "prompt_style": "rd_lite__topdown", "width": 32, "height": 32,
    "num_images": 1, "seed": 1, "remove_bg": true }
The prompt describes the subject only; the style does the rendering.

`make` writes <folder>/<name>_<n>.png as the service returned it and <folder>/<name>.json, the record: the
request, the cost, the balance afterward and the date. The picture then goes through tools/art/snes_convert.py.

The service: https://api.retrodiffusion.ai/v2 (POST /inferences, with "check_cost" for an estimate; GET
/inferences/credits), the key in the X-RD-Token header. The names of the fields in its answers are read
tolerantly (COST_KEYS, BALANCE_KEYS) and were not yet checked against a live answer when this was written:
the first real use prints the answer's field names if one is missing.
"""
import argparse
import base64
import datetime
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.retrodiffusion.ai/v2"
KEY_VARIABLE = "RD_API_KEY"
REQUEST_FIELDS = ("prompt", "prompt_style", "width", "height", "num_images", "seed", "remove_bg")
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
    return {f: request[f] for f in REQUEST_FIELDS if f in request}


def headers(key: str) -> dict[str, str]:
    return {"X-RD-Token": key, "Content-Type": "application/json", "User-Agent": "rd-take-tool"}


def balance(env: dict[str, str], send=http) -> float:
    return float(first(send("GET", API + "/inferences/credits", headers(key_from(env)), None), BALANCE_KEYS, "balance"))


def estimate(request: dict, env: dict[str, str], send=http) -> float:
    body = json.dumps({**checked(request), "check_cost": True}).encode("utf-8")
    return float(first(send("POST", API + "/inferences", headers(key_from(env)), body), COST_KEYS, "cost"))


def make(request: dict, out: Path, name: str, env: dict[str, str], yes: bool, send=http, today: str | None = None) -> dict:
    """Makes the pictures and writes them with their record. Returns the record. Sends nothing without `yes`."""
    if not yes:
        raise RdError("this spends money: nothing was sent. Pass --yes only after the owner has agreed to the cost")
    asked = checked(request)
    answer = send("POST", API + "/inferences", headers(key_from(env)), json.dumps(asked).encode("utf-8"))
    images = first(answer, IMAGE_KEYS, "pictures")
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for i, image in enumerate(images):
        target = out / f"{name}_{i}.png"
        target.write_bytes(base64.b64decode(image.split(",", 1)[-1]))
        files.append(target.name)
    record = {"request": asked, "files": files, "cost": first(answer, COST_KEYS, "cost"),
              "balance_after": next((answer[k] for k in BALANCE_KEYS if k in answer), None),
              "date": today or datetime.date.today().isoformat()}
    (out / f"{name}.json").write_bytes((json.dumps(record, indent=1) + "\n").encode("utf-8"))
    return record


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
    a = ap.parse_args(argv)
    try:
        if a.what == "balance":
            print(f"balance: ${balance(env, send):.2f}")
            return 0
        request = json.loads(a.request.read_text(encoding="utf-8"))
        if a.what == "estimate":
            print(f"estimated cost: ${estimate(request, env, send):.2f}; balance: ${balance(env, send):.2f}")
            return 0
        record = make(request, a.out, a.request.stem, env, a.yes, send)
        print(f"{len(record['files'])} pictures in {a.out}; cost ${float(record['cost']):.2f}; balance after: {record['balance_after']}")
        return 0
    except RdError as e:
        print(f"Retro Diffusion: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
