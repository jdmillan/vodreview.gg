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

## How a rule gets tuned

1. Write down the right answer for each clip before seeing what the tool says.
2. Run the tool and compare, one rule at a time.
3. Change one number or sentence.
4. Keep the change only if it does better on matches it was not tuned on.

Split clips by match, never by frame. Otherwise the test clips look too much like the ones used for tuning.

**First test:** 10 ranked death clips. Count how many slots and how many mistakes the AI gets right. Slots it often gets wrong are left out of the advice.

## What "accurate" means here

- **Reading:** how often a slot matches what a person sees in the clip.
- **Mistake:** how often the tool names the same mistake as a person did.
- **Pro-like (v2):** how often the model picks what the pro really did, on matches it never saw.

None of these prove that a different choice would have won the round.
