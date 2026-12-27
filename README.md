<div align="center">
<img src="docs/assets/banner.webp" alt="The word SWIMSUIT falling apart into sand, vertical threads and small letters" width="100%">
<h3>Sand, threads and letters over any video.</h3>
<p>Drop a video on one file. The result opens by itself.</p>

<a href="https://github.com/opZywl/swimsuit/actions/workflows/tests.yml"><img src="https://img.shields.io/badge/Tests-Linux%20and%20Windows-d4d4d8?style=flat-square&labelColor=110f10" alt="Tests on Linux and Windows"></a>
<img src="https://img.shields.io/badge/Python-3.10%2B-d4d4d8?style=flat-square&labelColor=110f10" alt="Python 3.10 or newer">
<img src="https://img.shields.io/badge/Windows-one%20click-d4d4d8?style=flat-square&labelColor=110f10" alt="Windows, one click">
<a href="LICENSE"><img src="https://img.shields.io/badge/License-All%20rights%20reserved-d4d4d8?style=flat-square&labelColor=110f10" alt="License: all rights reserved"></a>

Leia em <a href="README.pt-BR.md">português</a>
</div>

## Demo
<p align="center">
<img src="docs/assets/demo.webp" alt="On the left, a model walks toward the camera under striped light. On the right, the same video breaks into sand, threads and letters" width="100%">
</p>

<p align="center"><sub>Left: the original video. Right: what the program made from it, with no editing afterwards.</sub></p>

| 1. Your video | 2. Sand and threads | 3. Letters |
|:---:|:---:|:---:|
| <img src="docs/assets/step-video.webp" alt="Original frame: the model looks down under striped light" width="260"> | <img src="docs/assets/step-sand.webp" alt="The same frame turned into grains, with vertical threads" width="260"> | <img src="docs/assets/step-letters.webp" alt="The same frame drawn with white letters on black" width="260"> |

The result stays on picture 2 most of the time. Every now and then it cuts to the letters, to the clean video, or to a moment that freezes, jumps back or shakes. Each cut has a short beep.

