import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .media import MediaError, draft_of, light_copy
from .render import render

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FORMATS = (".mp4", ".mov", ".mkv")
LONGEST = 235
SKETCH = ROOT / "ascii"


WORDS = {
    "unrecognized arguments": "não conheço",
    "expected one argument": "falta o valor",
    "invalid choice": "valor inválido",
    "choose from": "use",
    "ignored explicit argument": "não aceita o valor",
    "argument ": "opção ",
}


class Formatter(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, prefix or "Uso: ")


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, add_help=False, allow_abbrev=False, formatter_class=Formatter, **kwargs)
        self._positionals.title = "vídeo"
        self._optionals.title = "opções"
        self.add_argument("-h", "--help", action="help", help="mostra esta ajuda")

    def error(self, message):
        for english, portuguese in WORDS.items():
            message = message.replace(english, portuguese)
        self.exit(2, f"Erro: {message}\nPara ver as opções: {self.prog} --help\n")


def positive(kind, message):
    def convert(text):
        try:
            value = kind(text.replace(",", "."))
        except ValueError:
            value = 0
        if not 0 < value < 1_000_000:
            raise argparse.ArgumentTypeError(message)
        return value

    return convert


def whole(text):
    if not text.isdecimal():
        raise argparse.ArgumentTypeError("use um número inteiro, como 7")
    return int(text)


def add_options(parser):
    parser.add_argument("--seconds", metavar="S", type=positive(float, "use um número maior que zero, como 20"), help="duração do resultado")
    parser.add_argument("--music", metavar="ARQUIVO", help="música que toca no fundo e comanda a força do efeito")
    parser.add_argument("--size", metavar="PX", type=positive(int, "use um número inteiro, como 720 ou 1080"), default=720, help="lado menor da imagem, em pixels (padrão: 720)")
    parser.add_argument("--seed", metavar="N", type=whole, help="repete o sorteio de um resultado anterior")
    parser.add_argument("--output", metavar="ARQUIVO", help="onde salvar (padrão: pasta results)")
    parser.add_argument("--open", action="store_true", help="abre o resultado no Chrome")


def claim(draft):
    try:
        if draft.exists() and time.time() - draft.stat().st_mtime > 60:
            draft.unlink()
        draft.touch(exist_ok=False)
        return True
    except (FileExistsError, PermissionError):
        return False


def reserve(folder, stem, suffix=".mp4"):
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    stem = stem[: max(20, LONGEST - len(str(folder)))].rstrip(" .")
    number = 1
    while True:
        path = folder / f"{stem}{f'-{number}' if number > 1 else ''}{suffix}"
        if not path.exists() and claim(draft_of(path)):
            return path
        number += 1


def choose_output(asked, stem):
    if not asked:
        return reserve(RESULTS, stem)
    asked = Path(asked)
    if asked.is_dir():
        return reserve(asked, stem)
    suffix = asked.suffix.lower()
    if suffix and suffix not in FORMATS:
        raise MediaError(f"Salve com o final {', '.join(FORMATS[:-1])} ou {FORMATS[-1]}.")
    return reserve(asked.parent, asked.stem, suffix or ".mp4")


def clock(seconds):
    minutes, seconds = divmod(max(0, round(seconds)), 60)
    return f"{minutes} min {seconds:02d} s" if minutes else f"{seconds} s"


class Progress:
    def __init__(self, stream=None):
        self.stream = stream or sys.stdout
        self.live = self.stream.isatty()
        self.start = time.monotonic()
        self.shown = -1

    def __call__(self, done, total):
        percent = done * 100 // total
        if percent == self.shown or not self.live and percent % 10:
            return
        self.shown = percent
        spent = time.monotonic() - self.start
        text = f"  {percent:3d}%   quadro {done} de {total}"
        if percent >= 5:
            text += f"   faltam {clock(spent / done * (total - done))}"
        self.stream.write(f"\r{text:<60}" if self.live else f"{text}\n")
        if self.live and done == total:
            self.stream.write("\n")
        self.stream.flush()


def find_chrome():
    found = shutil.which("chrome") or shutil.which("google-chrome")
    if found:
        return found
    for name in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        path = Path(os.environ.get(name) or ".") / "Google/Chrome/Application/chrome.exe"
        if path.is_file():
            return str(path)
    return None


def show(address):
    if os.environ.get("CI"):
        return
    chrome = find_chrome()
    if chrome:
        subprocess.Popen([chrome, address], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        print(f"  Não achei o Chrome. Abra você mesmo: {address}")


def produce(options, stem, **sources):
    begin = time.monotonic()
    output = result = None
    try:
        output = choose_output(options.output, stem)
        result = render(
            output=output, seconds=options.seconds, music=options.music, side=options.size,
            seed=options.seed, progress=Progress(), **sources,
        )
    except KeyboardInterrupt:
        print("\n  Cancelado. Nada foi salvo.")
        return 130
    except (MediaError, OSError) as error:
        print(f"\n  Erro: {error}")
        return 1
    finally:
        if output and not result:
            draft_of(output).unlink(missing_ok=True)
    width, height = result.size
    path = result.path.resolve()
    print(f"\n  Pronto em {clock(time.monotonic() - begin)}: {path}")
    print(f"  {width}x{height}, {result.seconds:.1f} s, {result.cuts} cortes, semente {result.seed}")
    if options.open:
        show(path.as_uri())
    return 0


def find_program(name, *patterns):
    found = shutil.which(name)
    if found:
        return found
    for variable in ("PROGRAMFILES", "LOCALAPPDATA"):
        folder = Path(os.environ.get(variable) or ".")
        for pattern in patterns:
            programs = sorted(folder.glob(pattern), key=lambda path: path.stat().st_mtime)
            if programs:
                return str(programs[-1])
    return None


def open_program(title, program, file, address, advice):
    if program:
        subprocess.Popen([program, str(file)], cwd=file.parent)
        print(f"  Abrindo {file.name} no {title}.")
        return 0
    print(f"  O {title} não está instalado neste computador.")
    for line in advice:
        print(f"  {line}")
    print("  Para fazer o efeito sem ele, rode o run.cmd sem escrever nada depois.")
    show(address)
    return 1


def open_touchdesigner():
    program = find_program("TouchDesigner", "Derivative/TouchDesigner*/bin/TouchDesigner.exe")
    advice = (
        "Ele é grátis para uso pessoal, mas pede uma conta sua.",
        "Instale pela página que vou abrir e rode de novo.",
    )
    return open_program("TouchDesigner", program, ROOT / "swimsuit.toe", "https://derivative.ca/download", advice)


def open_processing(video):
    try:
        light_copy(video, SKETCH / "data" / "input.mp4")
    except (MediaError, OSError) as error:
        print(f"  Erro: {error}")
        return 1
    print(f"  Vídeo pronto para o Processing: {Path(video).name}")
    program = find_program("Processing", "Processing*/Processing.exe", "Programs/Processing*/Processing.exe")
    advice = (
        "Ele é grátis e não pede conta. Instale pela página que vou abrir.",
        "Dentro dele, instale a biblioteca Video em Sketch > Import Library > Manage Libraries.",
        "Depois rode de novo.",
    )
    return open_program("Processing", program, SKETCH / "ascii.pde", "https://processing.org/download", advice)
