# Getting started

## Install

Needs Python 3, a browser, and ffmpeg for reading clips.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Open the site

```bash
.venv/bin/python scripts/serve.py
```

Then open http://localhost:8431. The examples are free to watch.

## Review your own clip

This sends still images to Claude, and each clip costs API credits. Sign in with `ant auth login`, or set `ANTHROPIC_API_KEY` ([setup](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)). Keep any key in `.env`, which stays out of Git. [.env.example](../.env.example) shows the format.

## Try the clip reader by itself

```bash
.venv/bin/python scripts/api.py
```

Open http://localhost:8432/docs, click `POST /read-clip`, then "Try it out", choose a clip and click "Execute".

- It takes mp4, mov or webm, up to 30 seconds and 50 MB.
- It looks at the last 10 seconds, so the clip should end right at the death.
- The clip and the images are deleted from this computer after each request.
