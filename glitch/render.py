import tempfile
from collections import deque
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .cuts import plan_cuts, plan_moments
from .displacement import Displacement
from .letters import Letters
from .media import MediaError, VideoWriter, fit, probe, read_frames
from .sound import build_track, energy, load_music, save_track

SHORTEST = 20.0


@dataclass(frozen=True)
class Result:
    path: Path
    size: tuple
    seconds: float
    cuts: int
    seed: int


def pulse(count, fps, rng):
    marks = np.sort(rng.uniform(0, count / fps, max(1, round(count / fps * 0.9))))
    time = np.arange(count) / fps
    level = np.full(count, 0.3)
    for mark in marks:
        after = time - mark
        level = np.maximum(level, np.where(after >= 0, np.exp(-np.maximum(after, 0) * 2.4), 0))
    return level


def refuse_overwrite(output, sources):
    target = Path(output).resolve()
    for source in sources:
        if source and Path(source).resolve() == target:
            raise MediaError("O resultado não pode ter o mesmo nome do vídeo de entrada.")


def follow(frames, name):
    yield from frames
    raise MediaError(f"O vídeo terminou antes da hora: {name}")


def render(video, output, seconds=None, music=None, base=None, letters=None, target="auto", side=720, fps=30, seed=None, progress=None):
    refuse_overwrite(output, (video, base, letters, music))
    clip = probe(base or video)
    size = fit(clip, side)
    seconds = max(SHORTEST, clip.seconds) if seconds is None else seconds
    count = round(seconds * fps)
    if count < 1:
        raise MediaError("A duração precisa ser maior que zero.")
    seconds = count / fps
    seed = int(np.random.default_rng().integers(1_000_000)) if seed is None else seed
    rng = np.random.default_rng(seed)
    reach = round(fps * 0.6)

    cuts = plan_cuts(seconds, rng)
    moments = plan_moments(cuts, fps, rng, reach)
    song = load_music(music, seconds) if music else None
    levels = energy(song, seconds, fps) if song is not None else pulse(count, fps, rng)

    def opened(path):
        return follow(read_frames(path, size, fps, seconds + 1), path)

    clean = None if base and letters else opened(video)
    ready = opened(base) if base else None
    extra = opened(letters) if letters else None
    displace = None if base else Displacement(size, fps, rng)
    write = None if letters else Letters(size, rng, target)
    memory = deque(maxlen=reach + 1)

    def picture(index):
        frame = next(clean) if clean else None
        moved = next(ready) if ready else displace(frame, float(levels[index]))
        glitched = next(extra) if extra else None
        memory.append(frame)
        moment = moments.get(index)
        if moment is None:
            return moved
        if glitched is not None:
            return glitched
        if moment.kind == "letters":
            return write(frame)
        return memory[max(0, len(memory) - 1 + moment.offset)]

    with tempfile.TemporaryDirectory() as folder:
        track = Path(folder) / "track.wav"
        save_track(track, build_track(cuts, seconds, song))
        writer = VideoWriter(output, size, fps, track)
        try:
            for index in range(count):
                writer.write(picture(index))
                if progress:
                    progress(index + 1, count)
            writer.close()
        except BaseException:
            writer.discard()
            raise
        finally:
            for source in (clean, ready, extra):
                if source is not None:
                    source.close()
    return Result(Path(output), size, seconds, len(cuts), seed)
