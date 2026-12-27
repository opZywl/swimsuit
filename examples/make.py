import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from glitch.letters import FONT
from glitch.media import VideoWriter, ffmpeg
from glitch.sound import RATE, save_track

FPS = 25
SECONDS = 6
SIZE = (960, 540)


def unit(vector):
    vector = np.asarray(vector, np.float32)
    return vector / np.linalg.norm(vector)


def turn(yaw, pitch):
    sin_y, cos_y, sin_p, cos_p = np.sin(yaw), np.cos(yaw), np.sin(pitch), np.cos(pitch)
    around = np.array([[cos_y, 0, sin_y], [0, 1, 0], [-sin_y, 0, cos_y]])
    ahead = np.array([[1, 0, 0], [0, cos_p, -sin_p], [0, sin_p, cos_p]])
    return (around @ ahead).astype(np.float32)


def hit_sphere(origin, ray, center, radius):
    away = origin - center
    half = (away * ray).sum(-1)
    inside = half * half - (away * away).sum(-1) + radius * radius
    distance = -half - np.sqrt(np.maximum(inside, 0))
    return np.where((inside > 0) & (distance > 1e-3), distance, np.inf)


def hit_box(origin, ray, center, side, rotation):
    start = (origin - center) @ rotation
    slope = ray @ rotation
    slope = np.where(np.abs(slope) < 1e-6, 1e-6, slope)
    first, second = (-side - start) / slope, (side - start) / slope
    near, far = np.minimum(first, second), np.maximum(first, second)
    distance = near.max(-1)
    hit = (distance < far.min(-1)) & (distance > 1e-3)
    face = np.eye(3, dtype=np.float32)[near.argmax(-1)] * -np.sign(slope)
    return np.where(hit, distance, np.inf), face @ rotation.T


class Shapes:
    def __init__(self, size):
        width, height = size
        x, y = np.meshgrid(np.linspace(-1, 1, width, dtype=np.float32), np.linspace(1, -1, height, dtype=np.float32))
        ray = np.stack([x * width / height * 0.62, y * 0.62, np.ones_like(x)], -1)
        self.ray = ray / np.linalg.norm(ray, axis=-1, keepdims=True)
        self.eye = np.array([0, 0.3, -4.1], np.float32)
        self.light = unit((-0.75, 0.55, -0.6))
        self.across = unit(np.cross(self.light, (0.25, 1, 0)))

    def draw(self, moment):
        angle = 2 * np.pi * moment
        ball = np.array([1.3 + 0.15 * np.cos(angle), -0.12 + 0.4 * abs(np.sin(angle * 2)), 0.1], np.float32)
        cube = np.array([-1.3, 0.1 + 0.12 * np.sin(angle), 0.2], np.float32)
        rotation = turn(angle, 0.55 + 0.25 * np.sin(angle))

        def solids(origin, ray):
            box, face = hit_box(origin, ray, cube, 0.78, rotation)
            return hit_sphere(origin, ray, ball, 0.95), box, face

        round_hit, box_hit, face = solids(self.eye, self.ray)
        with np.errstate(divide="ignore"):
            floor = np.where(self.ray[..., 1] < 0, (-1.1 - self.eye[1]) / self.ray[..., 1], np.inf)
        wall = (2.6 - self.eye[2]) / self.ray[..., 2]
        choice = np.stack([round_hit, box_hit, floor, wall], -1)
        kind = choice.argmin(-1)
        distance = np.take_along_axis(choice, kind[..., None], -1)
        point = self.eye + self.ray * distance

        normal = np.zeros_like(point)
        normal[kind == 0] = ((point - ball) / 0.95)[kind == 0]
        normal[kind == 1] = face[kind == 1]
        normal[kind == 2] = (0, 1, 0)
        normal[kind == 3] = (0, 0, -1)

        first, second, _ = solids(point + normal * 1e-2, np.broadcast_to(self.light, point.shape))
        lit = np.isinf(first) & np.isinf(second)
        slats = np.abs(((point @ self.across) * 1.7 + moment * 2) % 1 - 0.5) * 2
        slats = np.clip((slats - 0.42) * 9, 0, 1)
        shade = np.maximum((normal * self.light).sum(-1), 0) * lit * slats
        tone = np.array([0.95, 0.9, 0.4, 0.34], np.float32)[kind]
        light = tone * (0.035 + 1.05 * shade)
        tint = np.array([1.0, 0.97, 0.95], np.float32)
        return (np.clip(light[..., None] * tint, 0, 1) ** (1 / 2.0) * 255).astype(np.uint8)


