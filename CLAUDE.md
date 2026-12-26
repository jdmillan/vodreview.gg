# Instructions for Claude Code

Full project spec: @README.md. Read it before making changes.

- Build one piece at a time, following the build order in the README. Stop after each piece so it can be tested and committed.
- Stay inside v1. Ask before adding anything listed under "Not in v1."
- Items marked (open) are not decided. Ask instead of guessing.
- Never print, log, or commit API keys. Keep `.env`, videos, and frames in `.gitignore`.
- Check the GRID schema before using a field. Don't guess field names.
- Never make up pro round data. Label any placeholder data as fake.
- v1 shows no percentages or impact scores. Save the fields for later.
- Never let AI make up what a pro did or why a death was a mistake. Pro rounds come from the database and reasons are written by hand.
- Don't save a user's clip without their consent.
- Split training data by match, never by frame.
- JD writes the model training code. Explain and review it, don't write it unless asked.

## Pro rounds

- Embed or link videos starting at the timestamp. Never download or reupload them.
- If a channel has embedding turned off, show a link instead.
- Prefer YouTube over Twitch, since Twitch VODs can expire.
- Don't use a pro's footage for training without their permission.
- Never fill in a round JD hasn't watched. Leave unknown fields blank.
