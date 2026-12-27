import subprocess
import wave

import numpy as np

from .media import MediaError, ffmpeg

RATE = 44100
TONE = 293.68


def beep(seconds=0.1, gain_db=-10, fade_in=0.005, fade_out=0.02):
    time = np.arange(round(seconds * RATE)) / RATE
    shape = np.clip(np.minimum(time / fade_in, (seconds - time) / fade_out), 0, 1)
    return np.sin(2 * np.pi * TONE * time) * shape * 10 ** (gain_db / 20)


def load_music(path, seconds):
    command = [
        ffmpeg(), "-v", "error", "-nostdin", "-stream_loop", "-1", "-i", str(path), "-vn",
        "-af", f"aresample={RATE},asetpts=N/SR/TB,atrim=end={seconds:.3f}", "-ac", "1", "-f", "f32le", "-",
    ]
    result = subprocess.run(command, capture_output=True)
    music = np.frombuffer(result.stdout, np.float32)
    if result.returncode != 0 or not len(music):
        raise MediaError(f"Não consegui ler o som deste arquivo: {path}")
    return music / max(float(np.abs(music).max()), 1e-6) * 0.8


def build_track(cuts, seconds, music=None, minimum_gap=0.15):
    track = np.zeros(round(seconds * RATE), np.float32)
    if music is not None:
        size = min(len(track), len(music))
        track[:size] += music[:size]
    sound = beep().astype(np.float32)
    last = -1.0
    for cut in cuts:
        if cut.start - last < minimum_gap:
            continue
        last = cut.start
        start = round(cut.start * RATE)
        piece = sound[: len(track) - start]
        track[start : start + len(piece)] += piece
    return np.clip(track, -1, 1, out=track)


def save_track(path, track):
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(RATE)
        for start in range(0, len(track), RATE * 10):
            output.writeframes((track[start : start + RATE * 10] * 32767).astype("<i2").tobytes())


def energy(music, seconds, fps):
    count = round(seconds * fps)
    hop = RATE / fps
    padded = np.append(music, np.zeros(max(0, round(seconds * RATE) - len(music)) + 1))
    levels = np.array([np.sqrt(np.mean(padded[round(i * hop) : round((i + 1) * hop)] ** 2)) for i in range(count)])
    levels = np.clip(levels / max(float(np.percentile(levels, 95)), 1e-6), 0, 1)
    smooth = np.empty_like(levels)
    value = 0.0
    for index, level in enumerate(levels):
        value += (level - value) * (0.7 if level > value else 0.18)
        smooth[index] = value
    return smooth
