# Valorant Decision Review (working title)

**Every coach tells you to think about why you died. This shows you.**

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

The reasons in part 2 are written by hand, one for each common mistake. AI does not make them up.

| Mistake | Reason shown |
|---|---|
| No trade | (write this) |
| Repeek | (write this) |
| Unused util | (write this) |
| Bad timing | (write this) |
| Stayed after being seen | (write this) |

## v1: ship this first

Scope: ranked games only, Haven C retakes. Ranked is where people are trying to improve. Anyone can upload, but only spots with a tagged pro round get a comparison.

Because it is ranked, only show pro plays that work without a full team on comms. Pros playing ranked on stream are the closest match, so tag those first and use VCT rounds when the play still makes sense in solo queue **(open)**.

1. User uploads a 30 to 60 second clip that ends in their death
2. Site grabs frames from the last 10 to 15 seconds
3. A vision AI model fills in a fixed form: map, agent, spike, players alive, time left, what the player did
4. User confirms or fixes the form
5. User sorts the death: decision, good, or aim
6. Code finds the closest tagged pro round and shows the 3 part result

If there is no close match, say "no pro round for this yet" and save the situation (not the clip, unless they agreed). That list decides what to tag next.

Also in v1:
- Form to submit a pro round, approved by hand
- 10 to 15 well tagged pro rounds at launch

**Fallback:** if the vision model isn't accurate enough, users fill in the form themselves.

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
- Went in without using util they still had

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
- Source: pro ranked stream or VCT match
- Works in solo queue: yes or no
- Player or teams, agents
- Alive before and after, for each side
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
- User always confirms before the result shows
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
