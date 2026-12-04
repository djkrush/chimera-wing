"""The Retro Diffusion tool: the key comes only from the environment, nothing is spent without --yes, and the
key is never written out. The live service is never called here."""
import base64
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import rd

KEY = "rdpk-test-not-a-real-key"
ENV = {rd.KEY_VARIABLE: KEY}
REQUEST = {"prompt": "a ship", "prompt_style": "rd_lite__topdown", "width": 32, "height": 32, "num_images": 1, "seed": 1, "remove_bg": True}
PNG = base64.b64encode(b"\x89PNG\r\n\x1a\nfake").decode("ascii")


class Service:
    """Stands in for the network: records what was sent and answers like the service."""
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict, dict | None]] = []

    def __call__(self, method: str, url: str, headers: dict, body: bytes | None) -> dict:
        sent = json.loads(body.decode("utf-8")) if body else None
        self.calls.append((method, url, headers, sent))
        if url.endswith("/credits"):
            return {"credits": 4.5}
        if sent.get("check_cost"):
            return {"balance_cost": 0.05}
        return {"balance_cost": 0.05, "remaining_balance": 4.45, "base64_images": [PNG] * sent.get("num_images", 1)}


def run(argv: list[str], env: dict, service: Service) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = rd.main(argv, env, service)
    return code, out.getvalue()


class Rd(unittest.TestCase):
    def test_no_key_is_a_clear_refusal_and_nothing_is_sent(self) -> None:
        service = Service()
        code, text = run(["balance"], {}, service)
        self.assertEqual(code, 1)
        self.assertIn("RD_API_KEY", text)
        self.assertEqual(service.calls, [])

    def test_balance_and_estimate_are_free_requests(self) -> None:
        service = Service()
        with tempfile.TemporaryDirectory() as tmp:
            req = Path(tmp) / "take.json"
            req.write_text(json.dumps(REQUEST), encoding="utf-8")
            code, text = run(["estimate", str(req)], ENV, service)
        self.assertEqual((code, text), (0, "estimated cost: $0.05; balance: $4.50\n"))
        posts = [c for c in service.calls if c[0] == "POST"]
        self.assertEqual(len(posts), 1)
        self.assertTrue(posts[0][3]["check_cost"], "an estimate never asks for a picture")
        self.assertTrue(all(c[1].startswith("https://api.retrodiffusion.ai/v2/") for c in service.calls))
        self.assertTrue(all(c[2]["X-RD-Token"] == KEY for c in service.calls))

    def test_make_without_yes_sends_nothing(self) -> None:
        service = Service()
        with tempfile.TemporaryDirectory() as tmp:
            req = Path(tmp) / "take.json"
            req.write_text(json.dumps(REQUEST), encoding="utf-8")
            code, text = run(["make", str(req), "--out", str(Path(tmp) / "out")], ENV, service)
            self.assertEqual(code, 1)
            self.assertIn("nothing was sent", text)
            self.assertEqual(service.calls, [])
            self.assertFalse((Path(tmp) / "out").exists())

    def test_make_writes_the_pictures_and_a_record_without_the_key(self) -> None:
        service = Service()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            record = rd.make({**REQUEST, "num_images": 2}, out, "take", ENV, True, service, today="2026-12-03")
            self.assertEqual(record["files"], ["take_0.png", "take_1.png"])
            self.assertEqual((out / "take_0.png").read_bytes(), base64.b64decode(PNG))
            written = (out / "take.json").read_text(encoding="utf-8")
            self.assertNotIn(KEY, written)
            self.assertEqual(json.loads(written), {"request": {**REQUEST, "num_images": 2}, "files": ["take_0.png", "take_1.png"],
                                                   "cost": 0.05, "balance_after": 4.45, "date": "2026-12-03"})
        self.assertNotIn("check_cost", service.calls[0][3])
        self.assertNotIn(KEY, json.dumps(service.calls[0][3]), "the key travels in the header only")

    def test_a_request_with_missing_or_unknown_fields_is_refused_before_sending(self) -> None:
        service = Service()
        for bad in ({"prompt": "x"}, {**REQUEST, "rd_api_key": KEY}):
            with self.assertRaises(rd.RdError):
                rd.estimate(bad, ENV, service)
        self.assertEqual(service.calls, [])

    def test_an_unexpected_answer_names_its_fields(self) -> None:
        with self.assertRaisesRegex(rd.RdError, "has no cost; it has: price"):
            rd.estimate(REQUEST, ENV, lambda *a: {"price": 1})

    def test_the_key_is_read_from_the_environment_only(self) -> None:
        source = (ROOT / "tools/art/rd.py").read_text(encoding="utf-8")
        self.assertEqual(source.count("env.get(KEY_VARIABLE"), 1)
        self.assertNotIn("rdpk-", source.replace("keys start with rdpk-", ""))
        tracked = __import__("subprocess").run(["git", "grep", "-l", "-E", "rdpk-[A-Za-z0-9]{16,}"], cwd=ROOT, capture_output=True, text=True).stdout
        self.assertEqual(tracked.strip(), "", "no key in the repository")

    def test_the_request_in_git_is_rd_lite_and_complete(self) -> None:
        request = json.loads((ROOT / "tools/review/pages/phase-c-rd-take.json").read_text(encoding="utf-8"))
        self.assertEqual(rd.checked(request), request)
        self.assertTrue(request["prompt_style"].startswith("rd_lite__"), "RD Lite first")
        self.assertNotIn("pixel", request["prompt"].lower(), "the prompt describes the subject; the style does the rendering")


if __name__ == "__main__":
    unittest.main()
