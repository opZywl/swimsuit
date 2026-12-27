from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).parent / "font" / "SpaceMono-Bold.ttf"
SYMBOLS = "".join(chr(code) for code in range(33, 127))


class Letters:
    def __init__(self, size, rng, target="auto"):
        width, height = size
        self.size = size
        self.rng = rng
        self.target = target
        scale = min(size) / 720
        self.step = max(7, round(12 * scale))
        self.columns = np.arange(min(self.step, width) // 2, width, self.step)
        self.rows = np.arange(min(self.step, height) // 2, height, self.step)
        self.tiles = self.render(max(9, round(17 * scale)))

    def render(self, points):
        font = ImageFont.truetype(str(FONT), points)
        side = points + 4
        tiles = []
        for symbol in SYMBOLS:
            image = Image.new("L", (side, side))
            ImageDraw.Draw(image).text((side / 2, side / 2), symbol, font=font, fill=255, anchor="mm")
            tiles.append(np.asarray(image))
        return np.stack(tiles)

    def skin(self, small):
        hue, saturation, value = cv2.split(cv2.cvtColor(small, cv2.COLOR_BGR2HSV))
        return (hue > 5) & (hue < 25) & (saturation > 50) & (saturation < 180) & (value > 48) & (value < 215)

    def edges(self, small):
        gray = cv2.GaussianBlur(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), (3, 3), 0).astype(np.float32)
        slope = cv2.magnitude(cv2.Sobel(gray, cv2.CV_32F, 1, 0), cv2.Sobel(gray, cv2.CV_32F, 0, 1))
        return slope > max(24.0, float(np.percentile(slope, 86)))

    def cells(self, frame):
        small = cv2.resize(frame, (len(self.columns), len(self.rows)), interpolation=cv2.INTER_AREA)
        if self.target == "edges":
            return self.edges(small)
        skin = self.skin(small)
        if self.target == "skin" or skin.mean() > 0.02:
            return skin
        return self.edges(small)

    def __call__(self, frame):
        width, height = self.size
        side = self.tiles.shape[1]
        canvas = np.zeros((height + side, width + side), np.uint8)
        for row, column in zip(*np.nonzero(self.cells(frame))):
            tile = self.tiles[self.rng.integers(len(self.tiles))]
            top, left = self.rows[row], self.columns[column]
            np.maximum(canvas[top : top + side, left : left + side], tile, out=canvas[top : top + side, left : left + side])
        half = side // 2
        return cv2.cvtColor(canvas[half : half + height, half : half + width], cv2.COLOR_GRAY2BGR)
