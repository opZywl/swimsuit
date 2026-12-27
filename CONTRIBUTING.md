[![EN](https://img.shields.io/badge/lang-EN-blue)](CONTRIBUTING.md) [![PT-BR](https://img.shields.io/badge/lang-PT--BR-green)](docs/pt-BR/CONTRIBUTING.md)

# Contributing

Thanks for your interest in Swimsuit! Bugs, ideas and pull requests are welcome.

## Before you start

- **Found a problem or have an idea?** Open an [issue](https://github.com/opZywl/swimsuit/issues/new/choose) using one of the templates.
- **Found a security flaw?** Do not open a public issue. See the [security policy](SECURITY.md).
- Issues and pull requests can be written in English or Portuguese.
- By taking part, you agree to the [code of conduct](CODE_OF_CONDUCT.md).
- Swimsuit is not open source: all rights are reserved. You can change the code to prepare a pull request. What you send stays yours, but the owner can use, change, publish and sell it as part of Swimsuit. See section 3 of the [license](LICENSE).

## Setting up the environment

You will need Windows 10 or 11, [Git](https://git-scm.com/download/win), [Python 3.10](https://www.python.org/downloads/) or newer and Google Chrome.

```bat
git clone https://github.com/opZywl/swimsuit.git
cd swimsuit
.\run.cmd
```

The first run creates the `.venv` folder, installs the packages and makes the effect on the sample video. What each folder has is in the [README](README.md#development).

## Making a change

1. Fork the repository and create a branch from `main`.
2. Make the change and run `.\run.cmd test`.
3. If the change affects the picture or the sound, also run `.\run.cmd examples` and look at the three results. Use the same `--seed` before and after to compare.
4. Write commits in the format `type: (scope) description`, for example `fix: (video) keep the colors of old clips`.
5. Open the pull request and fill in the template. The tests must pass before the merge.

## Project conventions

- What the window says is in Brazilian Portuguese, with correct accents. Names in the code are in English.
- README and these documents in both languages, English and Brazilian Portuguese.
- No code comments.
- A new package needs a good reason: discuss it in an issue first.
- Only send videos, pictures and music that are part of the change, and only if you made them or have the right to send them.
- Never commit the videos you used for testing, the `results` folder or a changed `ascii/data/input.mp4`.
