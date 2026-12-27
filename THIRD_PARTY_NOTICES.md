# Third-party notices
Swimsuit is covered by the [Swimsuit License](LICENSE). The items below have their own licenses, and the Swimsuit License does not change them.

## In this repository

### Space Mono
- Copyright 2016 The Space Mono Project Authors
- License: [SIL Open Font License 1.1](glitch/font/OFL.txt)
- Source: https://github.com/googlefonts/spacemono
- File: `glitch/font/SpaceMono-Bold.ttf`, not changed. It draws the letters of the effect.

### Contributor Covenant 2.1
- License: [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
- Source: https://www.contributor-covenant.org
- Files: `CODE_OF_CONDUCT.md` and `docs/pt-BR/CODE_OF_CONDUCT.md`, with the contact filled in and links to the other language.

## Downloaded by `run.cmd`
These are not in the repository. The first time it runs, `run.cmd` downloads them from [PyPI](https://pypi.org) to the `.venv` folder on your computer.

| Package | What it does here | License |
|:--|:--|:--|
| [NumPy](https://github.com/numpy/numpy) | The math behind the picture and the beeps | BSD 3-Clause, with parts under 0BSD, MIT, Zlib and CC0 1.0 |
| [OpenCV](https://github.com/opencv/opencv-python) (`opencv-python-headless`) | Moves the pixels and finds skin and edges | Apache 2.0, with parts under other licenses, such as MIT and LGPL 2.1 (its own copy of FFmpeg) |
| [Pillow](https://github.com/python-pillow/Pillow) | Draws the letters with the font | MIT-CMU |
| [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) | Brings FFmpeg | BSD 2-Clause |
| [FFmpeg](https://ffmpeg.org) | Reads and writes video and sound | GPL 3.0 or later, in the version that imageio-ffmpeg brings |

These packages bring other libraries inside them, each with its own license. The full texts are in the `.dist-info` folders, inside `.venv\Lib\site-packages`.

## Names
TouchDesigner, Processing, Python, Windows and Google Chrome belong to their owners. Swimsuit is not associated with them.
