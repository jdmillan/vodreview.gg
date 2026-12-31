<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner_light.svg">
    <img src="docs/assets/banner_light.svg" alt="vodreview.gg" width="480">
  </picture>
</p>

<p align="center"><strong>Every coach tells you to think about why you died. This shows you.</strong></p>

<p align="center">
  <a href="#how-it-works">How it works</a> ·
  <a href="#where-it-stands">Where it stands</a> ·
  <a href="docs/getting-started.md">Get started</a> ·
  <a href="docs/README.md">Documentation</a> ·
  <a href="https://github.com/jdmillan/vodreview.gg/issues">Issues</a>
</p>

vodreview.gg is a Valorant tool in progress that reviews the decision behind a death: what you chose, why it was a mistake, what information you had in that moment, and how pros handled similar situations.

The goal is to read the whole situation, including enemy tendencies and habits from earlier rounds, and compare it with real pro decisions as accurately as possible. Reading tendencies isn't built yet.

![Landing page: See what you could have done instead, over the Haven map. Map art belongs to Riot Games](docs/assets/landing.png)

## How it works

1. **Read the clip.** Still images from the last 15 seconds go to Claude, Anthropic's AI. It fills in a fixed form: map, spot, spike, players alive, time left, and what the player did. It reads the clip twice, and anything the two reads disagree on stays blank.
2. **Match a pro round.** Plain code, not AI, looks for a tagged pro round from the same spot with similar player counts. If there isn't one, it says so.
3. **Show the difference.** Your clip, the reason, then the pro's choice.

Pro rounds are tagged from public videos and checked by a person. AI can help draft the explanations, but none are shown until a person approves them.

![Drawn demo: a player leaves link alone, dies, and the reason appears](docs/assets/demo.gif)

This is a drawing, not a real round. In the app, your own clip plays up to the decision, then a real pro clip plays from its original video.

## How deep learning is used

**Today:** only through Claude, a pretrained model that reads the still images. Matching and checks are plain code. No model has been trained for this project yet.

| Method | Where it applies | Status |
|---|---|---|
| Pretrained vision AI (Claude) | Reads still images and fills in the round: map, spot, players alive, what the player did | In use, not tested on real clips |
| Transfer learning with a CNN (ResNet18, fast.ai) | Tells alive from dead in one image, to find every death in a full recording | Next. I'll train it myself, not started yet |
| Object detection (RF-DETR Small) | Finds player and spike icons on the minimap | Planned |
| Text recognition (OCR, such as PaddleOCR) | Reads the timer, score and killfeed names | Planned |
| Embeddings, learned from pairs marked alike or not alike | Puts similar situations close together, to find the best pro round | Planned, needs a few hundred tagged rounds |
| Sequence model | Learns enemy habits across the rounds of a match | Later, needs full matches. Plain counting comes first |
| Sound classification | Hears footsteps, util and the spike, which images can't show | Idea |

Each trained model stays only if it beats the simple version on matches it never saw. Predicting what a pro would do starts with a decision tree. That is machine learning but not deep learning, and its rules can be read. More in [methods to try](docs/rules.md#methods-to-try) and the [dataset shortlist](docs/datasets.md).

**Where it stays out: the advice.** A neural net can give an answer without a clear reason, and the point of this tool is the reason. Models find the facts and the similar rounds. Readable rules and real pro clips do the explaining.

## Where it stands

- **Working on one computer:** the landing page, the review page with two hand-entered examples, the matching, and the checks on the pro round data.
- **New and still separate from the website:** `POST /read-clip`, which turns a clip into a [74-slot record](docs/rules.md#1-the-74-slots) of the round. It is tested with fake AI answers only.
- **Pro rounds:** four are tagged, all Haven C retakes.
- **Not tested yet:** how well the AI reads real clips. That test comes next, and it decides whether the idea holds up.
- **Not online yet.**

### Next up

Neither of these is built yet.

1. **The database.** Tagged pro rounds, the situations players get stuck in, and submitted rounds, in one place instead of a single CSV file. More tagged rounds matter most: there are 4 today, and a few hundred are needed to train on pro decisions.
2. **The first deep learning model.** I'll train it myself: a ResNet18, fine-tuned in fast.ai on Google Colab, that tells alive from dead in one image. It will find every death in a full recording. The training images come from my own ranked games.

The steps are in the [project spec](docs/spec.md#next-up-database-and-first-model).

**Known limits.** A clip can't show comms, missed sounds, or what the player was thinking. Rounds have too many variables to say what would have won. The goal is smaller: point out one avoidable mistake and show how a pro handled the same spot.

## Get started

Needs Python 3 and a browser.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/serve.py
```

Then open http://localhost:8431. The examples are free to watch. Reviewing your own clip needs an Anthropic sign-in and costs API credits. See [Getting started](docs/getting-started.md).

## Your clips, your data

- **After the match only.** No live overlay and no real-time advice.
- **Clips are not kept.** They are not saved or used for training unless you agree.
- **Images go to an outside service.** Still images from your clip are sent to Claude to be read.
- **Honest about gaps.** It says "unknown" instead of guessing, and links the pro clips behind an answer.
- **Fair.** Players are judged only on what they could have known.

## Development

See the [documentation index](docs/README.md) for all guides: [development](docs/development.md) for the folder layout and tests, [rules](docs/rules.md) for what I plan to tune, and the [project spec](docs/spec.md) for the full plan.

Questions and bug reports: [GitHub Issues](https://github.com/jdmillan/vodreview.gg/issues).

Not endorsed by Riot Games.
