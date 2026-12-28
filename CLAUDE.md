# Instructions for Claude Code

Full project spec: @docs/spec.md. Read it before making changes.

- Build one piece at a time, following the build order in the spec. Stop after each piece so it can be tested and committed.
- Stay inside v1. Ask before adding anything listed under "Not in v1."
- Items marked (open) are not decided. Ask instead of guessing.
- Never print, log, or commit API keys. Keep `.env`, videos, and frames in `.gitignore`.
- Check the GRID schema before using a field. Don't guess field names.
- Never make up pro round data. Label any placeholder data as fake.
- v1 shows no percentages or impact scores. Save the fields for later.
- AI can draft what a pro did and why a choice was right or wrong, but JD must approve it before it is shown to users. Base drafts on what is visible in the video, with timestamps, and say what is a guess.
- Keep unapproved drafts out of `pro_rounds.csv` and the reasons table in `docs/spec.md`. The site shows whatever is in them.
- Don't save a user's clip without their consent.
- Split training data by match, never by frame.
- JD writes the model training code. Explain and review it, don't write it unless asked.

## Pro rounds

- Embed or link videos starting at the timestamp. Never download or reupload them.
- If a channel has embedding turned off, show a link instead.
- Prefer YouTube over Twitch, since Twitch VODs can expire.
- Never fill in a round JD hasn't watched. Leave unknown fields blank.
