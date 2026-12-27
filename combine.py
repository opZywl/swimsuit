import sys
from pathlib import Path

from glitch.command import ROOT, Parser, add_options, produce
from glitch.media import pictures

HELP = """Junta o render do TouchDesigner com o vídeo de letras do Processing.

Sem escolher nada, usa o render mais novo entre output.mp4 e output.mov
e as letras mais novas entre ascii/glitch_output.mp4 e ascii/frames."""


def newest(paths):
    return max(paths, key=lambda path: path.stat().st_mtime, default=None)


def find_base(root=ROOT):
    ready = [root / name for name in ("output.mp4", "output.mov") if (root / name).is_file()]
    return newest(ready) or root / "renders" / "touchdesigner.mp4"


def find_letters(root=ROOT):
    video = root / "ascii" / "glitch_output.mp4"
    frames = pictures(root / "ascii" / "frames")
    if frames and (not video.is_file() or frames[-1].stat().st_mtime > video.stat().st_mtime):
        return frames[-1].parent
    return video


def main(arguments):
    parser = Parser(prog=".\\run.cmd original", usage=".\\run.cmd original [opções]", description=HELP)
    parser.add_argument("--base", metavar="ARQUIVO", help="render do TouchDesigner")
    parser.add_argument("--letters", metavar="ARQUIVO", help="vídeo do Processing ou a pasta com os quadros")
    add_options(parser)
    options = parser.parse_args(arguments)
    base = Path(options.base) if options.base else find_base()
    letters = Path(options.letters) if options.letters else find_letters()
    print(f"  TouchDesigner: {base.name}")
    print(f"  Processing: {letters.name}")
    return produce(options, "original", video=None, base=base, letters=letters)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
