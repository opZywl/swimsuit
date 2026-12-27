import tempfile
from pathlib import Path

from glitch.media import VideoWriter
from glitch.sound import RATE, save_track

import cv2
import numpy as np

SKIN = (90, 120, 170)


def skin_frame(width, height, index=0):
    frame = np.full((height, width, 3), 12, np.uint8)
    cv2.circle(frame, (width // 2 + index % 9, height // 2), min(width, height) // 4, SKIN, -1)
    return frame


def make_clip(path, size=(160, 240), seconds=1.0, fps=25, tone=0.0):
    width, height = size
    with tempfile.TemporaryDirectory() as folder:
        track = Path(folder) / "track.wav"
        time = np.arange(round(seconds * RATE)) / RATE
        save_track(track, np.sin(2 * np.pi * 440 * time) * tone)
        writer = VideoWriter(path, size, fps, track)
        for index in range(round(seconds * fps)):
            writer.write(skin_frame(width, height, index))
        writer.close()
    return Path(path)
