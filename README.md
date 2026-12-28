# vodreview.gg

**Every coach tells you to think about why you died. This shows you.**

A Valorant tool in progress that reviews the decision behind a death: what you chose, why it was a mistake, what information you had in that moment, and how pros handled similar situations.

**The goal:** read the whole situation, including enemy tendencies and habits from earlier rounds, and compare it with real pro decisions as accurately as possible. Reading tendencies isn't built yet. What works today is under [Where it stands](#where-it-stands).

![Landing page with an example: what you did, why it got you killed, and what a pro did instead](docs/landing.png)

## Demo

![Drawn demo: a player leaves link alone, dies, and the reason appears](docs/demo.gif)

This is a drawing, not a real round. In the app, your own clip plays up to the decision, then a real pro clip plays from its original video.

## How it works

1. **Read the clip.** Still images from the last 15 seconds go to Claude, Anthropic's AI. It fills in a fixed form: map, spot, spike, players alive, time left, and what the player did. It reads the clip twice, and anything the two reads disagree on stays blank.
2. **Match a pro round.** Plain code, not AI, looks for a tagged pro round from the same spot with similar player counts. If there isn't one, it says so.
3. **Show the difference.** Your clip, the reason, then the pro's choice.

Pro rounds are tagged from public videos and checked by a person. AI can help draft the explanations, but none are shown until a person approves them.

## How deep learning is used

**Today:** only through Claude, a pretrained model that reads the still images. Matching and checks are plain code. No model has been trained for this project yet.

| Job | Why deep learning fits | Status |
|---|---|---|
| Read the clip | Turning pixels into facts is hard to write as rules | In use, not tested on real clips |
| Spot when the player died | A yes or no from one image, a good first model to train | Planned, first |
| Find icons on the minimap | The same small shapes every time | Planned |
| Group similar situations | Learns which differences matter | Planned, needs a few hundred tagged rounds |
| Learn enemy tendencies | Finds patterns across rounds | Planned, needs full matches |

The methods I plan to try, and the ones I'm leaving out, are in [docs/rules.md](docs/rules.md#methods-to-try).

**Where it stays out: the advice.** A neural net can give an answer without a clear reason, and the point of this tool is the reason. Models find the facts and the similar rounds. Readable rules and real pro clips do the explaining.

What I hold it to:
- **It teaches.** After the match only, never live.
- **It is honest.** It says "unknown" instead of guessing, and links the pro clips behind an answer.
- **It is fair.** Players are judged only on what they could have known.
- **It is private.** Clips are not saved or used for training unless the player agrees.
- **It is proven.** A trained model stays only if it beats the simple version on matches it never saw.

## Where it stands

- Working on one computer: the landing page, the review page with two hand-entered examples, the matching, and the checks on the pro round data.
- New and still separate from the website: `POST /read-clip`, which turns a clip into a 74-slot record of the round. It is tested with fake AI answers only.
- Four pro rounds are tagged, all Haven C retakes.
- Not tested yet: how well the AI reads real clips. That test comes next, and it decides whether the idea holds up.
- Not online yet.

The rules I plan to tune, and how I will test them, are in [docs/rules.md](docs/rules.md).

**Known limits.** A clip can't show comms, missed sounds, or what the player was thinking. Rounds have too many variables to say what would have won. The goal is smaller: point out one avoidable mistake and show how a pro handled the same spot.

## Run it

