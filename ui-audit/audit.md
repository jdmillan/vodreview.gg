# UI audit, 2026-12-26

The app is one page (`web/index.html`) with three screens: upload, demo (`?demo`) and result.
The screenshots stay out of Git because they contain video frames.

## Priority issues

| # | Problem | Why it hurt | Fix | Checked by |
|---|---|---|---|---|
| 1 | The result text started 937px down on a 1440x900 screen | The answer is the point of the site, and nobody could see it without scrolling | Video on the left, answer on the right from 960px wide | Answer ends at 703px, page no longer scrolls at 1440x900 |
| 2 | While videos loaded, an empty black player appeared under the upload form | Looked broken | Go straight to the result: the text shows at once and the player says "Loading the videos" | 0px layout shift after loading |
| 3 | Refresh and the Back button lost the example you were watching | Couldn't share or return to an example | Each example has a link, like `?death=2`; Back and Forward work | Opened a link directly, went back mid-load, went forward |
| 4 | Two statements were wrong for players: clips play "from the original channel" (some are reposts), and "Check that scripts/serve.py is running" | Untrue, or meaningless to a player | Removed the first, reworded the second | Read on screen or in source |
| 5 | On the demo, load errors were hidden inside the hidden upload box | A failed video looked like nothing happened | Errors have their own place on both screens | Error states seen on the upload screen; demo placement checked in source only |

## Upload

- Box inside a box: removed the outer panel.
- Three small notes before the examples: the Haven C limit moved into the one instruction, the privacy note stayed.
- Yellow was on the box, its text and every example title. Now only the main button is yellow.
- Examples had subtitles about how matching works. They now show on the demo only.
- Examples have a play icon, so they look clickable before hover.

## Demo

- The plan went from three bold headings with explanations to three short steps.
- "The AI didn't do this" was said twice. Now it is said once, next to the examples.

## Result

- Removed the caption under the player. The selected button now shows which path is playing.
- Buttons name the pro ("s0m's path") and use one word, "path", for both sides.
- The pro dropdown sits with the pro advice it changes.
- "Choose another" moved from the bottom of the page to the player controls.
- The slider is no longer yellow, since yellow means the pro.
- The pro's advice was often written twice in different words. It now shows once.
- "Why it got you killed" is hidden when there is no reason to show.

## Copy

| Before | After |
|---|---|
| Add a clip that ends when you die. It plays up to the decision that got you killed, then a pro in the same spot takes over. / Haven C retakes only for now. | Add a Haven C retake that ends when you die. |
| No clip handy? Try one of these deaths | Or watch an example |
| These are public streams. A person filled in the situations, not the AI. | Examples are from public streams and were filled in by hand. |
| Decision point: 4.0 seconds before you die. Drag it if that's wrong. | Decision: 4 seconds before you die |
| Pro's path / What happened to you | s0m's path / Your path |
| What the AI read: | The AI saw: |
| Try another death | Choose another |
| not a retake: the player was not confirmed as defending | This doesn't look like a retake, because you weren't clearly defending. |

## Styles and code

- Text sizes went from about nine to four: title, heading, body, small.
- One corner radius (8px) replaced two. Spacing uses 4, 8, 16, 24 and 32, except a 12px gap by the play icon.
- Removed the `.panel`, `.lead`, `.note`, `.now`, `.point`, `.read` and `.parts` styles, and the caption logic.
- No new packages, components or changes to how pro rounds are matched.

## Screen sizes

Result viewed at 1440, 1280, 1024, 768 and 390. Demo viewed at 1440, 768 and 390. Upload viewed at 1440 and 390.
No sideways scrolling at 390.

## Tests

All five test scripts pass. There is no lint, type check or build in this project.

In the browser, with a stand-in for the AI and a test-pattern video: full upload, loading, disabled controls,
two-pro dropdown, slider, all path buttons, unsure clip, attacking clip, AI failure and unreadable file.
With the real page: example links, Back, Forward, leaving mid-load, the self-playing demo and keyboard focus.

Not tested: the real AI, Chrome, Safari, a real phone or a screen reader.

## Needs a decision

1. The privacy note doesn't say Anthropic can keep the images for up to 30 days.
2. On a phone, the answer starts below the controls. Moving it above them would push the slider down.
3. zekken's round has no written reason, so its advice is only "Together through link."
