import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import combine
import swimsuit
from glitch import command
from glitch.media import Clip, MediaError, VideoWriter, draft_of, ffmpeg, fit, has_filter, probe, read_frames
from glitch.render import render
from glitch.sound import RATE, load_music, save_track
from tests.clips import make_clip, skin_frame

import cv2
import numpy as np


def read_all(path):
    capture = cv2.VideoCapture(str(path))
    frames = []
    while True:
        ok, frame = capture.read()
        if not ok:
            capture.release()
            return frames
        frames.append(frame)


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

    def test_colors_stay_the_same(self):
        colors = [(60, 60, 60), (200, 200, 200), (40, 40, 220), (40, 220, 40), (220, 40, 40), (90, 120, 170)]
        frame = np.repeat(np.array([colors], np.uint8), 120, axis=1).repeat(720, axis=0)
        silence = self.root / "silêncio.wav"
        save_track(silence, np.zeros(RATE))
        path = self.root / "cores.mp4"
        writer = VideoWriter(path, (720, 720), 25, silence)
        for _ in range(25):
            writer.write(frame)
        writer.close()
        again = next(read_frames(path, (720, 720), 25, 1))
        for index, color in enumerate(colors):
            np.testing.assert_allclose(again[360, index * 120 + 60], color, atol=2)
        self.assertIn("yuv420p(tv, bt709, progressive)", probe(path).details)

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


class FormatTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def make(self, name, *arguments):
        path = self.root / name
        subprocess.run([ffmpeg(), "-v", "error", "-y", *arguments, str(path)], check=True)
        return path

    def test_every_photo_format_works(self):
        for name in ("foto.jpg", "foto 100%03d.jpeg", "foto.png", "foto.webp"):
            path = self.root / name
            cv2.imencode(path.suffix, skin_frame(160, 240))[1].tofile(path)
            frames = list(read_frames(path, (160, 240), 30, 1))
            self.assertEqual(len(frames), 30, name)
            np.testing.assert_allclose(frames[-1], skin_frame(160, 240), atol=60)

    def test_no_frame_is_lost(self):
        clip = make_clip(self.root / "clipe.mp4")
        for seconds, count in ((0.03, 1), (0.05, 2), (1.017, 31)):
            output = self.root / f"{seconds}.mp4"
            render(clip, output, seconds=seconds, seed=5)
            self.assertEqual(len(read_all(output)), count)

    def test_short_music_covers_the_whole_result(self):
        song = self.make("musica.mp3", "-f", "lavfi", "-i", "sine=frequency=440:duration=2")
        self.assertAlmostEqual(len(load_music(song, 30)) / RATE, 30, delta=0.01)

    def test_wide_pixels_become_square(self):
        clip = self.make("dvd.mp4", "-f", "lavfi", "-i", "testsrc2=s=720x576:r=25:d=1", "-vf", "setsar=64/45", "-pix_fmt", "yuv420p")
        found = probe(clip)
        self.assertEqual((found.width, found.height), (1024, 576))
        self.assertEqual(next(read_frames(clip, (1024, 576), 25, 1)).shape, (576, 1024, 3))

    @unittest.skipUnless(has_filter("zscale"), "este FFmpeg não converte HDR")
    def test_phone_hdr_is_not_gray(self):
        for transfer in ("smpte2084", "arib-std-b67"):
            labels = f"setparams=range=tv:colorspace=bt2020nc:color_primaries=bt2020:color_trc={transfer}"
            clip = self.make(
                f"{transfer}.mp4", "-f", "lavfi", "-i", "color=c=0xC0C0C0:s=160x120:r=25:d=0.4",
                "-vf", f"scale=out_color_matrix=bt2020nc,format=yuv420p10le,{labels}",
            )
            self.assertIn(transfer, probe(clip).details)
            self.assertGreater(next(read_frames(clip, (160, 120), 25, 0.4)).mean(), 215, transfer)


class CommandTest(unittest.TestCase):
    def test_results_never_replace_each_other(self):
        with tempfile.TemporaryDirectory() as folder:
            first = command.reserve(folder, "praia")
            second = command.reserve(folder, "praia")
            os.replace(draft_of(first), first)
            third = command.reserve(folder, "praia")
            self.assertEqual([path.name for path in (first, second, third)], ["praia.mp4", "praia-2.mp4", "praia-3.mp4"])
            old = draft_of(second)
            os.utime(old, (1_000_000, 1_000_000))
            self.assertEqual(command.reserve(folder, "praia"), second)

    def test_output_accepts_a_name_or_a_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            self.assertEqual(command.choose_output(str(root), "praia"), root / "praia.mp4")
            self.assertEqual(command.choose_output(str(root / "novo" / "a"), "praia"), root / "novo" / "a.mp4")
            self.assertEqual(command.choose_output(str(root / "b.MOV"), "praia"), root / "b.mov")
            with self.assertRaisesRegex(MediaError, "Salve com o final"):
                command.choose_output(str(root / "c.webm"), "praia")
            with mock.patch.object(command, "RESULTS", root):
                self.assertLess(len(str(draft_of(command.choose_output(None, "x" * 300)))), 250)

    def test_dropped_names_with_symbols(self):
        with tempfile.TemporaryDirectory() as folder:
            names = [str(Path(folder).resolve() / name) for name in ("a&b.mp4", "c^d.mp4", "e f.mp4")]
            for name in names:
                Path(name).touch()
            line = f'C:\\WINDOWS\\system32\\cmd.exe /c ""C:\\meu projeto\\run.cmd" {names[0]} {names[1]} "{names[2]}""'
            self.assertEqual(swimsuit.dropped(line), names)
            self.assertEqual(swimsuit.dropped(line.replace("a&b", "outro")), [])
            self.assertEqual(swimsuit.dropped('"C:\\WINDOWS\\system32\\cmd.exe"'), [])

    def test_wrong_options_are_refused_in_portuguese(self):
        cases = {
            "--seconds nan": "número maior que zero", "--seconds inf": "número maior que zero", "--seconds -1": "número maior que zero",
            "--seed x": "número inteiro", "--s 1": "não conheço", "--open=1": "não aceita o valor", "--target x": "valor inválido",
        }
        for text, message in cases.items():
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors), self.assertRaises(SystemExit) as stop:
                swimsuit.effect(text.split())
            self.assertEqual(stop.exception.code, 2)
            self.assertIn(message, errors.getvalue())

    def test_cancel_stops_the_other_videos_and_leaves_nothing(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(command, "RESULTS", Path(folder)):
            screen = io.StringIO()
            with mock.patch.object(command, "render", side_effect=KeyboardInterrupt) as render_, contextlib.redirect_stdout(screen):
                self.assertEqual(swimsuit.effect(["a.mp4", "b.mp4"]), swimsuit.CANCELED)
            self.assertEqual(render_.call_count, 1)
            self.assertEqual(list(Path(folder).iterdir()), [])
            self.assertIn("Nada foi salvo", screen.getvalue())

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
