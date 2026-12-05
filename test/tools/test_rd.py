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
    """Stands in for the network: records what was sent and answers as the live service does (a job is
    accepted with a task id, then polled; pictures come inline, as links, or from the request log)."""
    def __init__(self, inline: bool = True, polls: int = 2) -> None:
        self.calls: list[tuple[str, str, dict, dict | None]] = []
        self.inline, self.polls, self.asked = inline, polls, 1

    def __call__(self, method: str, url: str, headers: dict, body: bytes | None) -> dict:
        sent = json.loads(body.decode("utf-8")) if body else None
        self.calls.append((method, url, headers, sent))
        if url.endswith("/credits"):
            return {"credits": 4.5}
        if "/inferences/tasks/" in url:
            self.polls -= 1
            if self.polls > 0:
                return {"status": "running"}
            result = {"balance_cost": 0.05 * self.asked, "remaining_balance": 4.45}
            result["base64_images" if self.inline else "output_urls"] = ([PNG] if self.inline else ["https://files/x.png"]) * self.asked
            return {"status": "succeeded", "result": result}
        if "/inferences/requests/" in url:
            return {"outputs": [{"position": 1, "url": "https://files/b.png"}, {"position": 0, "url": "https://files/a.png"}]}
        if url.endswith("/inferences/requests?limit=10"):
            return {"items": [{"request_id": "job-1", "status": "succeeded", "balance_cost": 0.2, "created_at": 0,
                               "request": {"prompt_style": "rd_lite__topdown"}}]}
        if sent.get("check_cost"):
            return {"balance_cost": 0.05}
        self.asked = sent.get("num_images", 1)
        return {"task_id": "job-1", "status": "queued", "message": "accepted", "request_id": "job-1"}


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

    def test_make_sends_the_job_once_polls_it_and_writes_a_record_without_the_key(self) -> None:
        service = Service()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                record = rd.make({**REQUEST, "num_images": 2}, out, "take", ENV, True, service, today="2026-12-04", wait=lambda s: None)
            self.assertIn("task job-1 accepted", said.getvalue(), "the id is printed before anything can go wrong")
            self.assertEqual(record["files"], ["take_0.png", "take_1.png"])
            self.assertEqual((out / "take_0.png").read_bytes(), base64.b64decode(PNG))
            written = (out / "take.json").read_text(encoding="utf-8")
            self.assertNotIn(KEY, written)
            self.assertEqual(json.loads(written), {"request": {**REQUEST, "num_images": 2}, "task_id": "job-1", "files": ["take_0.png", "take_1.png"],
                                                   "cost": 0.1, "balance_after": 4.45, "date": "2026-12-04"})
        posts = [c for c in service.calls if c[0] == "POST"]
        self.assertEqual(len(posts), 1, "a paid job is sent exactly once")
        self.assertNotIn("check_cost", posts[0][3])
        self.assertNotIn(KEY, json.dumps(posts[0][3]), "the key travels in the header only")
        self.assertEqual(sum(1 for c in service.calls if "/inferences/tasks/job-1" in c[1]), 2)

    def test_pictures_given_as_links_are_downloaded_without_the_key(self) -> None:
        service = Service(inline=False)
        got: list[str] = []
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            record = rd.make(REQUEST, Path(tmp), "take", ENV, True, service, wait=lambda s: None,
                             get=lambda url: got.append(url) or b"png")
            self.assertEqual((Path(tmp) / "take_0.png").read_bytes(), b"png")
        self.assertEqual(got, ["https://files/x.png"])
        self.assertEqual(record["cost"], 0.05)

    def test_fetch_saves_a_paid_job_and_sends_no_new_one(self) -> None:
        service = Service(polls=1)
        with tempfile.TemporaryDirectory() as tmp:
            record = rd.fetch("job-1", Path(tmp), "take", ENV, service, today="2026-12-04", wait=lambda s: None)
            self.assertEqual(record["files"], ["take_0.png"])
            self.assertIsNone(record["request"])
        self.assertEqual([c[0] for c in service.calls], ["GET"])

    def test_links_are_renewed_from_the_request_log_in_order(self) -> None:
        got: list[str] = []
        rd.pictures({}, "job-1", KEY, Service(), lambda url: got.append(url) or b"")
        self.assertEqual(got, ["https://files/a.png", "https://files/b.png"])

    def test_a_job_that_fails_or_never_ends_is_reported_and_never_resent(self) -> None:
        with self.assertRaisesRegex(rd.RdError, "failed"):
            rd.poll("job-1", KEY, lambda *a: {"status": "failed", "error": {"why": "x"}}, wait=lambda s: None)
        service = Service(polls=99)
        with self.assertRaisesRegex(rd.RdError, "do not make it again.*fetch job-1"):
            rd.poll("job-1", KEY, service, wait=lambda s: None, tries=3)
        self.assertTrue(all(c[0] == "GET" for c in service.calls))

    def test_recent_lists_the_accounts_jobs(self) -> None:
        code, text = run(["recent"], ENV, Service())
        self.assertEqual(code, 0)
        self.assertIn("job-1  succeeded  $0.2  rd_lite__topdown", text)

    def test_a_request_with_missing_or_unknown_fields_is_refused_before_sending(self) -> None:
        service = Service()
        for bad in ({"prompt": "x"}, {**REQUEST, "rd_api_key": KEY}):
            with self.assertRaises(rd.RdError):
                rd.estimate(bad, ENV, service)
        self.assertEqual(service.calls, [])

    def test_a_picture_larger_than_the_model_draws_is_refused_before_sending(self) -> None:
        service = Service()
        with self.assertRaisesRegex(rd.RdError, "at most 256 pixels"):
            rd.estimate({**REQUEST, "prompt_style": "rd_pro__topdown", "width": 160, "height": 480}, ENV, service)
        self.assertEqual(service.calls, [])
        rd.estimate({**REQUEST, "prompt_style": "rd_core__topdown", "width": 160, "height": 480}, ENV, service)
        self.assertEqual(len(service.calls), 1)

    def test_reference_files_are_sent_as_pictures_and_recorded_as_names(self) -> None:
        service = Service()
        asked = {**REQUEST, "reference_files": ["tools/art/bought/boss_hull/boss_hull_b_2.png"]}
        rd.estimate(asked, ENV, service)
        sent = service.calls[0][3]
        self.assertNotIn("reference_files", sent)
        self.assertEqual(len(sent["reference_images"]), 1)
        self.assertTrue(sent["reference_images"][0].startswith("iVBOR"), "a PNG, as base64")
        with self.assertRaisesRegex(rd.RdError, "no such reference file"):
            rd.estimate({**REQUEST, "reference_files": ["nowhere.png"]}, ENV, service)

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
