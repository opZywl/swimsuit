import unittest

import numpy as np

from glitch.displacement import Displacement
from glitch.letters import Letters
from tests.clips import skin_frame


class PictureTest(unittest.TestCase):
    def test_displacement_moves_the_picture(self):
        frame = skin_frame(180, 320)
        moved = Displacement((180, 320), 30, np.random.default_rng(1))(frame, np.float64(0.8))
        self.assertEqual(moved.shape, frame.shape)
        self.assertEqual(moved.dtype, np.uint8)
        self.assertGreater(np.abs(moved.astype(int) - frame).mean(), 1)

    def test_same_seed_gives_the_same_picture(self):
        frame = skin_frame(180, 320)
        pictures = []
        for _ in range(2):
            displace = Displacement((180, 320), 30, np.random.default_rng(7))
            pictures.append([displace(frame, 0.5) for _ in range(5)][-1])
        np.testing.assert_array_equal(*pictures)

    def test_wide_and_tiny_pictures_work(self):
        for size in ((640, 90), (64, 64), (2, 2), (90, 640)):
            frame = skin_frame(*size)
            rng = np.random.default_rng(3)
            self.assertEqual(Displacement(size, 30, rng)(frame, 1.0).shape, frame.shape)
            self.assertEqual(Letters(size, rng)(frame).shape, frame.shape)

    def test_letters_stay_on_the_skin(self):
        frame = skin_frame(720, 1280)
        drawn = Letters((720, 1280), np.random.default_rng(4), "skin")(frame)
        self.assertGreater(drawn[500:780, 220:500].mean(), 20)
        self.assertEqual(drawn[:300].max(), 0)

    def test_letters_use_the_edges_when_there_is_no_skin(self):
        frame = np.zeros((720, 720, 3), np.uint8)
        frame[200:500, 200:500] = (255, 40, 40)
        rng = np.random.default_rng(5)
        self.assertEqual(Letters((720, 720), rng, "skin")(frame).max(), 0)
        drawn = Letters((720, 720), rng, "auto")(frame)
        self.assertGreater(drawn[180:240].mean(), 5)
        self.assertEqual(drawn[300:400, 300:400].max(), 0)


if __name__ == "__main__":
    unittest.main()
