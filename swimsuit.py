import sys
from pathlib import Path

import combine
from glitch.command import ROOT, Parser, add_options, open_processing, open_touchdesigner, produce

SAMPLE = ROOT / "input.mp4"
HELP = """Põe areia, fios e letras por cima de qualquer vídeo.

  run.cmd                    faz o efeito no vídeo de exemplo
  run.cmd meu-video.mp4      faz o efeito no seu vídeo (aceita vários)
  run.cmd original           junta os renders do TouchDesigner e do Processing
  run.cmd touchdesigner      abre o projeto do TouchDesigner
  run.cmd processing         prepara o vídeo e abre o sketch do Processing
  run.cmd test               roda os testes"""


def test(arguments):
    import unittest

    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))
    return 0 if unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful() else 1


def effect(arguments):
    parser = Parser(prog="run.cmd", usage="run.cmd [vídeo] [opções]", description=HELP)
    parser.add_argument("videos", nargs="*", metavar="vídeo", help="um ou mais vídeos (padrão: input.mp4)")
    parser.add_argument("--target", choices=("auto", "skin", "edges"), default="auto", help="onde ficam as letras: auto, skin (pele) ou edges (contornos)")
    add_options(parser)
    options = parser.parse_args(arguments)
    videos = [Path(name) for name in options.videos or [SAMPLE]]
    if options.output and len(videos) > 1:
        parser.error("--output só serve para um vídeo por vez")
    code = 0
    for video in videos:
        print(f"  Vídeo: {video.name}")
        code = max(code, produce(options, f"{video.stem}-glitch", video=video, target=options.target))
    return code


def main(arguments):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    opened = [text for text in arguments if text == "--open"]
    words = [text for text in arguments if text != "--open"]
    name = words[0].lower() if words else ""
    if name == "original":
        return combine.main(words[1:] + opened)
    if name == "touchdesigner":
        return open_touchdesigner()
    if name == "processing":
        return open_processing(words[1] if len(words) > 1 else SAMPLE)
    if name == "test":
        return test(words[1:])
    return effect(words + opened)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
