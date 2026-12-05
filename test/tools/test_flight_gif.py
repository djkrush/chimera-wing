"""tools/review/flight_gif.py: which frames it takes and how it joins them."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/review"))
import flight_gif


class FlightGif(unittest.TestCase):
    def test_the_ticks_run_from_first_to_last_by_step(self) -> None:
        self.assertEqual(flight_gif.ticks_between(10, 30, 8), [10, 18, 26])
        self.assertEqual(flight_gif.ticks_between(5, 5, 3), [5])
        for bad in ((5, 4, 1), (0, 9, 0), (-1, 9, 1)):
            with self.assertRaises(ValueError):
                flight_gif.ticks_between(*bad)

    def test_a_frame_shows_for_its_ticks_at_sixty_a_second(self) -> None:
        self.assertEqual(flight_gif.frame_time(6), 100)
        self.assertEqual(flight_gif.frame_time(12), 200)
        self.assertEqual(flight_gif.frame_time(1), 20, "a GIF cannot go faster")

    def test_it_joins_the_frames_in_order(self) -> None:
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            frames = []
            for i, color in enumerate(((200, 0, 0), (0, 200, 0), (0, 0, 200))):
                frames.append(Path(folder) / f"{i}.png")
                Image.new("RGB", (256, 224), color).save(frames[-1])
            flight_gif.join(frames, 6, Path(folder) / "out.gif")
            with Image.open(Path(folder) / "out.gif") as made:
                self.assertEqual((made.size, made.n_frames, made.info["duration"]), ((256, 224), 3, 100))

    def test_no_stage_is_refused(self) -> None:
        self.assertEqual(flight_gif.main(["no_such_stage", "--from", "1", "--to", "2", "--name", "x"]), 1)


if __name__ == "__main__":
    unittest.main()
