import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import combine
from glitch import command
from glitch.media import Clip, MediaError, fit, probe
from glitch.render import render
from glitch.sound import load_music
from tests.clips import make_clip

import cv2
import numpy as np


class RenderTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name) / "vídeos de ação & 100%"
        self.root.mkdir()
        self.clip = make_clip(self.root / "clipe é bom.mp4", tone=0.5)

    def tearDown(self):
        self.folder.cleanup()

    def test_short_clip_is_repeated_until_the_end(self):
        output = self.root / "saída.mp4"
        seen = []
        result = render(self.clip, output, seconds=2.5, seed=1, progress=lambda done, total: seen.append((done, total)))
        made = probe(output)
        self.assertEqual((made.width, made.height), (160, 240))
        self.assertAlmostEqual(made.seconds, 2.5, delta=0.1)
        self.assertEqual(seen[-1], (75, 75))
        self.assertEqual(result.seed, 1)
        self.assertGreater(np.abs(load_music(output, 2.5)).max(), 0.1)
        self.assertEqual([path.name for path in self.root.glob("*.part*")], [])

    def test_same_seed_gives_the_same_video(self):
        videos = []
        for name in ("a.mp4", "b.mp4"):
            render(self.clip, self.root / name, seconds=1, seed=9)
            capture = cv2.VideoCapture(str(self.root / name))
            videos.append(np.stack([capture.read()[1] for _ in range(20)]))
            capture.release()
        np.testing.assert_array_equal(*videos)

    def test_music_plays_in_the_background(self):
        output = self.root / "com som.mp4"
        render(self.clip, output, seconds=1.5, seed=2, music=self.clip)
        self.assertGreater(np.abs(load_music(output, 1.5)[:8000]).max(), 0.3)

    def test_ready_renders_are_joined(self):
        frames = self.root / "frames"
        frames.mkdir()
        for index in range(1, 6):
            cv2.imencode(".png", np.full((120, 80, 3), 255, np.uint8))[1].tofile(frames / f"frame-{index:04d}.png")
        output = self.root / "junto.mp4"
        render(None, output, seconds=2, seed=3, base=self.clip, letters=frames)
        capture = cv2.VideoCapture(str(output))
        means = [capture.read()[1].mean() for _ in range(60)]
        capture.release()
        self.assertGreater(max(means), 240)
        self.assertLess(min(means), 90)

    def test_errors_are_clear_and_leave_nothing_behind(self):
        text = self.root / "texto.mp4"
        text.write_text("isto não é um vídeo", encoding="utf-8")
        output = self.root / "erro.mp4"
        cases = [
            (self.root / "falta.mp4", output, "Não achei o vídeo"),
            (text, output, "Não consegui ler este arquivo como vídeo"),
            (self.clip, self.clip, "mesmo nome"),
        ]
        for video, target, message in cases:
            with self.assertRaisesRegex(MediaError, message):
                render(video, target, seconds=1)
        with self.assertRaisesRegex(MediaError, "som"):
            render(self.clip, output, seconds=1, music=text)
        self.assertFalse(output.exists())
        self.assertGreater(self.clip.stat().st_size, 1000)

    def test_stopping_halfway_leaves_nothing_behind(self):
        def stop(done, total):
            if done == 10:
                raise KeyboardInterrupt

        output = self.root / "parou.mp4"
        with self.assertRaises(KeyboardInterrupt):
            render(self.clip, output, seconds=1, progress=stop)
        self.assertEqual([path.name for path in self.root.glob("parou*")], [])

    def test_size_never_grows_and_is_always_even(self):
        self.assertEqual(fit(Clip(Path(), 2160, 4096, 1), 720), (720, 1366))
        self.assertEqual(fit(Clip(Path(), 1920, 1080, 1), 720), (1280, 720))
        self.assertEqual(fit(Clip(Path(), 321, 181, 1), 720), (320, 180))


class CommandTest(unittest.TestCase):
    def test_results_never_replace_each_other(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(command, "RESULTS", Path(folder)):
            names = []
            for _ in range(3):
                path = command.free_name("praia")
                path.touch()
                names.append(path.name)
        self.assertEqual(names, ["praia.mp4", "praia-2.mp4", "praia-3.mp4"])

    def test_newest_renders_are_chosen(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertEqual(combine.find_base(root), root / "renders" / "touchdesigner.mp4")
            for age, name in ((200, "output.mp4"), (100, "output.mov")):
                (root / name).touch()
                os.utime(root / name, (1_000_000 - age, 1_000_000 - age))
            self.assertEqual(combine.find_base(root).name, "output.mov")
            frames = root / "ascii" / "frames"
            frames.mkdir(parents=True)
            video = root / "ascii" / "glitch_output.mp4"
            self.assertEqual(combine.find_letters(root), video)
            (frames / "frame-0001.png").touch()
            self.assertEqual(combine.find_letters(root), frames)
            video.touch()
            os.utime(video, (2_000_000_000, 2_000_000_000))
            self.assertEqual(combine.find_letters(root), video)


if __name__ == "__main__":
    unittest.main()