## How to use
You need Windows and [Python 3.10 or newer](https://www.python.org/downloads/). During the Python setup, check *Add python.exe to PATH*.

1. Download the project (**Code > Download ZIP**) and extract it, or run `git clone https://github.com/opZywl/swimsuit.git`.
2. Double-click `run.cmd` to see the effect on the sample video.
3. Drag your own video and drop it on `run.cmd`.

The result opens in Chrome and stays in the `results` folder. A new result never replaces an old one.

<p align="center">
<img src="docs/assets/terminal.svg" alt="The run.cmd window: 600 of 600 frames, ready in 33 seconds, saved in the results folder" width="100%">
</p>

The first run sets everything up by itself, FFmpeg included, and takes about a minute. After that, 20 seconds of result take 30 to 50 seconds on an ordinary laptop. The window speaks Portuguese.

It works with vertical and horizontal videos, phone videos, GIFs and photos. A short video repeats until the end.

## Examples
The `examples` folder has two clips and a beat, all drawn by code. To type the commands below, right-click inside the project folder and choose *Open in Terminal*. This one makes the three examples at once:

```bat
.\run.cmd examples
```

### No person in the video
Without skin in the picture, the letters follow the edges.

<p align="center">
<img src="docs/assets/example-shapes.webp" alt="A cube and a ball under striped light, before and after the effect" width="100%">
</p>

```bat
.\run.cmd examples\shapes.mp4
```

### A title or a logo
<p align="center">
<img src="docs/assets/example-title.webp" alt="The word SWIMSUIT before and after the effect" width="100%">
</p>

```bat
.\run.cmd examples\title.mp4
```

### With music
The song plays in the background and its volume sets how strong the effect is.

| Quiet | Medium | Loud |
|:---:|:---:|:---:|
| <img src="docs/assets/strength-quiet.webp" alt="Cube and ball with a light grain" width="260"> | <img src="docs/assets/strength-medium.webp" alt="Cube and ball with the ball starting to melt" width="260"> | <img src="docs/assets/strength-loud.webp" alt="Cube and ball melting under many threads" width="260"> |

```bat
.\run.cmd examples\shapes.mp4 --music examples\beat.mp3
```

### Letters on the skin or on the edges
| Your video | `--target skin` | `--target edges` |
|:---:|:---:|:---:|
| <img src="docs/assets/letters-video.webp" alt="Original frame of the model" width="260"> | <img src="docs/assets/letters-skin.webp" alt="Letters only on the face, neck and arms" width="260"> | <img src="docs/assets/letters-edges.webp" alt="Letters on the outline of the body and on the stripes of light" width="260"> |

If you don't choose, the program looks for skin first and uses the edges when there is none.

## Options
Write them after the name of the video: `.\run.cmd beach.mp4 --seconds 30 --music song.mp3`

| Option | What it changes | Default |
|:--|:--|:--|
| `--seconds 30` | Length of the result | Same as the video, at least 20 |
| `--music song.mp3` | Background song, which also sets the strength. To keep the sound of your video, use the video itself here | Beeps only |
| `--size 1080` | Shorter side of the picture, in pixels. Small videos are never enlarged | `720` |
| `--target edges` | Where the letters go: `skin` or `edges` | `auto` |
| `--seed 7` | Repeats a result. The number appears at the end of each run | A new draw |
| `--output folder/name.mp4` | Where to save | `results` folder |

| Command | What it does |
|:--|:--|
| `.\run.cmd` | Effect on the sample video |
| `.\run.cmd a.mp4 b.mp4` | Effect on one or more videos |
| `.\run.cmd examples` | Makes the three examples |
| `.\run.cmd original` | Joins the TouchDesigner render with the Processing letters |
| `.\run.cmd touchdesigner` | Opens the TouchDesigner project |
| `.\run.cmd processing` | Prepares the video and opens the Processing sketch |
| `.\run.cmd test` | Runs the tests |
| `.\run.cmd --help` | Shows the help |

## How it works
```mermaid
flowchart LR
  A[Your video] --> B[Sand, melt<br>and threads]
  A --> C[Letters]
  A --> D[Clean, freeze,<br>jump and shake]
  M[Music, optional] -- volume --> B
  B --> E[Random cuts]
  C --> E
  D --> E
  E -- one beep per cut --> F[Video in results]
```

These are the real cuts of a 10-second result, with `--seed 3`:

<p align="center">
<img src="docs/assets/timeline.en.svg" alt="Timeline of 10 seconds: which picture is on screen at each moment, with one beep at each cut" width="100%">
</p>

- **Sand:** every pixel is swapped with a random neighbor. Flat areas stay the same, so the grain shows up on the outlines. Stronger patches drift around the picture.
- **Melt:** narrow columns slide down by different amounts, which makes the picture drip.
- **Threads:** gray lines grow from the top, 20 pixels apart, and go back up.
- **Letters:** the picture becomes a grid, and each square with a skin tone gets a random character. With less than 2% of skin, the squares on the edges are used.
- **Cuts:** they last from 0.1 to 0.8 seconds, with 0.3 to 1 second between them. Almost half of them show letters.
- **Beep:** a 293.68 Hz note, a D, for a tenth of a second.

## TouchDesigner and Processing
`run.cmd` makes the whole effect without either of them. This route is for changing the TouchDesigner project or the Processing sketch.

1. **TouchDesigner.** Run `.\run.cmd touchdesigner`. Check that the input points to the `input.mp4` in this folder, and export as `output.mp4`, also in this folder.
2. **Processing.** Run `.\run.cmd processing`. Inside it, install the Video library in *Sketch > Import Library > Manage Libraries* and press play. The sketch saves 500 frames in `ascii/frames` and closes by itself.
3. **Join.** Run `.\run.cmd original`. It finds the newest render and the newest frames, matches size and time, and adds the cuts and beeps.

There is no FFmpeg command to type and nothing to resize. If you haven't exported anything yet, it uses the renders that come with the project. For another video in Processing, run `.\run.cmd processing my-video.mp4`.

## Development
```text
run.cmd           sets up and opens everything
swimsuit.py       main command
combine.py        joins the TouchDesigner and Processing renders
glitch/           the effect: sand, threads, letters, cuts, sound and video
input.mp4         sample video
swimsuit.toe      TouchDesigner project
ascii/            Processing sketch and its finished video
renders/          finished TouchDesigner render
examples/         example clips, the beat and the script that draws them
tests/            tests
results/          your results, only on your computer
```

Every code change runs [this workflow](.github/workflows/tests.yml), and so does the second day of each month: the tests on Linux, with the oldest and the newest supported Python, and the full `run.cmd` on a clean Windows. The videos made there stay attached to the run for 7 days.

To draw the example clips again, use `.venv\Scripts\python.exe examples\make.py`.

## If something doesn't work
- **It says Python is missing** (*Falta o Python*)**:** install it again and check *Add python.exe to PATH*.
- **It couldn't install the packages:** check the internet connection and run it again.
- **It couldn't read the file as a video:** the file is damaged or isn't a video. Try opening it in Chrome.
- **There are almost no letters:** use `--target edges`.
- **It takes too long:** use `--size 540` or fewer `--seconds`.

Still stuck, or have an idea? Open an [issue](https://github.com/opZywl/swimsuit/issues/new/choose). To change the code, see [how to contribute](CONTRIBUTING.md).

## License
Copyright © 2026 Lucas Lima (Zywl). **All rights reserved.**

You can download Swimsuit, use it for free, and publish or sell the videos you make, as long as you have the right to use the footage and the music. You cannot publish, sell or reuse the project, or any part of it, without written permission. Read the full [license](LICENSE).

The Space Mono font and the packages that `run.cmd` downloads keep their own licenses: see the [third-party notices](THIRD_PARTY_NOTICES.md).

<p align="center">
<sub>Made by <a href="https://lucas-lima.xyz">Lucas Lima (Zywl)</a> · <a href="https://github.com/opZywl">@opZywl</a></sub>
</p>
