# Rules to tune

These are the rules behind the advice, what each one says today, and how it will be tested.
They start as guesses. A rule changes only when a test on real clips says it should.

Status words:
- **Built:** in the code now.
- **Draft:** written down, not approved by JD, and not shown on the site.
- **Planned:** not built.

## The idea

1. AI reads the clip and fills in a record with 74 slots. Anything it can't see is `unknown`. (Built, not yet tested on real clips)
2. Code turns those slots into 8 questions about the decision. (Planned)
3. Rules turn the answers into one piece of advice. (Draft)
4. A tagged pro round from the same spot backs it up. (Built for the older, smaller form)
5. Once there are a few hundred tagged rounds, a trained model predicts what the pro would do. (Planned, v2)

Store 74, decide on few. A slot is used for advice only after a test shows that it helps.

## 1. The 74 slots

| Group | Slots | Who can fill it today |
|---|---|---|
| Round: map, side, spike state, spike spot, time left, score | 6 | AI, from frames |
| Players alive on each team | 2 | AI, from frames |
| The player: spot, agent, health, armor, weapon, util, ultimate, aim direction | 8 | AI, from frames |
| The player: noise made | 1 | Nobody yet, needs sound |
| 4 teammates: spot, agent, health, weapon, util | 20 | AI, only what is on screen |
| 5 enemies: spot, agent, weapon | 15 | AI, only what the player could see |
| 5 enemies: health, util | 10 | Nobody yet |
| Info: enemies seen, whether they know your spot | 2 | AI, from frames |
| Info: sounds heard, comms | 2 | Nobody yet, needs sound |
| Active util on each side, angles you are open to | 3 | AI, from frames |
| Timing: last contact, nearest teammate | 2 | AI, from frames |
| Your aim, their aim, your habits | 3 | Nobody yet, needs many games |

The AI is asked about 58 slots. The other 16 always come back as `unknown`.

### Where each slot comes from

The names match [scripts/round_record.py](../scripts/round_record.py), which is the real list. Where to look is my plan and hasn't been checked against real clips yet.

| Slots | Where to look |
|---|---|
| `map` | Minimap shape, main view |
| `side` | Main view and minimap: who has the spike, who is defending |
| `spike_state`, `spike_spot` | Top bar for planted or not, minimap and main view for where |
| `time_left` | Round timer in the top bar. It is hidden after the plant, so this often stays `unknown` |
| `score` | Top bar |
| `allies_alive`, `enemies_alive` | Agent portraits in the top bar, killfeed |
| `location` | Minimap, main view |
| `agent`, `util_left`, `ultimate_ready` | Ability bar at the bottom |
| `health`, `armor` | Bottom of the screen |
| `weapon` | Main view, ammo count at the bottom |
| `aim_direction` | Main view, view cone on the minimap |
| `teammates`: `location`, `agent` | Minimap icons, top bar portraits |
| `teammates`: `health`, `weapon`, `util_left` | Main view, or the scoreboard if it was opened. Often `unknown` |
| `enemies`: `location` | Main view, minimap when the team can see them |
| `enemies`: `agent`, `weapon` | Main view, top bar portraits, killfeed |
| `enemies_seen` | Main view and minimap, across several images |
| `enemy_knows_position` | Judged from several images: shots traded, or being seen |
| `allied_util_active`, `enemy_util_active` | Main view, minimap for smokes |
| `angles_exposed` | Judged from the player's spot and the main view |
| `last_contact` | Several images compared |
| `nearest_teammate` | Distance on the minimap |
| `enemies`: `health`, `util_left` | Not filled today. Not shown to the player during a round |
| `noise_made`, `sounds_heard`, `comms` | Not filled today. Needs the clip's sound, and comms only if they were recorded |
| `own_aim_skill`, `enemy_aim_skill`, `own_habits` | Not filled today. Needs many games |

A record is returned after each read and isn't saved anywhere yet.

## 2. The 8 questions (planned)

| Question | Worked out from | Rule to tune |
|---|---|---|
| Which spot? | player's spot | How spots are grouped on each map |
| Can a teammate trade you? | nearest teammate | How close counts as "close enough" |
| Ahead, even, behind, or last alive? | players alive | Whether one player ahead is really an advantage |
| Is there time to wait? | time left, spike state | How many seconds is enough |
| Do enemies know where you are? | enemy knows position, last contact | How long until they stop expecting you |
| Do you have useful util? | util left | Which util counts for each spot |
| Open to one angle or several? | angles exposed | How many angles is too many |
| Is your team ready? | teammates' spots | How many teammates, and how close |

