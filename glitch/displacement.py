import cv2
import numpy as np


def smoothstep(low, high, value):
    ratio = np.clip((value - low) / (high - low), 0, 1)
    return ratio * ratio * (3 - 2 * ratio)


class Drift:
    def __init__(self, rng, shape, size, period):
        self.rng = rng
        self.shape = shape
        self.size = size
        self.period = period
        self.phase = float(rng.uniform(0, 1))
        self.now = self.field()
        self.next = self.field()

    def field(self):
        points = self.rng.random(self.shape).astype(np.float32)
        return cv2.resize(points, self.size, interpolation=cv2.INTER_CUBIC)

    def step(self, seconds):
        self.phase += seconds / self.period
        while self.phase >= 1:
            self.phase -= 1
            self.now, self.next = self.next, self.field()
        blend = self.phase * self.phase * (3 - 2 * self.phase)
        return cv2.addWeighted(self.now, 1 - blend, self.next, blend, 0)


class Threads:
    def __init__(self, rng, width, height, scale):
        self.rng = rng
        self.height = height
        self.thickness = max(1, round(3.4 * scale))
        spacing = 20 * scale
        self.columns = np.arange(spacing / 2, width, spacing)
        self.lengths = np.zeros(len(self.columns))
        self.goals = np.zeros(len(self.columns))
        self.width = width
        self.center = float(rng.uniform(0.2, 0.8))
        self.reach = 0.0
        self.wait = 0.0

    def step(self, seconds, energy):
        self.wait -= seconds
        if self.wait <= 0:
            self.wait = float(self.rng.uniform(0.5, 1.4))
            shown = self.rng.random() < 0.5 + 0.5 * energy
            self.reach = float(self.rng.uniform(0.18, 0.5)) if shown else 0.0
            self.center = float(np.clip(self.center + self.rng.uniform(-0.3, 0.3), 0.1, 0.9))
            wave = self.rng.uniform(0.45, 1.0) + self.rng.normal(0, 0.05, len(self.columns)).cumsum() * 0.4
            self.goals = np.clip(wave, 0.12, 1.02) * self.height
        near = np.abs(self.columns / self.width - self.center) < self.reach
        speed = 1 - np.exp(-seconds * 7)
        self.lengths += (np.where(near, self.goals, 0) - self.lengths) * speed

    def draw(self, frame):
        half = self.thickness // 2
        for column, length in zip(self.columns, self.lengths):
            end = int(length)
            if end < self.height * 0.03:
                continue
            left = max(0, round(column) - half)
            strip = frame[:end, left : left + self.thickness]
            strip[:] = (strip.astype(np.uint16) * 2 // 5 + 98).astype(np.uint8)


class Displacement:
    def __init__(self, size, fps, rng):
        width, height = size
        self.size = size
        self.rng = rng
        self.seconds = 1 / fps
        self.scale = min(size) / 720
        self.x, self.y = np.meshgrid(np.arange(width, dtype=np.float32), np.arange(height, dtype=np.float32))
        coarse = (max(2, width // 4), max(2, height // 4))
        tall = max(3, round(height / width * 4))
        self.warp_x = Drift(rng, (tall, 4), coarse, 1.6)
        self.warp_y = Drift(rng, (tall, 4), coarse, 1.9)
        self.rough_x = Drift(rng, (tall * 12, 48), coarse, 0.8)
        self.rough_y = Drift(rng, (tall * 6, 48), coarse, 0.7)
        self.sand = Drift(rng, (tall * 2, 7), coarse, 0.9)
        self.melt = Drift(rng, (tall, 5), coarse, 1.3)
        self.margin = 256
        self.grain = rng.normal(0, 1, (height + self.margin, width + self.margin)).astype(np.float32)
        strips = max(8, round(width / max(2, 4 * self.scale)))
        self.strips = Drift(rng, (1, strips), (width, 1), 0.55)
        self.threads = Threads(rng, width, height, self.scale)
        self.trace = None

    def texture(self):
        width, height = self.size
        top, left = self.rng.integers(0, self.margin, 2)
        return self.grain[top : top + height, left : left + width]

    def full(self, field):
        return cv2.resize(field, self.size, interpolation=cv2.INTER_LINEAR)

    def maps(self, energy):
        step, scale = self.seconds, self.scale
        swing = (10 + 16 * energy) * scale
        rough = (3 + 6 * energy) * scale
        sand = 0.34 + 0.66 * smoothstep(0.36, 0.7, self.sand.step(step) + 0.16 * (energy - 0.5))
        melt = smoothstep(0.46, 0.8, self.melt.step(step) + 0.2 * (energy - 0.5))
        strips = smoothstep(0.4, 0.95, self.strips.step(step)) * (50 + 120 * energy) * scale
        reach = self.full(sand * (4 + 5 * energy) * scale)

        x = self.full((self.warp_x.step(step) - 0.5) * swing + (self.rough_x.step(step) - 0.5) * rough)
        x += self.x
        x += self.texture() * reach * 0.75

        y = self.full((self.warp_y.step(step) - 0.5) * swing * 1.6 + (self.rough_y.step(step) - 0.5) * rough * 3)
        y += self.y
        y -= self.full(melt) * strips
        y += self.texture() * reach * 1.6
        return x, y

    def __call__(self, frame, energy):
        energy = float(energy)
        source = cv2.medianBlur(frame, 5)
        moved = cv2.remap(source, *self.maps(energy), cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT_101)
        self.threads.step(self.seconds, energy)
        self.threads.draw(moved)
        if self.trace is not None:
            moved = cv2.addWeighted(moved, 0.8, self.trace, 0.2, 0)
        self.trace = moved
        gray = cv2.cvtColor(cv2.cvtColor(moved, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        return cv2.addWeighted(moved, 0.76, gray, 0.16, 5)
