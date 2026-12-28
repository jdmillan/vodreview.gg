# Development

For setup, see [Getting started](getting-started.md).

## Folders

| Folder | What is in it |
|---|---|
| `web/` | The landing page and review page |
| `scripts/` | The two servers, the clip reader, the matching, and data tools |
| `data/` | Tagged pro rounds and videos to check |
| `tests/` | Tests for the scripts |
| `docs/` | Guides, rules, the spec, and images |
| `demo-video/` | The drawn demo and the script that renders it |

## Main scripts

| Script | Job |
|---|---|
| `serve.py` | Runs the website on port 8431 |
| `api.py` | Runs `POST /read-clip` on port 8432 |
| `read_clip.py` | Takes still images from a clip and asks Claude to fill in the form |
| `round_record.py` | Defines the 74 slots |
| `match_round.py` | Finds the closest tagged pro round |
| `check_pro_rounds.py` | Checks `data/pro_rounds.csv` for mistakes |
| `build_demo.py` | Rebuilds the examples shown on the site |
| `extract_frames.py` | Pulls one image per second from your own recordings, for training later |

The reasons shown to users are read from the mistake table in [spec.md](spec.md#what-the-user-sees), so changing that table changes the site.

## Tests

Tests use fake clips and fake AI answers, so they cost nothing. They need ffmpeg.

```bash
for t in tests/test_*.py; do PYTHONPATH=scripts .venv/bin/python "$t" || echo "FAILED $t"; done
```

## Never commit

API keys, `.env`, videos, or frames. They are listed in `.gitignore`.
