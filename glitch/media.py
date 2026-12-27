import contextlib
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path

import cv2
import numpy as np

SEQUENCE = "frame-%04d.png"
SEQUENCE_FPS = 25
PRECISE = "accurate_rnd+full_chroma_int"
MATRICES = re.compile(r"bt709|bt2020|smpte|bt470|fcc|gbr|rgb|bgr|pal8|gray")
HDR = re.compile(r"smpte2084|arib-std-b67")
TONES = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv444p"
PHOTOS = (".jpg", ".jpeg", ".jfif")
LABELS = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
OUTPUT = f"scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+{PRECISE},format=yuv420p,{LABELS}"
TAGS = ("-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv")


class MediaError(RuntimeError):
    pass


@dataclass(frozen=True)
class Clip:
    path: Path
    width: int
    height: int
    seconds: float
    details: str = ""

    def filters(self, size):
        width, height = size
        steps = []
        if self.stretch != 1:
            steps.append("scale=iw*sar:ih,setsar=1")
        matrix = "" if MATRICES.search(self.details) or self.height < 720 else ":in_color_matrix=bt709"
        steps.append(f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=area+{PRECISE}{matrix}")
        if HDR.search(self.details) and has_filter("zscale"):
            steps.append(f"{TONES},scale=flags={PRECISE}")
        return ",".join([*steps, "format=bgr24", f"crop={width}:{height}"])

    @property
    def stretch(self):
        found = re.search(r"SAR (\d+):(\d+)", self.details)
        return int(found[1]) / int(found[2]) if found and int(found[1]) and int(found[2]) else 1


def ffmpeg():
    installed = shutil.which("ffmpeg")
    if installed:
        return installed
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def has_filter(name):
    result = subprocess.run([ffmpeg(), "-hide_banner", "-h", f"filter={name}"], capture_output=True)
    return b"Unknown filter" not in result.stdout + result.stderr


def pictures(folder):
    return sorted(Path(folder).glob("frame-[0-9][0-9][0-9][0-9].png"))


def decode(data):
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None


def ask(path, *arguments):
    command = [ffmpeg(), "-hide_banner", "-nostdin", "-i", str(path), "-map", "0:v:0", *arguments, "-"]
    result = subprocess.run(command, capture_output=True)
    return result.stdout, result.stderr.decode("utf-8", "replace")


def last_time(text, label):
    found = re.findall(label + r"\s*(\d+):(\d+):(\d+(?:\.\d+)?)", text)
    if not found:
        return 0.0
    hours, minutes, seconds = map(float, found[-1])
    return hours * 3600 + minutes * 60 + seconds


def probe(path):
    path = Path(path)
    if path.is_dir():
        found = pictures(path)
        frame = decode(found[0].read_bytes()) if found else None
        if frame is None:
            raise MediaError(f"Não achei os quadros frame-0001.png em diante em: {path}")
        return Clip(path, frame.shape[1], frame.shape[0], len(found) / SEQUENCE_FPS)
    if not path.is_file():
        raise MediaError(f"Não achei o vídeo: {path}")
    data, text = ask(path, "-frames:v", "1", "-c:v", "bmp", "-f", "image2pipe")
    frame = decode(data)
    if frame is None:
        raise MediaError(f"Não consegui ler este arquivo como vídeo: {path}")
    seconds = last_time(text, "Duration:") or last_time(ask(path, "-c", "copy", "-f", "null")[1], "time=")
    stream = re.search(r"Stream #0.*Video:.*", text)
    clip = Clip(path, frame.shape[1], frame.shape[0], seconds, stream.group() if stream else "")
    return replace(clip, width=round(clip.width * clip.stretch))


def fit(clip, short_side):
    scale = min(short_side / min(clip.width, clip.height), 1.0)
    return tuple(max(2, round(side * scale / 2) * 2) for side in (clip.width, clip.height))


def reading(path):
    path = Path(path)
    if path.is_dir():
        folder = str(path).replace("%", "%%")
        return ["-stream_loop", "-1", "-framerate", str(SEQUENCE_FPS), "-i", os.path.join(folder, SEQUENCE)]
    if path.suffix.lower() in PHOTOS:
        return ["-f", "image2", "-pattern_type", "none", "-loop", "1", "-i", str(path)]
    return ["-stream_loop", "-1", "-i", str(path)]


def light_copy(path, target, short_side=540, fps=SEQUENCE_FPS):
    clip = probe(path)
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    draft = draft_of(target)
    command = [
        ffmpeg(), "-v", "error", "-y", "-nostdin", "-i", str(path), "-an", "-map_metadata", "-1",
        "-vf", f"fps={fps},{clip.filters(fit(clip, short_side))},{OUTPUT}", *TAGS, "-c:v", "libx264", "-crf", "20",
        "-movflags", "+faststart", str(draft),
    ]
    result = subprocess.run(command, capture_output=True)
    if result.returncode != 0:
        draft.unlink(missing_ok=True)
        raise MediaError(f"Não consegui preparar este vídeo: {path}")
    os.replace(draft, target)
    return target


def read_frames(path, size, fps, seconds):
    width, height = size
    command = [
        ffmpeg(), "-v", "error", "-nostdin", *reading(path), "-an",
        "-vf", f"fps={fps},{probe(path).filters(size)}", "-t", f"{seconds:.3f}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-",
    ]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    length = width * height * 3
    try:
        while True:
            data = process.stdout.read(length)
            if len(data) < length:
                break
            yield np.frombuffer(data, np.uint8).reshape(height, width, 3)
    finally:
        process.stdout.close()
        process.kill()
        process.wait()


def draft_of(path):
    return path.with_name(f"{path.stem}.part{path.suffix or '.mp4'}")


class VideoWriter:
    def __init__(self, path, size, fps, sound, quality=23):
        self.path = Path(path)
        self.draft = draft_of(self.path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.errors = tempfile.TemporaryFile()
        command = [
            ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
            "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-", "-i", str(sound),
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "medium", "-crf", str(quality),
            "-vf", OUTPUT, *TAGS, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(self.draft),
        ]
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=self.errors)

    def write(self, frame):
        try:
            self.process.stdin.write(np.ascontiguousarray(frame).tobytes())
        except OSError as error:
            raise MediaError(self.reason()) from error

    def reason(self):
        self.process.wait()
        self.errors.seek(0)
        return self.errors.read().decode("utf-8", "replace").strip() or "O FFmpeg parou no meio da gravação."

    def close(self):
        self.process.stdin.close()
        if self.process.wait() != 0:
            raise MediaError(self.reason())
        self.errors.close()
        os.replace(self.draft, self.path)

    def discard(self):
        self.process.kill()
        self.process.wait()
        with contextlib.suppress(OSError):
            self.process.stdin.close()
        self.errors.close()
        self.draft.unlink(missing_ok=True)