class Title:
    def __init__(self, size, text="SWIMSUIT.", font=FONT):
        width, height = size
        self.size = size
        picture = Image.new("L", size)
        points = round(height * 0.5)
        while ImageFont.truetype(str(font), points).getlength(text) > width * 0.84:
            points -= 2
        face = ImageFont.truetype(str(font), points)
        ImageDraw.Draw(picture).text((width / 2, height / 2), text, font=face, fill=255, anchor="mm")
        self.mask = np.asarray(picture)
        x, y = np.meshgrid(np.arange(width, dtype=np.float32), np.arange(height, dtype=np.float32))
        self.slope = (x + y * 0.35) / height

    def draw(self, moment):
        width, height = self.size
        zoom = 1.03 + 0.03 * np.sin(2 * np.pi * moment)
        matrix = cv2.getRotationMatrix2D((width / 2, height / 2), 0, zoom)
        mask = cv2.warpAffine(self.mask, matrix, self.size, flags=cv2.INTER_LINEAR).astype(np.float32) / 255
        slats = np.abs((self.slope * 7 - moment * 4) % 1 - 0.5) * 2
        slats = np.clip((slats - 0.3) * 8, 0, 1)
        light = 16 + 22 * slats + mask * (74 + 143 * slats)
        return cv2.merge([light.clip(0, 255).astype(np.uint8)] * 3)


def film(path, scene):
    moments = [index / (SECONDS * FPS) for index in range(SECONDS * FPS)]
    with tempfile.TemporaryDirectory() as folder, Pool(3) as pool:
        silence = Path(folder) / "silence.wav"
        save_track(silence, np.zeros(SECONDS * RATE))
        writer = VideoWriter(path, SIZE, FPS, silence, quality=20)
        for frame in pool.imap(scene.draw, moments, chunksize=4):
            writer.write(cv2.resize(frame, SIZE, interpolation=cv2.INTER_AREA))
        writer.close()


def beat(path, bars=8, tempo=112):
    step = 60 / tempo / 4
    count = bars * 16
    track = np.zeros(round(count * step * RATE) + RATE)
    rng = np.random.default_rng(12)

    def play(position, sound, volume):
        start = round(position * step * RATE)
        track[start : start + len(sound)] += sound * volume

    def tone(pitch, seconds, fall, shape=np.sin):
        time = np.arange(round(seconds * RATE)) / RATE
        return shape(2 * np.pi * pitch * time) * np.exp(-time * fall)

    time = np.arange(round(0.35 * RATE)) / RATE
    kick = np.sin(2 * np.pi * (48 * time + 9 * (1 - np.exp(-time * 34)))) * np.exp(-time * 9)
    hat = np.diff(rng.normal(0, 1, round(0.06 * RATE) + 1)) * np.exp(-np.arange(round(0.06 * RATE)) / RATE * 70)
    clap = rng.normal(0, 1, round(0.16 * RATE)) * np.exp(-np.arange(round(0.16 * RATE)) / RATE * 26)
    for position in range(count):
        bar, beat_step = divmod(position, 16)
        loud = bar % 4 >= 1
        if position % 32 == 0:
            for pitch in (110, 164.81, 220, 261.63):
                play(position, tone(pitch, step * 30, 0.5) * np.minimum(np.arange(round(step * 30 * RATE)) / RATE * 2, 1), 0.05)
        if loud and beat_step in (0, 4, 8, 12):
            play(position, kick, 0.85)
        if loud and beat_step in (4, 12):
            play(position, clap, 0.12)
        if loud and beat_step % 2 == 0:
            play(position, hat, 0.05 if beat_step % 4 else 0.03)
        if loud and beat_step in (0, 3, 6, 10, 14):
            note = (55, 55, 65.41, 49)[bar % 4]
            play(position, tone(note, step * 2.4, 7, lambda phase: np.tanh(2.2 * np.sin(phase))), 0.3)
    track = track[: round(count * step * RATE)]
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "beat.wav"
        save_track(source, track / np.abs(track).max() * 0.9)
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(source), "-b:a", "160k", str(path)], check=True)


if __name__ == "__main__":
    film(HERE / "shapes.mp4", Shapes((1200, 675)))
    film(HERE / "title.mp4", Title((1200, 675)))
    beat(HERE / "beat.mp3")
    print("Pronto: shapes.mp4, title.mp4 e beat.mp3")