Needs Python 3 and a browser.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/serve.py
```

Then open http://localhost:8431. The examples are free to watch. Reviewing your own clip needs `ant auth login` or an `ANTHROPIC_API_KEY` ([setup](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)), and each clip costs API credits.

To try the clip reader by itself, install ffmpeg, then run:

```bash
.venv/bin/python scripts/api.py
```

Open http://localhost:8432/docs, click `POST /read-clip`, then "Try it out", choose a clip and click "Execute". It takes mp4, mov or webm, up to 30 seconds and 50 MB. Still images from the clip go to Claude. The clip and the images are deleted from this computer after each request.

Not endorsed by Riot Games.

---

# Project spec

The rest of this file is the working plan.

## Why this exists

Coaches all say the same thing: look at your death and ask why it was a bad decision. But if you knew why, you probably wouldn't have died like that. Coaches give you the question. This tool shows you what they mean.

Upload a clip of your death. The site finds the decision that got you killed, explains why, and shows a pro in a similar spot making a different choice.

Status: pre-build. Items marked **(open)** still need a decision or a test.

## Core ideas

1. **Show the why.** A different play isn't enough. The player should leave knowing the reason.
2. **Decisions over mechanics.** Pros are the reference because their decisions impact the game. Aim should carry as little weight as possible.
3. **One death, one checkpoint.** Only the decision that got the player killed.
4. **Anyone's VOD.** Any player can upload, not just pros or high ranks.
5. **Ship early, grow with the community.** Start small and working, then let people add to it.
6. **After the game only.** No live overlay and no real-time advice.

## What the user sees

1. **What you did:** "You peeked site alone with your teammate still in garage."
2. **Why it got you killed:** "Nobody could trade you, so they only had to win one fight."
3. **What it looks like done right:** a pro clip starting from a similar spot

There is one reason in part 2 for each common mistake. AI can draft reasons, and what a pro did right, but JD approves every one before users see it.

| Mistake | Reason shown |
|---|---|
| No trade | You took the fight with no teammate close enough to trade you. Even if you win it, you may be too low to help when your team arrives. |
| Repeek | The enemy had already seen you at this angle. When you peeked again, they were already aiming there. |
| Unused util | You still had util that could have cleared or blocked an angle. Without it, you had to win the fight on aim alone. |
| Bad timing | You went in before your team was ready. The enemies could all focus on you instead of splitting their attention. |
| Stayed after being seen | The enemy saw you, so they knew where to aim and could push you together. Moving would have made them find you again. |
| Open to too many angles | You moved into the open, where several enemies could see you at once. You can't fight them all at the same time. |

## v1: ship this first

Scope: ranked games only, Haven C retakes. Ranked is where people are trying to improve. Anyone can upload, but only spots with a tagged pro round get a comparison.

Because it is ranked, only show pro plays that work without a full team on comms. Pros playing ranked on stream are the closest match, so tag those first and use VCT rounds when the play still makes sense in solo queue **(open)**.

1. User uploads a 30 to 60 second clip that ends in their death
2. Site grabs frames from the last 10 to 15 seconds
3. A vision AI model fills in a fixed form: map, agent, spike, players alive, time left, what the player did
4. The form fills in by itself. The user is never asked anything. Fields the AI is unsure of stay blank
5. The death is sorted without asking the user: decision, good, or aim (not built yet)
6. Code finds the closest tagged pro round from the same exact spot and shows the 3 part result. The spot matters more than player counts, time, or agent. Each team can be at most 1 player off, so a 5v5 can match a 4v4 but not a 3v3. If several pro rounds are tied for closest, a dropdown lets the user switch between them

If there is no close match, say "no pro round for this yet" and save the situation (not the clip, unless they agreed). That list decides what to tag next.

Also in v1:
- Form to submit a pro round, approved by hand
- 10 to 15 well tagged pro rounds at launch

**Fallback:** if the vision model isn't sure about something, show only the parts it is sure of. Users never fill in a form.

### Not in v1
- Percentages or impact scores
- Custom trained models
- Full match uploads
- Other maps or sites
- Scrims, customs, tournaments, or other modes from users
- AI that decides what a pro would do

## Later versions

**v2: numbers and own models**
- How often pros pick a play and how often it worked
- Own death detector and minimap reader, replacing the paid API
- "What would a pro do" model trained on tagged pro rounds

**v3: full matches**
- Full VODs, and replay files if Riot is okay with parsing them **(open)**
- Habit tracking, like "6 of your 11 deaths came from pushing without a trade"
- More sites and maps

**Potential feature: agent matching (low priority)**
- Prefer pro rounds where the pro is on the same agent as the user, then the same role, then any agent
- Situation always matters more than agent. Never skip a better match just because the agent is different
- If the agent is different, say so, and don't suggest a play that needs util the user's agent doesn't have
- Agent is already logged for pro rounds, so v1 only needs to save the user's agent too

## Checkpoints

The checkpoint is the last real choice before the death, not the death itself. Usually that is when the player:

- Left cover or peeked
- Pushed without a teammate close enough to trade
- Repeeked an angle where the enemy knew they were
- Stayed in a spot after being seen
- Moved into the open where several enemies could see them
- Went in without using util they still had
- Went in before the team was ready

Starting rule: 5 seconds before the death, and the user can drag the marker.

### Sort every death first

| Type | Meaning | What the site does |
|---|---|---|
| Decision death | There was a better option | Shows the full result |
| Good death | Got traded or made space for the team | Says it was fine |
| Aim death | Right play, lost the duel | Says the decision was fine |

### Rules
- Only use what the player could have known at that moment
- Say "this pro did," not "pros do," when it is one round
- Say what a pro did, never "this would have won"

## Pro round data

**What counts as a retake:** Haven, spike planted on C, at least 1 defender alive.

**Decision list (open, test on 10 rounds):** together through link, split link and garage, flank long, save, other.

**Decision tags, set at first contact, yes or no:**
- **Grouped:** 2 or more players hit at the same time
- **Tradeable:** a teammate could trade the first person in
- **Split:** enemies had to watch more than one angle
- **Util:** used to clear or block something before going in
- **Time:** enough left to clear and defuse

**Fields for each round:**
- Match, map, round number, VOD link, timestamp
- End time: a second after the pro dies or the round is over, whichever comes first. The video stops there
- Source: pro ranked stream or VCT match
- Works in solo queue: yes or no
- Player or teams, agents
- Alive before and after, for each side
- Where the player was when they made the choice: link, garage, C long, on site, or other
- Spike location, time left when the retake starts
- Rough buy, util left
- Decision, the 5 tags, aim-heavy flag, needs-aim flag
- Defuse progress, round result
- Mistake it answers, like "no trade"
- Notes, submitted by, reviewed by

Log pros who backed off and lived too. Those are often the alternative to show. Tag plays that only work with pro mechanics as "needs aim" and don't recommend them to everyone.

## Impact scoring (v2)

Log the fields now, show the numbers later. Measured from the start of the play until 10 seconds after first contact **(open)**.

- **Worked:** positive impact on the round. More kills than deaths, a half or full defuse, or a round win
- **Neutral:** even trades or nothing gained. Trades do not count as positive impact
- **Didn't work:** more deaths than kills with no defuse progress, or a round loss in that window

If two apply: round result first, then defuse progress, then kills. Saves are their own category.

When numbers go live:
- Always show raw counts, and hide the percentage under about 10 rounds
- Show results with and without aim-heavy rounds
- Call it "how often it worked for pros," not "the right decision"

## Community
- Pro round submissions need a VOD link and timestamp
- For stats, log every C retake in a match, including losses and saves. Single clips are examples only
- Contributors get credit
- Keep user clips and choices separate from pro data
- Never train the pro model on user choices

## Models

### v1: vision API
- Returns a fixed form, not free text
- Each clip is read twice. If the reads disagree or say "unsure," that field stays blank and the site says it couldn't tell
- Test first: 10 death clips, count how many fields it gets right

### v2: own models

| Job | Tool |
|---|---|
| Alive or dead, spike planted or not | ResNet18, fine-tuned in fast.ai |
| Spike and player icons on the minimap | RF-DETR Small |
| Timer, score, killfeed names | OCR, like PaddleOCR |
| Scenario and site | Rules in code, using map zones |
| What would a pro do | Closest rounds first, then a simple classifier once there are a few hundred |

**Death detector:** record 5 to 10 Haven games, pull 1 frame per second, label about 300 "alive" and 300 "dead or spectating," fine-tune on Colab, then save the timestamp when it flips to dead.

**Testing:** split by match, never by frame. Keep 2 full matches for testing and label every frame by hand before seeing predictions. Track precision and recall.

**Frame review page:** a colored timeline (green alive, red dead), frames around each flip, least confident first, A and D keys to fix labels, and a way to skim for missed deaths. Until it exists, use fast.ai's `ImageClassifierCleaner`.

## Data sources
- **Pro ranked streams:** found and tagged by hand, linked with a timestamp
- **GRID Open Access:** finds which VCT rounds to watch. Official matches only, not ranked. Data only, no video. Fields to check **(open)**: map, round number, winner, spike planted, plant time, kill times, plant site, positions
- **Public VODs:** linked or embedded, not downloaded or rehosted
- **User clips:** uploaded by the player
- **Own games:** training footage

## Privacy, cost, and rules
- Ask before saving a clip or using it for training. Delete it if they say no
- Tell users their clip is sent to an outside AI service
- Cap clip length, limit uploads per person, and set an API spending limit before launch
- GRID Open Access is for non-commercial use. Read the full terms on public display and model training
- Riot's API needs approval and player opt-in
- Add a "not endorsed by Riot Games" disclaimer
- Check the license on every model and dataset

## Tools
- **Claude Code:** website, database, upload flow, review page
- **PyCharm:** reading diffs, running, debugging
- **Colab:** training
- API keys live in `.env`. Keep `.env`, videos, and frames out of Git

## Build order

- [ ] Test the vision model on 10 death clips
- [ ] Tag 10 pro retakes, have a teammate tag the same 10, and fix labels that don't match
- [ ] Write the reason for each common mistake
- [ ] Read the GRID and Riot terms
- [ ] Create the repo and database: pro_rounds, clips, situations, submissions
- [ ] Build the upload, confirm, and result pages
- [ ] Add the submit form, consent, upload limits, and spending limit
- [ ] Get to 10 to 15 tagged pro rounds
- [ ] Have the Valorant team test it on their phones
- [ ] Check each subreddit's self-promo rules, then post

**Reddit opener:** "Every coach says to think about why you died. I'm a student and I built a free tool that shows you."