### The core rule: only what the player could know

Judge a player only on what they could see, hear or work out at that moment. Advice comes from two places:

| Source | Examples | How it is used |
|---|---|---|
| Information they had | Minimap, killfeed, spike, timer, util, sounds | As a fact: "Three enemies had shown A" |
| Game sense | Someone is unaccounted for, or has had time to rotate | As a conclusion from those facts: "One could be lurking" |

- Anything they couldn't have known is never used against them. If a hidden enemy kills them, the tool can't say they should have known that enemy was there. It can say one enemy was unaccounted for.
- The tool knows what was on screen, not what the player noticed. Say "the minimap showed three on A," never "you ignored it."
- An opening is shown as an opening, never as a round that would have been won.

### Six game sense questions (planned)

What a good player keeps asking during a round. The review shows which question was missed, so the player learns a habit and not just one mistake.

| Question | Worked out from | Needs |
|---|---|---|
| Who is unaccounted for? | Enemies alive minus enemies seen recently | Timeline |
| Where could they be by now? | Last seen spot plus travel time | Timeline, map zones, travel times |
| What do they know about me? | Whether the player was seen, shot or made noise | Timeline, sound for noise |
| Can someone trade me? | Distance to the nearest teammate | Minimap |
| What does the clock force? | Time left and spike state | Timer |
| Is there an opening right now? | Where enemies just showed numbers or used util | Timeline, travel times |

The third, fourth and fifth overlap with the 8 questions above. The others are new, and they need positions tracked across the round instead of one moment.

**FAKE example, only to show the format:**
- **You had:** 4 enemies alive, 3 seen on A.
- **Ask yourself:** where is the fourth?
- **What happened:** you crossed garage without checking it.

**First one to build:** "Who is unaccounted for?" Before any code, write the timeline of one real death by hand and see whether the answer is useful.

## 3. Advice rules (draft)

JD has not approved this wording. It must not appear on the site until that happens.

| Mistake | Do instead | When the rule should not apply |
|---|---|---|
| No trade | Wait until a teammate is close enough to trade, then go | Last alive, or no time to wait |
| Repeek | Peek from a different angle, or leave | No other way out |
| Unused util | Use it before you go in | The util doesn't help at that spot |
| Bad timing | Hold until your team is ready | Last alive, or no time to wait |
| Stayed after being seen | Move before they push you | Holding the spot is what the team needs |
| Too many angles | Stay near cover and clear one angle at a time | No time left to clear |

Still to write: advice for being last alive, and for being out of time.

## 4. Matching rules

| Rule | Today (built) | Proposed (not decided) |
|---|---|---|
| Spot | Must be the exact same spot | Same |
| Mistake | Only skips pros who also went alone | The pro round must answer the same mistake |
| Last alive | No special case | Never show a play that needs a teammate |
| Player counts | Each team at most 1 player off | Only used to rank the matches |
| Time left, then agent | Break ties | Same |

## 5. Clip reading rules (built)

| Rule | Today | Why it might change |
|---|---|---|
| Frames | 8 | They are over a second apart, so a fast peek can be missed |
| Part of the clip | Last 10 seconds | The real mistake can come earlier |
| Reads per clip | 1 | Two reads that must agree would catch more wrong answers, and cost about twice as much |
| Longest clip | 30 seconds, 50 MB | The spec says 30 to 60 seconds |

### Seeing clips better (planned)

Today ffmpeg cuts the still images and Claude reads them. These come after the first real test, and each one stays only if it gets more slots right on the same clips:

1. Zoom in on the minimap, top bar and ability bar. They are small, and many slots depend on them.
2. Keep full 1080p. Images are shrunk to 720p today.
3. Take more frames near the decision, so a quick peek isn't missed.

Clips should be recorded at 1080p with nothing covering the minimap.

**Google Colab** is for training, not for reading clips. It comes in when there is a model to train: the alive-or-dead detector, the minimap reader and the matching net.

## 6. Model plan (planned)

Five separate parts instead of one big model, so it is clear which part is wrong.

| Part | Question it answers | Tool | Status |
|---|---|---|---|
| Reader | What is on screen? | Vision AI | Built, not tested on real clips |
| Info state | What did the player know, and how old is it? | Plain code | Planned |
| Tendencies | What does this enemy usually do? | Counting first, neural net later | Planned, needs full matches (v3) |
| Decision | What was chosen, and was it a mistake? | Rules first, trained model later | Draft rules |
| Pro match | Which pro situations are most alike? | Closest-match search first, neural net later | Simple version built |

