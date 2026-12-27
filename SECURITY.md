[![EN](https://img.shields.io/badge/lang-EN-blue)](SECURITY.md) [![PT-BR](https://img.shields.io/badge/lang-PT--BR-green)](docs/pt-BR/SECURITY.md)

# Security policy

## Supported versions

Only the `main` branch receives security fixes.

## Reporting a vulnerability

Do not open a public issue. Use one of these private channels:

- the **Report a vulnerability** button in the repository's [Security](https://github.com/opZywl/swimsuit/security/advisories/new) tab;
- or the email contato@lucas-lima.dev.

Include what happens, how to reproduce it and what the impact is. Reports are reviewed as soon as possible, and you will hear back about the fix.

## What Swimsuit does on your computer

- **Your videos stay with you.** Everything is made on your computer, and nothing is sent anywhere. Swimsuit collects no data.
- **Internet:** it is only used to download the packages from PyPI to the `.venv` folder, in the first run and when the package list changes. Opening the result or a download page uses your Chrome.
- **Files:** it reads the video and the music you choose, and writes to the `results` folder or where `--output` says. An existing result is never replaced. Only `.\run.cmd processing my-video.mp4` changes a project file: it puts a copy of your video, without sound, in place of `ascii/data/input.mp4`.
- **Permissions:** it never asks for administrator rights.

## Use it safely

- Videos and music are read by FFmpeg and OpenCV. Do not open files from people you don't trust.
- The packages stay in the version they were installed with. To get the newest ones, with their security fixes, delete the `.venv` folder and run it again.
- If your computer already has FFmpeg installed, Swimsuit uses that one. Update it separately.
- `swimsuit.toe` and `ascii.pde` are projects that run code inside TouchDesigner and Processing. Only open the copies from this repository.

## Out of scope

- Attacks that need a malicious program already running on your computer.
- Flaws in Python, FFmpeg, TouchDesigner or Processing. Report those to their own projects.