**Info state.** Every fact is marked as seen now, seen earlier, can be worked out, or unknown. Advice may only use the first three, so a player is never blamed for something they couldn't know.

**Tendencies.** Counts for each enemy across earlier rounds, always shown as raw counts, such as "3 of 4 rounds":
- repeeks after being seen
- pushes or holds after a plant
- usual spots
- when they use util
- fights alone or with a teammate

One short clip can't show these.

**Pro match.** The first use of a neural net. It turns each situation into a list of numbers so that similar situations land close together. It learns from pairs a person has marked as alike or not alike.

**Pro percentages (v2).** Once enough pro VODs are tagged, group the rounds that are like the player's situation and show what pros did in them. FAKE numbers, only to show the format:

| What pros did | How often | How often it worked for them |
|---|---|---|
| Waited for a teammate, then went | 12 of 20 (60%) | 8 of 12 (67%) |
| Used util, then went alone | 5 of 20 | 2 of 5 |
| Saved | 3 of 20 | Counted separately |

Each row links to the pro clips behind it. Rules for these numbers:
- Always show the raw count. Hide the percentage when it is out of fewer than about 10 rounds.
- Log every matching round in a match, including losses and saves. Only picking good clips would make every play look like it works.
- Count a round only if it is close enough on the 8 questions. How close is a rule to tune.
- Show results with and without rounds won mostly by aim.
- Say "how often it worked for pros," never "the right decision" or "your chance to win."

### Methods to try

Each method has to earn its place. The simple version comes first, and a trained one replaces it only if it does better on matches it never saw. Nothing here is trained yet.

| Method | Job here | When |
|---|---|---|
| Fine-tuning (ResNet18) | Tell alive from dead in one image, to find death times in a full recording | First, after labeling 5 to 10 recorded games |
| Decision tree | Predict what a pro would do from the facts of the round. Its rules can be read, so the reason stays visible | A few hundred tagged pro rounds |
| Logistic regression, random forest | Compare against the decision tree on the same matches | Same |
| Embeddings | Turn each situation into numbers so similar ones land close together. This is the matching net above | Same |
| K-means clustering | Group common situations | Same |

**Already used:** a pretrained vision model reads the clip, and plain code looks up the closest real pro round. That lookup is a hand-written version of nearest neighbor search.

**Left out for now:**
- Kubernetes, microservices and an API gateway: they solve traffic and team-size problems this project doesn't have.
- Vector database: plain Python can search a few hundred rounds.
- Quantization: ResNet18 is already small.
- AI agents: every review follows the same fixed steps.
- Reinforcement learning: it needs a simulator and a huge number of practice rounds.

### Build order

1. Test the reader on 10 real clips.
2. Build the info state in code.
3. Build closest match without a neural net. This is the score to beat.
4. Tag more pro rounds. There are 4 today, and a few hundred are needed before training even a simple model.
5. Train the matching net. Keep it only if it beats step 3 on matches it never saw.
6. Show pro percentages for groups with enough rounds.
7. Add tendencies once full matches work.

**Starting bar for the reader and rules together:** names the same mistake as a person on at least 7 of 10 clips, and says it can't tell when it isn't sure.

## How a rule gets tuned

1. Write down the right answer for each clip before seeing what the tool says.
2. Run the tool and compare, one rule at a time.
3. Change one number or sentence.
4. Keep the change only if it does better on matches it was not tuned on.

Split clips by match, never by frame. Otherwise the test clips look too much like the ones used for tuning.

**First test:** 10 ranked death clips. Count how many slots and how many mistakes the AI gets right. Slots it often gets wrong are left out of the advice.

**Where the clips come from:** full recordings of my own ranked games, at 1080p with the minimap visible.
1. Write down the time of each death.
2. Cut a 15 second clip that ends right at each death, since the reader looks at the last 10 seconds.
3. Test one clip first, then the rest.
4. Use the same recordings later to train the alive-or-dead detector. One recording counts as one match.

This is for testing only. Uploading a full match to the site is still planned for v3.

## What "accurate" means here

- **Reading:** how often a slot matches what a person sees in the clip.
- **Mistake:** how often the tool names the same mistake as a person did.
- **Pro-like (v2):** how often the model picks what the pro really did, on matches it never saw.

None of these prove that a different choice would have won the round.
